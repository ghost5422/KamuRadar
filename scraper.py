"""KamuRadar: public HTML announcement discovery, conservative metadata extraction."""
import hashlib, json, re, time, unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
UA = 'KamuRadar/1.0 (public announcement index)'
MONTHS = 'ocak subat mart nisan mayis haziran temmuz agustos eylul ekim kasim aralik'.split()

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.lower().replace('ı','i')) if not unicodedata.combining(c))

def clean(s): return ' '.join(s.split())
def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')

def date_tr(s):
    m = re.search(r'\b(\d{1,2})\s+('+'|'.join(MONTHS)+r')\s+(\d{4})\b', norm(s))
    if m:
        try: return datetime(int(m[3]), MONTHS.index(m[2])+1, int(m[1])).date().isoformat()
        except ValueError: pass
    return None

def is_notice(title, source):
    t=norm(title)
    if source=='yerel':
        return bool(re.search(r'(memur|personel|itfaiye|zabita)',t) and re.search(r'(alim|atanmak)',t) and 'ilan' in t and 'sonuc' not in t)
    return 'kpss' in t and bool(re.search(r'\b(tercih|yerlestirme)',t)) and not bool(re.search(r'(sinav sonuclari|cevap kagit|brans bazinda|ekpss|dhbt)',t))

def canonical(url):
    p=urlsplit(url); return urlunsplit((p.scheme,p.netloc.lower(),p.path.rstrip('/') or '/',p.query,''))

def allowed_host(url, source):
    h=urlsplit(url).hostname or ''; base=urlsplit(source['url']).hostname or ''
    return urlsplit(url).scheme=='https' and (h==base or (source['id']=='osym' and h in ('osym.gov.tr','www.osym.gov.tr')))

def parse_listing(html, source):
    soup=BeautifulSoup(html,'html.parser'); rows={}
    for a in soup.select('a[href]'):
        title=clean(a.get_text(' ',strip=True) or a.get('title',''))
        if len(title)<20 or not is_notice(title,source['id']): continue
        url=canonical(urljoin(source['url'],a['href']))
        if not allowed_host(url,source) or url==canonical(source['url']): continue
        published=date_tr(title)
        if not published and a.parent:
            parent=clean(a.parent.get_text(' ',strip=True))
            if len(parent)<len(title)+120: published=date_tr(parent)
        key=hashlib.sha256(url.encode()).hexdigest()[:24]
        rows[key]={'id':key,'title':title,'url':url,'source':source['id'],'type':source['type'],'published':published}
    return list(rows.values())

def metadata(title, text=''):
    # Only explicit clues, not inferred eligibility. Details may include multiple positions.
    t=norm(title+' '+text)
    levels=[]
    if re.search(r'\b(kpss\s*p\s*3\b|lisans mezun|lisans duzey|lisans program|lisans ogrenim)',t): levels.append('Lisans')
    if re.search(r'\b(kpss\s*p\s*93\b|on\s*lisans)',t): levels.append('Önlisans')
    if re.search(r'\b(kpss\s*p\s*94\b|ortaogretim|lise mezun)',t): levels.append('Ortaöğretim')
    # Avoid treating the "lisans" part of ön lisans as a bachelor's clue.
    if 'Lisans' in levels and not re.search(r'\b(kpss\s*p\s*3\b|(?<!on )lisans (?:mezun|duzey|program|ogrenim))',t): levels.remove('Lisans')
    codes=['4001'] if re.search(r'\b4001\b',t) else []
    department=bool(re.search(r'halkla iliskiler (?:ve reklamcilik|ve tanitim)',t))
    return {'levels':levels,'codes':codes,'department_hint':department,'score':None,'deadline':None,'city':None}

class Client:
    def __init__(self):
        self.s=requests.Session(); self.s.headers['User-Agent']=UA; self.rules={}
    def get(self,url):
        p=urlsplit(url); origin=f'{p.scheme}://{p.netloc}'
        if origin not in self.rules:
            r=self.s.get(origin+'/robots.txt',timeout=12)
            if r.status_code==404: self.rules[origin]=None
            elif r.ok:
                rp=RobotFileParser(); rp.parse(r.text.splitlines()); self.rules[origin]=rp
            else: raise RuntimeError(f'robots.txt HTTP {r.status_code}')
        rp=self.rules[origin]
        if rp and not rp.can_fetch(UA,url): raise RuntimeError('robots.txt otomatik erişime izin vermiyor')
        time.sleep(max(1, (rp.crawl_delay(UA) or 0) if rp else 0))
        r=self.s.get(url,timeout=18); r.raise_for_status()
        if 'html' not in r.headers.get('Content-Type','').lower(): raise RuntimeError('HTML sayfası değil')
        return r.text

def detail_text(html):
    soup=BeautifulSoup(html,'html.parser')
    for x in soup.select('script,style,nav,header,footer,aside'): x.decompose()
    el=soup.select_one('article, main, [role=main], .content-detail, .detail-content') or soup.body or soup
    return clean(el.get_text(' ',strip=True))[:70000]

def run():
    sources=json.loads((ROOT/'sources.json').read_text())
    path=ROOT/'ilanlar.json'; previous=json.loads(path.read_text()) if path.exists() else {'items':[],'sources':{}}
    items={j['id']:j for j in previous['items']}; statuses=dict(previous.get('sources',{})); client=Client(); stamp=now()
    for source in sources:
        sid=source['id']
        if not source['enabled']: continue
        try:
            rows=parse_listing(client.get(source['url']),source)
            if not rows: raise RuntimeError('Uygun başlık bulunamadı; sayfa yapısı değişmiş olabilir')
            errors=0
            for row in rows[:35]:
                old=items.get(row['id'],{}); row={**old,**row,'first_seen':old.get('first_seen',stamp),'last_seen':stamp}
                if not old or not old.get('detail_ok'):
                    try:
                        txt=detail_text(client.get(row['url'])); row.update(metadata(row['title'],txt)); row['detail_ok']=True
                    except Exception as e:
                        row.update(metadata(row['title'])); row['detail_ok']=False; errors+=1; print('Detay:',str(e)[:150])
                items[row['id']]=row
            statuses[sid]={'state':'ok','checked_at':stamp,'last_success':stamp,'count':min(len(rows),35),'detail_errors':errors}
        except Exception as e:
            statuses[sid]={**statuses.get(sid,{}),'state':'error','checked_at':stamp,'message':str(e)[:180]}; print(sid, str(e)[:180])
    data={'updated_at':now(),'scan_started_at':stamp,'items':sorted(items.values(),key=lambda j:j.get('published') or j['first_seen'],reverse=True),'sources':statuses}
    tmp=path.with_suffix('.tmp'); tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); tmp.replace(path)
    print(f"{len(items)} arşiv kaydı; kaynak durumları ilanlar.json içinde.")

if __name__=='__main__': run()

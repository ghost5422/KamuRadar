import unittest
from scraper import parse_listing, metadata, date_tr

class TestParser(unittest.TestCase):

    def test_local(self):
        src = {
            'id': 'yerel',
            'url': 'https://yerelyonetimler.csb.gov.tr/',
            'type': 'Belediye'
        }
        html = '<a href="/ilan-123">12 Haziran 2026 Örnek Belediyesi Memur Alım İlanı</a><a href="https://example.com/a">Memur Alım İlanı başka site</a><a href="/sonuc">Memur alım ilanı sonuçları</a>'
        r = parse_listing(html, src)
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]['published'], '2026-06-12')

    def test_osym(self):
        src = {
            'id': 'osym',
            'url': 'https://www.osym.gov.tr/Duyurular/Index',
            'type': 'Merkezi atama'
        }
        self.assertEqual(len(parse_listing('<a href="/kpss">KPSS-2026/1: Tercihlerin Alınması</a>', src)), 1)

    def test_meta(self):
        self.assertEqual(metadata('Ön lisans mezunu KPSS P93')['levels'], ['Önlisans'])
        self.assertEqual(metadata('KPSS P3, 4001')['levels'], ['Lisans'])
        self.assertEqual(metadata('KPSS P3, 4001')['codes'], ['4001'])
        self.assertIsNone(metadata('Memur alımı')['score'])

    def test_date(self):
        self.assertEqual(date_tr('5 Aralık 2026'), '2026-12-05')

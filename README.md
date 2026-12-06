# KamuRadar v1.0 — BerkayDev

Kişisel KPSS Lisans ve belediye duyuruları takip paneli. Hazırlık modunda gerçek başvuru uygunluğu hesaplamaz. Firebase, sunucu veya API anahtarı gerektirmez.

## GitHub kurulumu
1. Yeni, herkese açık bir `KamuRadar` repository oluştur. Varsayılan dal `main` olsun. Eski `hesap` projesine yükleme.
2. ZIP'i aç ve **içindeki** dosyaları repository köküne yükle (`index.html` kökte olmalı). `.github/workflows/update.yml` gizli klasörünü unutma; web yükleyicisi taşımıyorsa GitHub'da Add file → Create new file ile bu tam yolu oluştur ve içeriğini yapıştır. `tests/test_scraper.py` de gereklidir.
3. Settings → Pages → Build and deployment → Source: **GitHub Actions** seç.
4. Actions → KamuRadar - Tara ve Yayınla → Run workflow. Önceki push'tan başarısız görev varsa ayar sonrasında yeniden çalıştır.
5. Yeşil tamamlanma işaretini kontrol et. Settings → Pages üzerinden gerçek site adresini aç. Örnek: `https://ghost5422.github.io/KamuRadar/` (repo adı ve kullanıcı adı aynıysa).
6. GitHub Actions UTC 00:17, 03:17, 06:17 ... saatlerinde tetiklenir; Türkiye saatinde yine üç saatte bir :17. Yoğunluk nedeniyle gecikebilir, 60 gün etkinlik yoksa zamanlama durabilir. Görev her çalışmada arşivi kaydeder ve Pages'i doğrudan deploy eder.

## Yerel kullanım
Python 3.12 önerilir. `pip install -r requirements.txt`, `python -m unittest discover -s tests`, `python scraper.py`, `python -m http.server 8000`; tarayıcıda `http://localhost:8000` aç. İlk çalıştırmada arşiv boş olabilir. Doğrudan HTML dosyasını açmak fetch nedeniyle çalışmayabilir. Demo düğmesi ayrı, kurgusal örnekleri gösterir.

## Kapsam ve sınırlamalar
- Yerel Yönetimler ve ÖSYM için ilk HTML tarayıcıları hazır. Canlı ağ erişimi ve sayfa HTML uyumu henüz uçtan uca doğrulanmadı. Robots.txt izinleri ve HTTP hataları kontrol edilir; hatada eski arşiv korunur. Diğer yedi kaynak yalnız manuel bağlantıdır.
- Kaynak başına ilk 35 eşleşen bağlantı her çalıştırmada işlenir; önceki kayıtlar korunur. Aynı URL tek kayıt olur; farklı kaynaklarda aynı ilanın kopyaları kalabilir. ÖSYM tüm sayfalara veya tarihi arşive yayılmaz.
- Lisans ve 4001, HTML metninde görülen ipuçlarıdır; PDF ekleri, kadro tabloları, gerçek taban puanları, il, minimum KPSS puanı ve son başvuru tarihi otomatik ayrıştırılmaz. İlanın açık olduğu iddia edilmez. ÖSYM merkezi duyurularında tüm öğrenim düzeyleri bulunabilir. Gerçek başvuru için kurum metnini oku.
- Favoriler tarayıcı localStorage'ında saklanır, cihazlar arasında eşitlenmez. Telegram ve geçmiş puan analizi sonraki sürüme bırakıldı.
- GitHub Actions erişimi, Pages ayarı ve kurum sitelerinin erişilebilirliği gerekir; oturum açma/CAPTCHA aşma yapılmaz. GitHub deposu ve JSON herkese açık olduğundan gizli anahtar veya kişisel veri ekleme.

## Dosyalar
`index.html`, `style.css`, `app.js`: arayüz. `sources.json`: kaynak dizini. `ilanlar.json`: gerçek arşiv ve durumlar. `demo.json`: ayrı kurgusal örnekler. `scraper.py`: Python tarayıcı. `requirements.txt`: bağımlılıklar. `.github/workflows/update.yml`: zamanlama ve yayın. `tests/`: birim testleri.

## v1.1
- Tüm ekranlarda son tamamlanan tarama zamanı Türkiye saatine göre `SS:DD – GG/AA/YYYY` biçiminde gösterilir. Kaynak hataları ayrıca görünür. Yenile düğmesi tarama başlatmaz; yayınlanmış JSON verisini yeniden okur.
- İlan filtreleri daha büyük, mobilde tek sütun ve dokunmaya uygun.
- Mevcut kurulumda yalnızca `index.html`, `style.css`, `app.js`, `scraper.py` dosyalarını değiştirin. Arşiv JSON dosyanızı koruyun.

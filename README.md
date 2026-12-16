# dortkol.app — ana sayfa (49 dil)

Dört uygulamayı (FoodScore AI, Lora AI, Vakit, Fırsat Bul) tanıtan ve kendi sitelerine yönlendiren giriş sayfası.
Uygulama siteleriyle aynı tasarım (DESIGN.md), aynı kaydırma hikâyesi ve aynı ülkeye göre dil yönlendirmesi
(`middleware.js` Vercel'de, `lang.js` tarayıcıda).

- `hub.json` — marka adı, site adresi ve her dil için iki cümle (başlık kelimesi, slogan).
- `content.json`, `assets/apps/` — uygulama sitelerinden alınan metin, simge ve ekran görüntüsü. Bir uygulama sitesi
  değişince, o repolar bu klasörün yanındayken `python3 collect.py` ile yenilenir.
- `python3 build.py` her dilin sayfasını üretir; üretilen dosyalar da commit edilir. Vercel'de derleme adımı yoktur.
- Yapılandırılmış veri (JSON-LD): `schema.py` grafiği kurar, `schema.json` arkasındaki gerçekleri tutar (App Store
  bilgileri, geliştirici). Kurallar github.com/ookyet/web3-identity-seo'dan: tek Person ana varlık, ince Organization,
  sayfa başına tek sayfa varlığı, FAQPage/HowTo/SearchAction yok, puan/yorum/kimlik belgesi uydurulmaz.
  `build.py` ayrıca `about/` + `tr/about/` (ProfilePage), `sitemap.xml` ve `robots.txt` üretir.
- `lastmod.json`: her sayfanın içerik özeti ve son değiştiği gün. Sitemap `lastmod` ve profil sayfasının
  `dateModified` değeri buradan gelir; sayfa gerçekten değişmedikçe tarih değişmez.
- Testler: `python3 tests/seo_check.py` (JSON-LD, zorunlu alanlar, @id bağları, canonical, hreflang, sitemap),
  `python3 tests/seo_check.py --live --external` (canlı site), `python3 tests/appstore_check.py` (schema.json'daki
  App Store bilgileri güncel mi). `.github/workflows/seo.yml` bunları her push/PR'da ve pazartesi sabahları çalıştırır.
- `python3 make_images.py` → `assets/logo.png`, `assets/og.png` (bağlantı önizlemesi). `python3 indexnow.py` yayından
  sonra sitemap'teki adresleri Bing/Yandex'e bildirir.

## Canlı adres
https://dortkol.app (Vercel projesi `dortkol-web`, her push otomatik yayınlanır)

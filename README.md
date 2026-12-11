# dortkol.app — ana sayfa (49 dil)

Dört uygulamayı (FoodScore AI, Lora AI, Vakit, Fırsat Bul) tanıtan ve kendi sitelerine yönlendiren giriş sayfası.
Uygulama siteleriyle aynı tasarım (DESIGN.md), aynı kaydırma hikâyesi ve aynı ülkeye göre dil yönlendirmesi
(`middleware.js` Vercel'de, `lang.js` tarayıcıda).

- `hub.json` — marka adı, site adresi ve her dil için iki cümle (başlık kelimesi, slogan).
- `content.json`, `assets/apps/` — uygulama sitelerinden alınan metin, simge ve ekran görüntüsü. Bir uygulama sitesi
  değişince, o repolar bu klasörün yanındayken `python3 collect.py` ile yenilenir.
- `python3 build.py` her dilin sayfasını üretir; üretilen dosyalar da commit edilir. Vercel'de derleme adımı yoktur.

## Canlı adres
https://dortkol.app (Vercel projesi `dortkol-web`, her push otomatik yayınlanır)

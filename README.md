# Architalia Design — Web Sitesi

İstanbul merkezli lüks iç mimarlık ve konsept tasarım stüdyosu Architalia Design'ın çok dilli (EN · TR · AR) web sitesi.

**Canlı site:** Netlify, bu repodaki `site/` klasörünü yayınlar (`netlify.toml`).

## Yapı

```
site/                 Yayınlanan site (üretilmiş HTML + assets)
  index.html          İngilizce (varsayılan dil)
  tr/  ar/            Türkçe ve Arapça (RTL) sürümler
  about/ services/ projects/ saudi-arabia-qatar/ contact/ thanks/
  assets/css, js      Ortak stil ve script
  assets/seq/m, hd    Ana sayfa kaydırmalı animasyon kareleri (mobil 960 px / masaüstü 1080p)
  assets/img/         Logo, favicon, Open Graph görseli
  sitemap.xml robots.txt 404.html
_src/                 Kaynak: içerik ve üretici
  content_en.py       İngilizce metinler (+ SEO başlık/açıklama)
  content_tr.py       Türkçe metinler
  content_ar.py       Arapça metinler
  projects.py         Proje verileri (detay sayfaları buradan üretilir)
  build.py            Üretici
```

## Metin veya proje değiştirdikten sonra

```bash
python3 _src/build.py
```

Alan adı değişirse (canonical, hreflang, sitemap için):

```bash
SITE_URL=https://www.ornekalanadi.com python3 _src/build.py
```

## Görsel ekleme

Görsel alanları, görsel gelene kadar doğal taş dokusunda yer tutucu gösterir. Aşağıdaki adla bir dosya
`site/assets/img/content/` klasörüne konup `build.py` çalıştırıldığında yer tutucunun yerini alır
(jpg, webp veya png):

| Alan | Dosya adı |
|---|---|
| Hizmetler | `service-interior-architecture`, `service-concept-design`, `service-3d-visualization`, `service-bespoke-furniture`, `service-material-selection`, `service-design-coordination` |
| Proje kategorileri | `category-luxury-villas`, `category-private-residences`, `category-hotels-hospitality`, `category-restaurants-cafes`, `category-offices-commercial`, `category-beauty-wellness` |
| Tasarım felsefesi | `philosophy-identity`, `philosophy-functionality`, `philosophy-materiality`, `philosophy-atmosphere` |
| Lokasyonlar | `location-riyadh`, `location-diriyah`, `location-jeddah`, `location-doha` |

Önerilen boyut: 1600 px genişlik, kalite 80–85 JPG veya WebP.

## Proje ekleme

1. Görselleri `site/assets/img/projects/<proje-slug>/01.jpg, 02.jpg …` olarak koyun (ilk görsel kapaktır; galeri tam ekran açılır, 2000–2400 px önerilir).
2. `_src/projects.py` içine projeyi ekleyin (örnek dosyanın başında). `status`:
   `done` (tamamlandı), `progress` (devam ediyor), `concept` (konsept — uygulanmamış çalışma; asla tamamlanmış gösterilmez).
3. `python3 _src/build.py` → üç dilde detay sayfaları ve sitemap otomatik oluşur.

## Formlar (Netlify Forms)

- `project-request` — proje talep formu (dosya yükleme dahil, en fazla 8 MB)
- `quick-contact` — hızlı iletişim formu

Netlify panelinde: **Forms → Enable form detection** (sonra yeniden deploy), ardından
**Forms → Submission notifications** bölümünden kurumsal e-posta adresine bildirim eklenir.
Alıcı adresin Netlify ekibinizde olması ya da bildirim almayı e-postayla onaylaması gerekir.

## İletişim

WhatsApp: +90 539 917 54 89 · İstanbul, Türkiye

## Portfolyo galerisi (Projeler sayfası)

Görseller kategori klasörlerinde durur: `site/assets/img/portfolio/<kategori>/01.jpg, 02.jpg ...`
(kategoriler: luxury-villas, private-residences, hotels-hospitality, restaurants-cafes, offices-commercial, beauty-wellness).
Izgara görseli ~900 px genişliğinde olmalı; tam ekran için isteğe bağlı büyük sürüm `01-lg.jpg` (~1800 px) eklenebilir.
Yeni görsel ekleyip `python3 _src/build.py` çalıştırmak yeterli; düzen ve animasyonlar otomatik oluşur.

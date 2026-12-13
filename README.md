# pinargunisi.com – Antalya Günısı / Pınar Isı

Antalya Günısı – Pınar Güneş Enerjili Sıcak Su Sistemleri için 4 dilli (TR/EN/RU/DE), mobil uyumlu, SEO odaklı ve WhatsApp merkezli statik web sitesi.

## Klasör yapısı
| Yol | Ne işe yarar |
|---|---|
| `docs/` | **Yayındaki site.** GitHub Pages bu klasörü yayınlar. Elle düzenlemeyin; `build.py` üretir. |
| `config/site.json` | **Merkezi ayar dosyası:** telefon, WhatsApp, adres, sosyal medya, harita kodu, ilçe/mahalle listeleri, YouTube videoları, mahalle metinleri. |
| `content_ui.py` | Menü, buton, form metinleri ve form seçenekleri (4 dil). |
| `content_services.py` | 7 hizmet sayfasının içerikleri. |
| `content_pages.py` | Ana sayfa, ürünler, hakkımızda, SSS, bölge metinleri, yasal metinler. |
| `assets/` | CSS, JavaScript, yazı tipi, logo ve fotoğraflar (WebP). |
| `build.py` | Siteyi `docs/` içine üretir. Sadece Python 3 gerekir. |

## Şu anki adres
Site şimdilik **https://pinargunisi.github.io/pinargunisi/** adresinde yayınlanır (`config/site.json` → `site_url`).
Alan adı bağlanınca: `site_url` değerini `https://pinargunisi.com` yapın, `python3 build.py` çalıştırın; `docs/CNAME` otomatik oluşur.

## GitHub Pages'te yayınlama (ilk kurulum)
1. GitHub'da yeni bir depo açın (örn. `pinargunisi`), bu klasördeki **tüm dosyaları** yükleyin.
2. Depoda **Settings → Pages** bölümüne gidin.
3. **Source:** `Deploy from a branch` → **Branch:** `main` → **Folder:** `/docs` → **Save**.
4. Aynı sayfada **Custom domain** alanına `pinargunisi.com` yazıp kaydedin, DNS doğrulandıktan sonra **Enforce HTTPS** kutusunu işaretleyin.
5. Alan adı sağlayıcınızın DNS ayarlarına şunları ekleyin:
   - `A` kayıtları (@): `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `CNAME` kaydı (www): `<github-kullanici-adiniz>.github.io`
6. Google Search Console'a `https://pinargunisi.com/` mülkünü ekleyin ve `https://pinargunisi.com/sitemap.xml` site haritasını gönderin. (HTML etiketiyle doğrulama yapacaksanız kodu `config/site.json` → `analytics.google_site_verification` alanına yazıp siteyi yeniden üretin.)

## İçerik değiştirme
1. `config/site.json` veya `content_*.py` dosyasını düzenleyin.
2. Bilgisayarda `python3 build.py` çalıştırın → `docs/` güncellenir.
3. Değişen dosyaları GitHub'a yükleyin.

### Kepez mahalle sayfaları
Kepez'in 68 mahallesinin her biri için sayfa vardır (`/tr/kepez-<mahalle>-gunisi/`). Google'ın "ince/kopya içerik" kuralları nedeniyle, **özgün metni olmayan mahalle sayfaları `noindex`** ile işaretlenir ve site haritasına girmez; kullanıcılar için açıktır ve formda ilçe/mahalle hazır gelir. Bir mahalleye `config/site.json` → `neighborhood_content` içine 2–3 cümlelik gerçek, özgün bilgi yazdığınızda o sayfa otomatik olarak indekslenir. (Şu an: Esentepe.)

### Fotoğraf ekleme / değiştirme
Fotoğraflar `assets/img/foto/` içinde WebP olarak durur (`<ad>-640.webp`, `<ad>-1024.webp`, `<ad>-wide-900.webp`, `<ad>-wide-1600.webp`, `<ad>-tall-600.webp`). Aynı adla değiştirirseniz site kodu değişmeden yeni fotoğrafı kullanır.

## WhatsApp talep sistemi
- Form verileri hiçbir sunucuya gönderilmez; tarayıcıda WhatsApp mesajına dönüştürülür ve `https://wa.me/905387031234?text=...` açılır. Gönderme işlemini müşteri yapar.
- Hizmet/ürün sayfalarında talep türü ve hizmet; ilçe/mahalle sayfalarında ilçe ve mahalle otomatik seçili gelir. İlçe sayfalarından hizmet sayfalarına geçişte `?ilce=` parametresiyle ilçe taşınır.
- İlçe dışı kullanıcılar "Diğer / Hizmet bölgesi dışı" seçip konumunu yazabilir.

## Mahalle kaynakları
Kepez listesi işletme tarafından verilmiştir. Aksu (35), Döşemealtı (32), Konyaaltı (39) ve Muratpaşa (55) mahalleleri T.C. İçişleri Bakanlığı Mülki İdare Bölümleri envanterine dayanan listelerle karşılaştırılmıştır (Döşemealtı'ndaki AOSB 1-2-3. Kısım sanayi bölgeleri listeye alınmamıştır). Yayından önce bir kez kontrol edilmesi önerilir.

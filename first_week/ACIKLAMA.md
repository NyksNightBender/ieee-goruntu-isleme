# 1. Hafta: Satır satır açıklama

Her adımda eklenen ve değiştirilen satırlar burada. Kodla yan yana açıp okuyabilirsin.

## Adım 1: Proje kurulumu ve HSV'ye çevirme

### Eklenen dosyalar

| Dosya | Ne işe yarıyor |
|---|---|
| `../.gitignore` (ana klasörde) | Git'in takip etmeyeceği dosyaların listesi. |
| `requirements.txt` | Kurulacak kütüphanelerin listesi. |
| `.venv/` | Sanal ortam: bu projeye özel Python ve kütüphaneleri. Git'e girmez. |
| `renk_takibi.py` | Ana program. |
| `ornek_olustur.py` | Deneme fotoğrafı `ornek.png`'yi üretir. |
| `ornek.png` | Gökkuşağı deneme fotoğrafı. |
| `README.md` | Kurulum, çalıştırma komutu ve H aralığının açıklaması. |

### `.gitignore` (reponun ana klasöründe)

Git, ana klasörde `git init -b main` ile başlatıldı. Böylece `first_week` ayrı bir depo olmadı, tek reponun içindeki bir klasör oldu. Henüz hiçbir şey commit edilmedi.

| Satır | Neden gerekli | Hangi çıktıyı değiştiriyor |
|---|---|---|
| `.venv/` | Sanal ortam yüzlerce MB tutar ve her bilgisayarda yeniden kurulur. GitHub'a gitmesin. | `git status` listesinde `.venv` görünmez. |
| `__pycache__/` | Python'un kendisi için ürettiği önbellek dosyaları. Kod değil. | Bu klasörler `git status`'ta görünmez. |
| `.DS_Store` | macOS'un klasörlere bıraktığı gizli dosya. | Bu dosya `git status`'ta görünmez. |
| `#` ile başlayan satırlar | İnsanlar için açıklama. | Hiçbir şey. |

### `requirements.txt`

| Satır | Neden gerekli | Hangi çıktıyı değiştiriyor |
|---|---|---|
| `opencv-python==5.1.0.95` | OpenCV: fotoğraf okuma, renk çevirme, pencere açma. `==` tam bu sürümün kurulmasını sağlar, böylece ekipte herkes aynı sonucu alır. | `pip install -r requirements.txt` bunu kurar. |
| `numpy==2.5.5` | NumPy: fotoğrafı sayı tablosu olarak tutar. OpenCV de buna dayanır. | Aynı şekilde kurulur. |

### `renk_takibi.py`

| Satır | Neden gerekli | Hangi çıktıyı değiştiriyor |
|---|---|---|
| Baştaki `#` satırları | Programın ne yaptığını ve nasıl çalıştırılacağını anlatan yorumlar. | Hiçbir şey. |
| `import sys` | Komutta yazılan dosya adını almak ve hata olunca programı durdurmak için. | Hata mesajlarının yazılması. |
| `from pathlib import Path` | "Dosya var mı, uzantısı ne?" diye sorabilmek için. | |
| `import cv2` | OpenCV'yi yükler. | Bu olmadan hiçbir pencere açılmaz. |
| `DESTEKLENEN_UZANTILAR = {...}` | Kabul edilen türler: `.jpg`, `.jpeg`, `.png`, `.webp`. | Başka uzantıda Türkçe hata. |
| `EKRAN_EN_FAZLA_GENISLIK = 900` | Bundan geniş fotoğraflar ekrana sığsın diye küçültülür. | Pencerelerin boyu. |
| `def fotografi_oku(yol):` | Okuma işini yapan fonksiyonun başlangıcı. | |
| `dosya = Path(yol)` | Yazdığın yolu, soru sorabileceğimiz bir `Path` nesnesine çevirir. | |
| `if not dosya.exists(): sys.exit(...)` | Dosya yoksa Türkçe hata verip durur. | `HATA: 'yok.jpg' diye bir dosya bulunamadı...` |
| `if dosya.suffix.lower() not in ...: sys.exit(...)` | Uzantıyı küçük harfe çevirip (`FOTO.JPG` de geçsin) kontrol eder. | `HATA: '.txt' uzantısı desteklenmiyor...` |
| `goruntu = cv2.imread(str(dosya))` | **Fotoğrafı okur.** OpenCV renkleri Mavi, Yeşil, Kırmızı (BGR) sırasıyla tutar. | Fotoğraf belleğe yüklenir. |
| `if goruntu is None: sys.exit(...)` | OpenCV okuyamazsa hata vermez, sessizce `None` döndürür. Bunu kendimiz yakalıyoruz. | `HATA: '...' okunamadı. Dosya bozuk olabilir...` |
| `return goruntu` | Okunan fotoğrafı geri verir. | |
| `def ekrana_sigdir(goruntu):` | Çok geniş görüntüyü oranını bozmadan küçülten küçük yardımcı. | Büyük fotoğraflar ekrana sığar. |
| `genislik = goruntu.shape[1]` | `shape` = (yükseklik, genişlik, ...). `[1]` genişliktir. | |
| `if genislik <= ...: return goruntu` | Zaten sığıyorsa dokunma. | |
| `oran = ...` / `cv2.resize(...)` | Küçültme oranını hesaplar ve uygular. | |
| `if __name__ == "__main__":` | "Bu dosya doğrudan çalıştırıldıysa" demek. Fonksiyonları başka yerden test edebilmemi sağladı. | |
| `if len(sys.argv) < 2: sys.exit("KULLANIM: ...")` | Dosya adı yazılmadıysa nasıl çalıştırılacağını gösterir. | `KULLANIM: ...` |
| `bgr = fotografi_oku(sys.argv[1])` | Yazdığın dosyayı okur. `sys.argv[1]` komuttaki ilk kelimedir (`ornek.png`). | |
| `hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)` | **BGR'den HSV'ye çevirir.** Her piksel artık Ton (H), Doygunluk (S), Parlaklık (V) ile anlatılır. | H penceresinin kaynağı. |
| `h = hsv[:, :, 0]` | Sadece H'yi alır. `:` "bütün satırlar", `:` "bütün sütunlar", `0` "ilk değer (H)". | |
| `print(f"H kanalı: en küçük ..., en büyük ...")` | Fotoğraftaki en küçük ve en büyük H değerini yazar, 179'u hiç geçmediğini kendin görürsün. | Terminalde `H kanalı: en küçük 0, en büyük 179` |
| İki `print("Not: ...")` satırı | H'nin neden 0–179 olduğunu terminalde açıklar. | Terminalde iki satır not. |
| `kaynak_goster = ekrana_sigdir(bgr)` | Gösterilecek kaynak görüntüyü bir değişkende tutar, çünkü genişliğini aşağıda kullanacağız. | |
| `cv2.imshow("Kaynak", kaynak_goster)` | Orijinal fotoğrafı gösterir. | **Kaynak** penceresi. |
| `cv2.moveWindow("Kaynak", 50, 80)` | Pencereyi ekranın sol üstüne (soldan 50, yukarıdan 80 piksel) taşır. OpenCV yeni pencereleri hep aynı yere açtığı için bu olmadan iki pencere üst üste biniyordu ve Kaynak, H'nin arkasında kalıyordu. | Kaynak penceresi solda görünür. |
| `h_goster = cv2.convertScaleAbs(h, alpha=255 / 179)` | H değerlerini 255/179 ile çarpar, 0–179'u 0–255'e yayar. Ölçeklemesek en büyük değer bile açık gri kalırdı, renkleri birbirinden ayırmak zorlaşırdı. Asıl `h` değerleri değişmez, sadece gösterim için. | H penceresinde 179'a yakın tonlar tam beyaz görünür. |
| `cv2.imshow("H kanali ...", ekrana_sigdir(h_goster))` | H'yi gri tonlarda gösterir. Pencere başlığında Türkçe karakter yok, çünkü OpenCV başlıklarda onları bozabiliyor. | **H kanalı** penceresi. |
| `cv2.moveWindow("H kanali ...", 50 + kaynak_goster.shape[1] + 20, 80)` | H penceresini Kaynak'ın hemen sağına koyar: Kaynak'ın genişliği kadar ileri, artı 20 piksel boşluk. | İki pencere yan yana durur. |
| `print("Pencereleri kapatmak için...")` | Ne yapacağını hatırlatır. | Terminalde bir satır. |
| `cv2.waitKey(0)` | Tuşa basılana kadar bekler. Bu olmasa pencereler açılıp hemen kapanırdı. | Pencerelerin açık kalması. |
| `cv2.destroyAllWindows()` | Pencereleri kapatır. | |

### `ornek_olustur.py`

| Satır | Neden gerekli | Hangi çıktıyı değiştiriyor |
|---|---|---|
| `import cv2`, `import numpy as np` | Kütüphaneleri yükler. | |
| `genislik, yukseklik = 600, 300` | Fotoğrafın boyutu. | `ornek.png`'nin boyu. |
| `hsv = np.zeros(..., dtype=np.uint8)` | Boş (siyah) bir tablo. `uint8` = 0–255 arası sayı, yani bir bayt. H'nin 179'da durmasının sebebi tam olarak bu. | |
| `hsv[:, :, 0] = np.linspace(0, 179, genislik)...` | H'yi soldan sağa 0'dan 179'a eşit adımlarla doldurur. | Soldan sağa renk değişimi. |
| `hsv[:, :, 1] = 255` / `hsv[:, :, 2] = 255` | Doygunluk ve parlaklık en yüksek. | Renkler canlı ve parlak. |
| `bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)` | Kaydetmek için HSV'den BGR'ye geri çevirir. | |
| `cv2.imwrite("ornek.png", bgr)` | Dosyaya kaydeder. | Klasörde `ornek.png` |
| `print(...)` | Bittiğini söyler. | Terminalde `ornek.png kaydedildi.` |

---

## Adım 2: Kırmızı maske

Fotoğrafı okuyan (`bgr = fotografi_oku(...)`) ve HSV'ye çeviren (`hsv = cv2.cvtColor(...)`) satırlara dokunmadım. H'yi yazdıran satırlar da duruyor.

**Maske nedir?** Fotoğrafla aynı boyda siyah-beyaz bir görüntü. Aradığımız renkteki pikseller beyaz (255), geri kalanı siyah (0). "Bilgisayar neyi kırmızı sanıyor?" sorusunun cevabını gözünle görürsün.

### `renk_takibi.py`

#### Eklenenler

| Satır | Neden gerekli | Hangi çıktıyı değiştiriyor |
|---|---|---|
| `# Kırmızı, H ölçeğinin iki ucunda...` | Neden iki maske yaptığımızı hatırlatan yorum. | Hiçbir şey. |
| `alt_kirmizi = cv2.inRange(hsv, (0, 100, 60), (10, 255, 255))` | `inRange` her piksele "H 0–10, S 100–255, V 60–255 aralığında mı?" diye sorar. Üçüne de evet ise beyaz, değilse siyah. Bu, çemberin **başındaki** kırmızı. S'nin en az 100 olması soluk pembeleri ve grileri, V'nin en az 60 olması da çok karanlık pikselleri dışarıda bırakır. | Kutunun ön ve üst yüzü burada beyaz olur. |
| `ust_kirmizi = cv2.inRange(hsv, (170, 100, 60), (179, 255, 255))` | Aynı soru, ama çemberin **sonundaki** kırmızı için (H 170–179). | Kutunun koyu kırmızı yan yüzü (H yaklaşık 175) burada beyaz olur. Bu satır olmasa o yüz maskede siyah kalırdı. |
| `mask = cv2.bitwise_or(alt_kirmizi, ust_kirmizi)` | İki maskeyi birleştirir: bir piksel ikisinden **en az birinde** beyazsa sonuçta da beyaz olur ("veya" demek). | Kırmızı maske penceresinde gördüğün görüntü. |
| `beyaz_piksel = cv2.countNonZero(mask)` | Maskede kaç beyaz piksel olduğunu sayar (sıfır olmayan = beyaz). | |
| `print(f"Kırmızı maske: ... beyaz piksel ...")` | Sayıyı ve fotoğrafın yüzde kaçı olduğunu yazar. Maske siyah mı değil mi, gözle bakmadan da anlarsın. `:.1f` virgülden sonra tek basamak yazdırır. | Terminalde `Kırmızı maske: 61761 beyaz piksel (fotoğrafın %25.7 kadarı)` |
| `if beyaz_piksel == 0: print("Kırmızı bulunamadı...")` | Hiç kırmızı yoksa bunu açıkça söyler. | Kırmızısız fotoğrafta `Kırmızı bulunamadı: maske tamamen siyah.` |
| `cv2.imshow("Kirmizi maske (beyaz = kirmizi)", ekrana_sigdir(mask))` | Maskeyi gösterir. | **Kırmızı maske** penceresi. |
| `cv2.moveWindow("Kirmizi maske ...", ...)` | Maskeyi Kaynak'ın sağına koyar, üst üste binmesinler. | İki pencere yan yana. |

#### Çıkarılanlar

| Satır | Neden çıktı | Hangi çıktıyı değiştiriyor |
|---|---|---|
| `h_goster = cv2.convertScaleAbs(...)` ve H penceresinin `imshow` ile `moveWindow` satırları | Prompt fotoğrafın ve maskenin gösterilmesini istiyor. Üç pencere dizüstü ekranına sığmıyordu, bu yüzden sağdaki pencerede artık H yerine maske var. H değerleri terminalde yazılmaya devam ediyor. | H penceresi artık açılmıyor. |

### `ornek_olustur.py`

Gökkuşağı kısmı aynı. İki yeni deneme fotoğrafı eklendi.

| Satır | Neden gerekli | Hangi çıktıyı değiştiriyor |
|---|---|---|
| `def masa():` | Bej, yukarıdan aşağıya hafifçe kararan bir masa zemini çizer. | Fotoğrafların arka planı. |
| `zemin[satir, :] = (170 - satir // 8, ...)` | Her satırı bir öncekinden biraz koyu boyar. `//` tam sayı bölmesidir. | Zeminin aşağıya doğru kararması. |
| `gurultu = ...integers(-6, 7, ...)` ve `np.clip(...)` | Her piksele küçük rastgele sayılar ekler. Gerçek fotoğraflardaki kumlanmayı taklit eder. `clip`, sayıların 0–255 dışına taşmasını engeller. `default_rng(1)` her çalıştırmada aynı kumlanmayı üretir. | Zemin düz renk değil, hafif kumlu. |
| `def kutu_ciz(resim, on_yuz, ust_yuz, yan_yuz):` | Üç yüzü görünen bir kutu çizer. Yüzler farklı parlaklıkta, gerçek bir kutudaki ışık ve gölge gibi. | |
| `cv2.ellipse(...)` | Kutunun altındaki kahverengi gölge. Maskeye girmemesi gereken koyu bir alan. | Gölge. |
| `cv2.fillPoly(...)` (iki satır) | Üst ve yan yüzleri köşe noktalarıyla çizer. | Kutunun 3 boyutlu görünmesi. |
| `cv2.rectangle(..., -1)` | Ön yüz. `-1` "içini doldur" demek. | Ön yüz. |
| `kutu_ciz(kirmizi, on_yuz=(30, 30, 200), ...)` | Kırmızı kutu. Renkler BGR: ön yüz parlak kırmızı (H yaklaşık 0), yan yüz `(20, 15, 130)` koyu ve hafif morumsu kırmızı (H yaklaşık 175). Bunu bilerek seçtim, iki aralığın da işe yaradığını görebilesin diye. | `kirmizi_kutu.png` |
| `kutu_ciz(kirmizisiz, on_yuz=(200, 90, 30), ...)` | Aynı kutu, mavi. | `kirmizisiz.png` |
| `cv2.circle(kirmizisiz, ...)` | Yeşil bir top. | `kirmizisiz.png`'deki top. |
| `cv2.imwrite(...)` ve `print(...)` | Dosyaları kaydeder, haber verir. | Klasörde iki yeni fotoğraf. |

### Test sonuçları

| Fotoğraf | alt_kirmizi | ust_kirmizi | Toplam (mask) | Maske nasıl görünüyor |
|---|---|---|---|---|
| `kirmizi_kutu.png` | 53.211 piksel | 8.550 piksel | 61.761 piksel | Kutunun şekli beyaz, masa ve gölge siyah. |
| `kirmizisiz.png` | 0 | 0 | 0 | **Tamamen siyah.** |
| `ornek.png` (gökkuşağı) | 11.100 | 9.300 | 20.400 | Sadece sol ve sağ kenar beyaz, çünkü gökkuşağının iki ucu kırmızı. |

**Kırmızı yoksa maske nasıl görünür?** Simsiyah bir pencere. Hiçbir piksel iki aralıktan birine bile girmediği için bütün pikseller 0 kalır. Terminalde de `Kırmızı bulunamadı: maske tamamen siyah.` yazar.

---

## Adım 3: Mavi, yeşil ve sarı

Fotoğrafı okuyan ve HSV'ye çeviren satırlar aynı kaldı. Kırmızının değerleri de aynı; sadece artık bir sözlüğün içinde duruyorlar.

**Sözlük nedir?** Python'da `{ }` ile yazılan, "ad → değer" eşleştirmesi tutan yapı. Telefon rehberi gibi düşün: adı (`"mavi"`) verirsin, karşılığını (o rengin aralıklarını) alırsın.

**Döngü nedir?** `for` ile başlayan satır, bir listedeki her eleman için altındaki kodu bir kez çalıştırır. Kırmızının listesinde iki aralık var, yani iki kez çalışır. Diğer renklerde bir kez.

### `renk_takibi.py`

#### Eklenenler

| Satır | Neden gerekli | Hangi çıktıyı değiştiriyor |
|---|---|---|
| Baştaki yorumda yeni çalıştırma örneği ve `# Renk seçenekleri: ...` | Programın artık bir renk de aldığını anlatır. | Hiçbir şey. |
| `import numpy as np` | Boş (siyah) maskeyi `np.zeros` ile üretmek için. | |
| `araliklar = {` | Renk sözlüğünü başlatır. | |
| `"kirmizi": [((0, 100, 60), (10, 255, 255)), ((170, 100, 60), (179, 255, 255))],` | Kırmızının iki aralığı, bir önceki adımdakiyle birebir aynı. Her aralık `((alt H, S, V), (üst H, S, V))`. | Kırmızı maske. |
| `"mavi": [((100, 95, 55), (130, 255, 255))],` | Mavi: H 100–130, S en az 95, V en az 55. | Mavi maske. |
| `"yesil": [((35, 70, 35), (80, 255, 255))],` | Yeşil: H 35–80. S ve V alt sınırları daha düşük (70 ve 35), böylece yaprağın gölgeli, koyu kısımları da girer. | Yeşil maske. |
| `"sari": [((19, 95, 55), (35, 255, 255))],` | Sarı: H 19–35, S en az 95, V en az 55. | Sarı maske. |
| `}` | Sözlüğü kapatır. | |
| `secilen_renk = sys.argv[2] if len(sys.argv) > 2 else "kirmizi"` | Komuttaki ikinci kelimeyi (`mavi` gibi) renk olarak alır. Yazılmadıysa kırmızı kullanır, böylece eski komutlar da çalışmaya devam eder. | Hangi rengin aranacağı. |
| `if secilen_renk not in araliklar: sys.exit(...)` | Sözlükte olmayan bir renk yazılırsa (`mor` gibi) Türkçe hata verip hangi seçeneklerin olduğunu söyler. | `HATA: 'mor' diye bir renk seçeneği yok...` |
| `mask = np.zeros(hsv.shape[:2], dtype=np.uint8)` | Fotoğrafla aynı boyda, tamamen siyah bir maskeyle başlar. `shape[:2]` = yükseklik ve genişlik. | |
| `for alt, ust in araliklar[secilen_renk]:` | Seçilen rengin her aralığı için döner. Her turda `alt` ve `ust` o aralığın iki ucunu tutar. | |
| `mask = cv2.bitwise_or(mask, cv2.inRange(hsv, alt, ust))` | O aralığa uyan pikselleri bulur (`inRange`) ve önceki maskeye ekler (`bitwise_or`). Kırmızıda ikinci turda üst aralık da eklenir. | Maske penceresindeki beyaz alanlar. |
| `print(f"{secilen_renk} maskesi: ...")` / `print(f"{secilen_renk} bulunamadı ...")` | Önceki "Kırmızı maske" mesajlarının aynısı, ama artık seçilen rengin adıyla. | Terminalde örneğin `mavi maskesi: 111411 beyaz piksel (fotoğrafın %42.5 kadarı)` |
| `maske_baslik = f"{secilen_renk} maskesi (beyaz = {secilen_renk})"` | Pencere başlığını bir kez yazıp iki yerde kullanmak için değişkende tutar. | Pencere başlığı rengin adını gösterir. |
| `cv2.imshow(maske_baslik, ...)` / `cv2.moveWindow(maske_baslik, ...)` | Maskeyi gösterir ve Kaynak'ın sağına koyar. | Maske penceresi. |

#### Çıkarılanlar

| Satır | Neden çıktı |
|---|---|
| `alt_kirmizi = cv2.inRange(...)`, `ust_kirmizi = cv2.inRange(...)`, `mask = cv2.bitwise_or(alt_kirmizi, ust_kirmizi)` | Kırmızıya özeldi. Aynı iş artık sözlük ve döngüyle, bütün renkler için yapılıyor. |
| `# Kırmızı, H ölçeğinin iki ucunda...` yorumu | Yerine döngüyü anlatan yeni yorum geldi. |

### Yeni klasörler

| Klasör | Ne var |
|---|---|
| `ornekler/` | Atölye sitesindeki dört örnek fotoğraf: `kirmizi_kutu.webp`, `mavi_defter.webp`, `yesil_yaprak.webp`, `sari_limon.webp`. |
| `karsilastirma/` | Tek bir sınırı değiştirince maskenin nasıl değiştiğini gösteren iki görsel. Her birinde solda önce, sağda sonra. |

### README

"Dört renk" ve "Tek bir sınırı değiştirince ne oluyor?" bölümleri eklendi. Her rengin çalıştırma komutu, test tablosu ve sınır deneyleri orada.

---

## Adım 4: Kontur, kutu ve merkez

Renk sözlüğü, döngü ve maske penceresi aynı kaldı. Maske hazır olduktan sonraki kısım eklendi.

**Kontur nedir?** Maskedeki her beyaz lekenin dış sınır çizgisi. Bir lekeyi kalemle dışından çizdiğini düşün; o çizgi konturdur. OpenCV bunu çizginin üzerindeki noktaların listesi olarak verir.

**Piksel kare nedir?** Alan birimi. 10x10 piksellik bir kare 100 piksel karedir. 500 piksel kare kabaca 22x22 piksellik bir kare kadar.

### `renk_takibi.py`

#### Eklenenler

| Satır | Neden gerekli | Hangi çıktıyı değiştiriyor |
|---|---|---|
| Baştaki yorumda iki satır | Programın artık kutu çizdiğini ve `ciktilar/` klasörüne kaydettiğini anlatır. | Hiçbir şey. |
| `EN_KUCUK_ALAN = 500` | Bundan küçük bölgeler gürültü sayılır. Değeri tek yerden değiştirebilmek için en üstte. | Hangi lekelerin elendiği. |
| `KUTU_RENGI = (80, 235, 255)` | Kutunun ve noktanın rengi. BGR olduğu için bu sarı. | Kutunun rengi. |
| `konturlar, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)` | Maskedeki beyaz bölgelerin dış sınırlarını bulur. `RETR_EXTERNAL`: sadece en dıştaki sınırlar (lekenin içindeki delikler sayılmaz). `CHAIN_APPROX_SIMPLE`: düz kenarlar için sadece köşe noktalarını tutar, bellek tasarrufu. `_`: kullanmadığımız ikinci sonuç. | |
| `uygun = [k for k in konturlar if cv2.contourArea(k) >= EN_KUCUK_ALAN]` | "Konturlardan alanı 500 ve üstü olanları al" demek. Bu yazım şekline **liste üreteci** denir: tek satırda filtreleme. | Limonun gölgesindeki 52 küçük leke burada elenir. |
| `nesne = max(uygun, key=cv2.contourArea, default=None)` | Kalanlar içinde alanı en büyük olanı seçer. `key=` "neye göre en büyük" sorusunun cevabı: alana göre. `default=None`: liste boşsa hata verme, `None` (hiçbir şey) döndür. | Kutunun hangi nesnede olacağı. |
| `print(f"Bulunan bölge: ...")` | Kaç bölge bulunduğunu ve kaçının filtreden geçtiğini yazar. | Terminalde `Bulunan bölge: 53, 500 piksel kareden büyük olan: 1` |
| `isaretli = bgr.copy()` | Fotoğrafın bir kopyasını alır. Çizimi kopyaya yaparız, böylece asıl fotoğraf bozulmaz. | |
| `if nesne is not None:` | Kutu ve nokta yalnızca uygun bölge varsa çizilir. | Renk yoksa fotoğraf kutusuz kalır. |
| `x, y, w, h = cv2.boundingRect(nesne)` | Bölgeyi içine alan en küçük dik dörtgen: sol üst köşe `(x, y)`, genişlik `w`, yükseklik `h`. Not: buradaki `h` "height" (yükseklik) demek; yukarıdaki H kanalını tutan `h` değişkeninin üstüne yazılıyor. H kanalını bu noktada artık kullanmadığımız için sorun yok, sitedeki adlandırmayla aynı kalsın diye böyle bıraktım. | |
| `merkez = (x + w // 2, y + h // 2)` | Kutunun ortası: sol kenara genişliğin yarısını, üst kenara yüksekliğin yarısını ekler. `//` tam sayı bölmesidir, çünkü piksel konumu kesirli olamaz. | Noktanın yeri. |
| `cv2.rectangle(isaretli, (x, y), (x + w - 1, y + h - 1), KUTU_RENGI, 3)` | Kutuyu 3 piksel kalınlığında çizer. `-1`, çünkü pikseller 0'dan sayılır: 10 piksel genişlikteki bir şeyin son pikseli 9. konumdadır. | **Sarı kutu.** |
| `cv2.circle(isaretli, merkez, 5, KUTU_RENGI, -1)` | Merkeze 5 piksel yarıçaplı bir daire çizer. Sondaki `-1` "içini doldur" demek. | **Ortadaki nokta.** |
| `print(f"En büyük bölge: alan ..., kutu ..., merkez ...")` | Bulunan nesnenin ölçülerini yazar. `:.0f`: alanı virgülsüz yaz. | Terminalde `En büyük bölge: alan 115940 piksel kare, kutu 448x314, merkez (644, 404)` |
| `else: print("Uygun bölge yok: fotoğraf kutusuz kaldı.")` | Uygun bölge yoksa bunu söyler. | Terminalde bu mesaj. |
| `cikti_klasoru = Path("ciktilar")` / `.mkdir(exist_ok=True)` | `ciktilar` klasörünü oluşturur. `exist_ok=True`: zaten varsa hata verme. | Klasörde `ciktilar/` belirir. |
| `on_ek = f"{Path(sys.argv[1]).stem}_{secilen_renk}"` | Dosya adlarının başı. `.stem`, uzantısız dosya adı demek (`sari_limon.webp` → `sari_limon`). Sonuç: `sari_limon_sari`. | Kaydedilen dosyaların adı. |
| `cv2.imwrite(... "_maske.png", mask)` | Maskeyi kaydeder. | `ciktilar/..._maske.png` |
| `cv2.imwrite(... "_sonuc.png", isaretli)` | Kutulu sonucu kaydeder. | `ciktilar/..._sonuc.png` |
| `print(f"Kaydedildi: ...")` | Nereye kaydedildiğini söyler. | Terminalde bir satır. |

#### Değişenler

| Önce | Sonra | Neden |
|---|---|---|
| `kaynak_goster = ekrana_sigdir(bgr)` | `kaynak_goster = ekrana_sigdir(isaretli)` | Sol pencerede artık çıplak fotoğraf değil, kutulu sonuç görünüyor. |
| `cv2.imshow("Kaynak", ...)` / `cv2.moveWindow("Kaynak", ...)` | `"Sonuc"` | Pencerenin adı içeriğine uysun diye. |

### Yeni klasörler

| Klasör | Ne var |
|---|---|
| `ciktilar/` | Testlerde kaydedilen maske ve sonuç görüntüleri (her renk için bir çift ve kırmızısız deneme). |
| `karsilastirma/yesil_kutu_V35_ve_V120.png` | Yeşilin V alt sınırı değişince kutunun nasıl küçüldüğünü gösteren görsel. Üstte sonuç, altta maske. |

### README

"Kutu ve merkez" ve "HSV eşiğini değiştirme notu" bölümleri eklendi.

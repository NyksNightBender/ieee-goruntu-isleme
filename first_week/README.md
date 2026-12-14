# 1. Hafta: Renk takibi

IEEE Görüntü İşleme Ekibi'nin 1. hafta projesi. Program bir fotoğrafı okur, BGR'den HSV'ye çevirir seçilen rengin (kırmızı, mavi, yeşil ya da sarı) piksellerini bir maskeyle gösterir ve en büyük bölgenin etrafına kutu çizip ortasına nokta koyar.

## Kurulum

Terminalde `first_week` klasörüne geç ve projeye özel bir sanal ortam kur:

```bash
cd first_week
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

`requirements.txt` iki kütüphaneyi kurar: görüntü işleme için OpenCV, fotoğrafı sayı tablosu olarak tutmak için NumPy.

## Çalıştırma

Örnek fotoğrafları üret (gökkuşağı, kırmızı kutu ve kırmızısız masa):

```bash
.venv/bin/python ornek_olustur.py
```

Komutun biçimi: `renk_takibi.py FOTOĞRAF RENK`. Renk yazılmazsa `kirmizi` kullanılır.

`ornekler/` klasöründeki fotoğraflar atölye sitesinden alındı:

```bash
.venv/bin/python renk_takibi.py ornekler/kirmizi_kutu.webp kirmizi
```

```bash
.venv/bin/python renk_takibi.py ornekler/mavi_defter.webp mavi
```

```bash
.venv/bin/python renk_takibi.py ornekler/yesil_yaprak.webp yesil
```

```bash
.venv/bin/python renk_takibi.py ornekler/sari_limon.webp sari
```

Aranan renk fotoğrafta yoksa maske simsiyah olur:

```bash
.venv/bin/python renk_takibi.py ornekler/mavi_defter.webp kirmizi
```

Yan yana iki pencere açılır: kutulu **Sonuç** ve seçilen rengin **maskesi**. İkisi ayrıca `ciktilar/` klasörüne `FOTOĞRAF_RENK_maske.png` ve `FOTOĞRAF_RENK_sonuc.png` olarak kaydedilir. Kapatmak için pencerelerden birine tıklayıp herhangi bir tuşa bas. Kendi fotoğrafını denemek için dosya adı yerine onun yolunu yaz. JPG, PNG ve WebP desteklenir. Dosya bulunamazsa, uzantısı desteklenmiyorsa ya da dosya bozuksa program Türkçe bir hata verir.

## H neden 0–179?

H (Hue), rengin renk çemberindeki yeridir. Çember 0–360 derecedir: kırmızı 0°, sarı 60°, yeşil 120°, camgöbeği 180°, mavi 240°, macenta 300°.

OpenCV bu sayıyı tek bir baytta saklar. Bir bayt en fazla 255 olabildiği için 360 sığmaz, OpenCV de açıyı **ikiye böler**. Sonuçta yeşil 60, mavi 120 olur, en büyük değer de 179'dur. S (doygunluk) ve V (parlaklık) ise 0–255 arasındadır.

Kırmızı, çemberin iki ucunda durduğu için H'si hem 0'a hem 179'a yakın olabilir. Kırmızı maskenin iki aralık kullanmasının sebebi bu.

Program her fotoğrafta önce terminale en küçük ve en büyük H değerini yazar. `ornek.png` için bu satır `H kanalı: en küçük 0, en büyük 179` olur: H 179'u hiç geçmez.

## Kırmızı maske

Kırmızı, H çemberinin iki ucunda durur. Bu yüzden iki ayrı aralıkla arıyoruz ve sonuçları birleştiriyoruz:

| Aralık | H | S | V |
|---|---|---|---|
| Alt kırmızı | 0–10 | 100–255 | 60–255 |
| Üst kırmızı | 170–179 | 100–255 | 60–255 |

S'nin en az 100 olması soluk, griye yakın pikselleri; V'nin en az 60 olması da çok karanlık pikselleri eler.

**Maske nasıl okunur?** Beyaz piksel kırmızı demektir, siyah piksel kırmızı olmayan.

| Fotoğraf | Terminal çıktısı | Maske |
|---|---|---|
| `kirmizi_kutu.png` | `Kırmızı maske: 61761 beyaz piksel (fotoğrafın %25.7 kadarı)` | Kutunun şekli beyaz, masa ve gölge siyah. |
| `kirmizisiz.png` | `Kırmızı maske: 0 beyaz piksel` ve `Kırmızı bulunamadı: maske tamamen siyah.` | **Tamamen siyah.** Mavi kutu ve yeşil top maskeye girmez. |

Kırmızı kutunun koyu kırmızı yan yüzünü (H yaklaşık 175) yalnızca üst aralık yakalar. Tek aralık kullansaydık kutunun o yüzü maskede siyah kalırdı.

## Dört renk

Renkler `renk_takibi.py` içindeki `araliklar` sözlüğünde tutulur. Her renk için aynı `inRange` döngüsü çalışır.

| Renk | H | S | V |
|---|---|---|---|
| kirmizi | 0–10 ve 170–179 | 100–255 | 60–255 |
| mavi | 100–130 | 95–255 | 55–255 |
| yesil | 35–80 | 70–255 | 35–255 |
| sari | 19–35 | 95–255 | 55–255 |

Yeşilde S ve V alt sınırları daha düşük, böylece yaprağın gölgeli kısımları da maskeye girer.

**Test sonuçları** (maskede beyaz olan piksellerin fotoğrafa oranı):

| Fotoğraf | kirmizi | mavi | yesil | sari |
|---|---|---|---|---|
| `ornekler/kirmizi_kutu.webp` | **12.1%** | 3.8% | 0.0% | 0.0% |
| `ornekler/mavi_defter.webp` | 0.0% | **42.5%** | 0.0% | 0.0% |
| `ornekler/yesil_yaprak.webp` | 0.0% | 0.0% | **21.7%** | 0.2% |
| `ornekler/sari_limon.webp` | 0.0% | 0.0% | 0.0% | **21.0%** |

Her fotoğraf kendi renginde belirgin bir sonuç veriyor. Kırmızı kutu fotoğrafındaki %3.8'lik mavi, sağ kenardaki lacivert defterden geliyor.

## Tek bir sınırı değiştirince ne oluyor?

Her denemede yalnızca **bir** sayıyı değiştirdim, diğer her şey aynı kaldı.

| Fotoğraf | Değişen sınır | Önce | Sonra | Ne oldu |
|---|---|---|---|---|
| Limon | sari S alt 95 → 150 | 21.0% | 20.7% | Limonun altındaki gölgede çıkan kumlu noktalar kayboldu, ama limonun parlayan yerinde delikler açıldı. Parlak yerde renk solgunlaşır, yani S düşer. (`karsilastirma/sari_S95_ve_S150.png`: solda önce, sağda sonra) |
| Limon | sari H alt 19 → 25 | 21.0% | 0.0% | Maske tamamen siyah oldu. Bu limonun tonu 19–24 arasındaymış, aralığın dışında kaldı. |
| Yaprak | yesil V alt 35 → 120 | 21.7% | 0.6% | Yaprağın neredeyse tamamı kayboldu, çünkü koyu yeşil bir yaprağın parlaklığı düşük. (`karsilastirma/yesil_V35_ve_V120.png`) |
| Defter | mavi H üst 130 → 110 | 42.5% | 0.4% | Defter neredeyse tamamen kayboldu. Bu mavinin tonu 110'un üstündeymiş. |
| Kırmızı kutu | kırmızının ikinci aralığı (170–179) silindi | 12.1% | 9.9% | Kutunun bir kısmı maskeden çıktı. Kırmızı gerçekten çemberin iki ucuna dağılıyor. |

Ders: H aralığı yanlış seçilirse nesne tamamen kaybolur. S ve V sınırları ise daha çok gölgeleri ve parlak yerleri etkiler.

## Kutu ve merkez

Maske hazır olunca program:

1. Maskedeki beyaz bölgelerin dış sınırlarını (**kontur**) bulur.
2. Alanı 500 piksel kareden küçük olanları gürültü sayıp eler.
3. Kalanların en büyüğünün etrafına sarı bir kutu çizer, kutunun ortasına da bir nokta koyar.
4. Uygun bölge yoksa fotoğrafa hiçbir şey çizmez.

**Test sonuçları:**

| Komut | Bulunan bölge | 500 px²'den büyük | Sonuç |
|---|---|---|---|
| `kirmizi_kutu.webp kirmizi` | 1 | 1 | Kutu çizildi. Alan 115.940 px², kutu 448x314, merkez (644, 404). |
| `kirmizi_kutu.webp mavi` | 102 | 2 | Sağ kenardaki lacivert deftere kutu çizildi. 100 küçük leke elendi. |
| `mavi_defter.webp mavi` | 1 | 1 | Kutu çizildi. Alan 110.800 px², kutu 279x400. |
| `yesil_yaprak.webp yesil` | 4 | 1 | Kutu çizildi. Alan 56.448 px². |
| `sari_limon.webp sari` | 53 | 1 | Kutu çizildi. Gölgedeki 52 küçük leke elendi, kutu sadece limonun etrafında. |
| `mavi_defter.webp kirmizi` | 0 | 0 | **Kutu yok.** Kaydedilen sonuç, orijinal fotoğrafla piksel piksel aynı. |

## HSV eşiğini değiştirme notu

Yeşilin **V alt sınırını 35'ten 120'ye** çıkardım, başka hiçbir şeyi değiştirmedim (`karsilastirma/yesil_kutu_V35_ve_V120.png`):

| V alt | Bulunan bölge | En büyük bölgenin alanı | Kutu |
|---|---|---|---|
| 35 (asıl değer) | 4 | 56.448 px² | Bütün yaprağı çevreliyor (232x428). |
| 120 | 177 | 565 px² | Sadece sapın ve orta damarın etrafında ince bir şerit (12x174). |

**Neden?** Yaprak koyu yeşil, yani parlaklığı (V) düşük. V alt sınırı 120 olunca yaprağın büyük kısmı maskeden düşüyor, geriye sadece açık renkli orta damar ve parlayan noktalar kalıyor. Maske 177 küçük parçaya bölündüğü için en büyük parça bile 565 px² oluyor, 500 sınırını ancak geçiyor. Bu yüzden program yaprağın tamamı yerine o ince damarı "nesne" sanıyor.

Başka denemeler:
- Mavinin **V alt sınırı 55 → 80** yapılınca kırmızı kutu fotoğrafındaki lacivert defterin kutusu 476 pikselden 194 piksel yüksekliğe indi. Koyu defterin gölgede kalan kısmı maskeden düştü. Parlak mavi defter ise bundan neredeyse hiç etkilenmedi.
- Sarının **S alt sınırı 95 → 150** yapılınca limondaki bölge sayısı 53'ten 4'e indi (gölgedeki lekeler kayboldu). Kutu ise neredeyse aynı kaldı, çünkü o lekeler zaten 500 px² filtresine takılıyordu.

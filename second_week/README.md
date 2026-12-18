# 2. Hafta: El hareketi

IEEE Görüntü İşleme Ekibi'nin 2. hafta projesi. Program kameradan görüntü alır, MediaPipe Hand Landmarker ile bir elin 21 noktasını bulur ve noktaları bağ çizgileriyle ekrana çizer. Kamera aynalanır, yani sağ elin ekranın sağında görünür.

Ekranın sol üstünde elin pozu yazar:

| Etiket | Ne zaman |
|---|---|
| SIKISTIRMA | Orta parmak düz ve uç oranı 0,30'un altında (en öncelikli kural) |
| ACIK EL | İşaret, orta, yüzük ve serçe parmağın dördü de düz |
| YUMRUK | Dört parmağın dördü de bükülü |
| DIGER POZ | El var ama yukarıdakilerden hiçbiri değil |
| GECERSIZ KARE | El çok küçük göründüğü için oran hesaplanamadı |
| EL YOK | Karede el bulunamadı |

**Uç oranı:** başparmak ucu (4) ile işaret parmağı ucu (8) arasındaki mesafe, bilek (0) ile orta parmak kökü (9) arasındaki mesafeye bölünür. İki uç arasındaki çizgi mor renkte çizilir. Bölme sayesinde oran, el kameraya yaklaşsa da uzaklaşsa da aşağı yukarı aynı kalır.

## Kurulum

Terminalde `second_week` klasörüne geç ve bu haftaya özel ayrı bir sanal ortam kur:

```bash
cd second_week
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

`requirements.txt` yalnızca MediaPipe'ı kurar. MediaPipe kendi OpenCV paketini (`opencv-contrib-python`) ve NumPy'ı da getirir, bu yüzden ayrıca `opencv-python` kurma: aynı ortamda iki OpenCV paketi çakışır.

## Modeli indir

El noktalarını bulan model ayrı bir dosya. `second_week` klasöründeyken indir:

```bash
curl -L -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

Dosya yaklaşık 7,5 MB. Git'e eklenmez (`.gitignore` içinde), herkes kendisi indirir.

## Çalıştırma

```bash
.venv/bin/python el_hareketi.py
```

Kamera açılamazsa (izin yoksa ya da kamera başka uygulamadaysa) yerel bir videoyla dene:

```bash
.venv/bin/python el_hareketi.py --video klip.mp4
```

Çıkmak için görüntü penceresine tıklayıp `q` tuşuna bas. Program kapanırken kamerayı bırakır.

İlk çalıştırmada macOS kamera izni sorabilir: Sistem Ayarları > Gizlilik ve Güvenlik > Kamera bölümünden Cursor'a (ya da Terminal'e) izin ver ve uygulamayı yeniden aç.

## Sıkıştırma ile tıklama

Program sıkıştırmayı ayrıca bir durum takibiyle izler ve ekranın üçüncü satırında gösterir:

- **BEKLIYOR:** Başta ve el görüntüden çıkınca. Uç oranı art arda 3 kare 0,50'nin üstünde olursa (parmaklar açık) **HAZIR** olur.
- **HAZIR:** Orta parmak açıkken uç oranı art arda 3 kare 0,30'un altında olursa tek bir tıklama olur, terminale `TIKLAMA #1` yazılır ve durum **KAPALI** olur.
- **KAPALI:** Parmaklar kapalı kaldıkça yeni tıklama olmaz. Yeniden tıklamak için parmakları açıp tekrar HAZIR olmak gerekir.

Oran iki eşiğin arasındayken durum değişmez. Tıklama sayacı ekranda görünür, program kapanırken toplamı terminale yazılır.

## Hedef daire

Ekranın ortasında kalın bir hedef daire, sağ üstte hedefin şu anki rengini gösteren bir kare ve **Sayac** vardır. İşaret parmağının ucu sarı bir halkayla imleç olarak işaretlenir. İmleç hedefin içindeyken halkanın ortası da dolar.

Bir tıklama olayı geldiğinde imleç hedefin içindeyse hedef sıradaki renge geçer (KIRMIZI, YESIL, MAVI, TURUNCU, PEMBE, sonra yine KIRMIZI) ve sayaç bir artar. Hedef dışındaki tıklamalar rengi ve sayacı değiştirmez, terminale "hedef disinda" yazılır. Sol üstteki ACIK EL / YUMRUK etiketleri ve oran yerinde kalır.

### Durum testleri

Beş durumu kamera olmadan `senaryo_testi.py` ile denedim. Bu dosya MediaPipe'ın her karede vereceği bilgileri (el var mı, oran, orta parmak düz mü, imleç nerede) elle uydurup tıklama takibine ve hedefe verir. Saniyede 30 kare varsayılır, durumlar aynı oturumda sırayla oynatılır. Başlangıçta renk KIRMIZI, sayaç 0.

```bash
.venv/bin/python senaryo_testi.py
```

| Durum | Beklenen | Gerçekleşen (senaryo testi) |
|---|---|---|
| Daireye işaret edip birleştirme | Tek tıklama, renk değişir, sayaç 1 olur | 1 tıklama olayı, renk YESIL, sayaç 1, durum KAPALI |
| Birleşik tutma (1 saniye) | Yeni tıklama yok, renk ve sayaç aynı kalır | 0 tıklama olayı, renk YESIL, sayaç 1, durum KAPALI |
| Açıp ikinci kez birleştirme | İkinci tıklama, renk bir daha değişir, sayaç 2 olur | 1 tıklama olayı, renk MAVI, sayaç 2, durum KAPALI |
| Hedef dışında birleştirme | Tıklama olayı olur ama renk ve sayaç değişmez | 1 tıklama olayı, renk MAVI, sayaç 2, durum KAPALI |
| Eli görüntüden çıkarma | Tıklama yok, durum BEKLIYOR'a döner, renk ve sayaç aynı kalır | 0 tıklama olayı, renk MAVI, sayaç 2, durum BEKLIYOR |

Aynı beş durumu kamerada da dene ve sonucu yaz:

| Durum | Beklenen | Gerçekleşen (kamera) |
|---|---|---|
| Daireye işaret edip birleştirme | Tek tıklama, renk değişir, sayaç 1 olur | |
| Birleşik tutma (1 saniye) | Yeni tıklama yok, renk ve sayaç aynı kalır | |
| Açıp ikinci kez birleştirme | İkinci tıklama, renk bir daha değişir, sayaç 2 olur | |
| Hedef dışında birleştirme | Tıklama olayı olur ama renk ve sayaç değişmez | |
| Eli görüntüden çıkarma | Tıklama yok, durum BEKLIYOR'a döner, renk ve sayaç aynı kalır | |

### Arkadaşla deneme: yakın, uzak ve eşik değişikliği

Her kişi hedefe 5 kez yakından (el kameraya yaklaşık 30 cm) ve 5 kez uzaktan (yaklaşık 1 m) basar. Önce varsayılan eşikle, sonra değiştirilmiş eşikle dene:

```bash
.venv/bin/python el_hareketi.py
```

```bash
.venv/bin/python el_hareketi.py --sikistirma-esigi 0.40
```

**Doğru**: hedefe basmak istedin ve sayaç arttı. **Kaçan**: bastın ama sayaç artmadı. **Yanlış tıklama**: basmak istemediğin halde terminale TIKLAMA yazıldı (örneğin elini indirirken ya da parmaklarını gevşetirken).

| Kişi | Mesafe | Eşik | Deneme | Doğru | Kaçan | Yanlış tıklama |
|---|---|---|---|---|---|---|
| | Yakın | 0,30 (varsayılan) | 5 | | | |
| | Uzak | 0,30 (varsayılan) | 5 | | | |
| | Yakın | 0,40 | 5 | | | |
| | Uzak | 0,40 | 5 | | | |
| | Yakın | 0,30 (varsayılan) | 5 | | | |
| | Uzak | 0,30 (varsayılan) | 5 | | | |
| | Yakın | 0,40 | 5 | | | |
| | Uzak | 0,40 | 5 | | | |

Eşik değişikliğinin yanlış tıklamaya etkisi (gözlem):

## Test sonucu

18 Aralık 2026'da yapılan kontroller:

- `senaryo_testi.py`: beş durumun beşi de beklendiği gibi (yukarıdaki tablo).
- Gerçek el fotoğraflarıyla: açık el ACIK EL, başparmak yukarı YUMRUK, V işareti ve yukarı işaret DIGER POZ, OK işareti SIKISTIRMA olarak etiketlendi. Aynı fotoğraf yarı boyuta küçültülünce uç oranı değişmedi (0,41).
- Fotoğraflar sırayla verildiğinde: V işareti ardından OK işareti 1 tıklama, aç, kapat, tut, yine aç, kapat 2 tıklama üretti. Başparmak işaret parmağının yanındayken açık el oranı 0,41-0,47 çıktığı için HAZIR olmak için başparmağı açmak gerekir.
- `--video` ile örnek klip baştan sona hatasız oynatıldı, `pip check` sorun bulmadı.
- Kamera ve arkadaşla deneme tabloları kamerada denendikçe doldurulacak.

## Eşikler

Eşikler ayarlanabilir. Varsayılanları görmek için `--help` yaz. Örnek:

```bash
.venv/bin/python el_hareketi.py --sikistirma-esigi 0.25 --acik-aci 150 --bukuk-aci 120 --en-kucuk-payda 20 --hazir-esigi 0.5 --art-arda-kare 3 --guven-esigi 0.5
```

Kaynak: [MediaPipe Hand Landmarker Python rehberi](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker?tab=Python)

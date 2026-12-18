# IEEE Görüntü İşleme Ekibi - 2. hafta: el hareketi
# Kameradan (ya da bir video dosyasından) kareleri okur, MediaPipe Hand Landmarker ile
# bir elin 21 noktasını bulur ve noktaları bağ çizgileriyle birlikte ekrana çizer.
# Başparmak ucu ile işaret parmağı ucu arasındaki oranı ölçer ve elin pozunu yazar:
# SIKISTIRMA, ACIK EL, YUMRUK, DIGER POZ ya da EL YOK.
# Sıkıştırmayı ayrıca bir durum takibiyle izler: parmaklar açılıp sonra kapanınca
# tek bir TIKLAMA olayı üretir, olayı terminale yazar ve tıklamaları sayar.
# Ekranın ortasında bir hedef daire vardır. İşaret parmağı ucu imleçtir: imleç hedefin
# içindeyken tıklanırsa hedef sıradaki renge geçer ve sayaç bir artar.
#
# Çalıştırmak için (second_week klasöründeyken):
#   .venv/bin/python el_hareketi.py                 kamerayla
#   .venv/bin/python el_hareketi.py --video klip.mp4  kamera yoksa yerel bir videoyla
# Eşikleri değiştirmek için, örneğin:
#   .venv/bin/python el_hareketi.py --sikistirma-esigi 0.25 --acik-aci 150
# Çıkmak için görüntü penceresindeyken q tuşuna bas.

import argparse
import math
import sys
import time
from pathlib import Path

import cv2
import mediapipe as mp

MODEL_YOLU = Path(__file__).parent / "hand_landmarker.task"
MODEL_ADRESI = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/1/hand_landmarker.task"
)
PENCERE_ADI = "El hareketi (cikmak icin q)"
NOKTA_RENGI = (0, 0, 255)  # BGR: kırmızı
CIZGI_RENGI = (0, 255, 0)  # BGR: yeşil
UC_CIZGISI_RENGI = (255, 0, 255)  # BGR: mor, başparmak ucu ile işaret ucu arasındaki çizgi
YAZI_RENGI = (255, 255, 255)  # BGR: beyaz
IMLEC_RENGI = (0, 255, 255)  # BGR: sarı

# Hedefin sırayla geçeceği renkler: (ekranda yazacak ad, BGR rengi).
HEDEF_RENKLERI = [
    ("KIRMIZI", (0, 0, 255)),
    ("YESIL", (0, 200, 0)),
    ("MAVI", (255, 80, 0)),
    ("TURUNCU", (0, 140, 255)),
    ("PEMBE", (180, 105, 255)),
]
HEDEF_YARICAP_ORANI = 0.15  # hedef dairenin yarıçapı, görüntünün kısa kenarının bu kadarı

# Ayarlanabilir eşikler (varsayılanlar). Komut satırından da değiştirilebilir, bkz. argumanlari_oku().
SIKISTIRMA_ESIGI = 0.30  # uçların oranı bunun altındaysa ve orta parmak açıksa SIKISTIRMA
ACIK_ACI_ESIGI = 160.0  # bir parmağın iki ekleminin açısı da bundan büyükse parmak DÜZ sayılır
BUKUK_ACI_ESIGI = 120.0  # bir parmağın kök ya da orta ekleminin açısı bundan küçükse parmak BÜKÜLÜ sayılır
EN_KUCUK_PAYDA = 20.0  # piksel; bilek ile orta parmak kökü arası bundan kısaysa kare geçersiz
HAZIR_ESIGI = 0.50  # uç oranı art arda birkaç kare bunun üstündeyse tıklamaya HAZIR olunur
ART_ARDA_KARE = 3  # bir koşulun sayılması için art arda kaç karede görülmesi gerektiği
GUVEN_ESIGI = 0.50  # MediaPipe'ın "burada bir el var" güven puanı bunun altındaysa el görülmemiş sayılır

# Elin 21 noktası arasındaki bağlar: (başlangıç noktası, bitiş noktası).
# 0 bilek; 1-4 başparmak, 5-8 işaret, 9-12 orta, 13-16 yüzük, 17-20 serçe parmak.
EL_BAGLARI = [
    (0, 1), (1, 2), (2, 3), (3, 4),          # başparmak
    (0, 5), (5, 6), (6, 7), (7, 8),          # işaret parmağı
    (5, 9), (9, 10), (10, 11), (11, 12),     # orta parmak
    (9, 13), (13, 14), (14, 15), (15, 16),   # yüzük parmağı
    (13, 17), (17, 18), (18, 19), (19, 20),  # serçe parmak
    (0, 17),                                 # avuç içinin alt kenarı
]

# Her parmağın dört noktası, kökten uca: (kök eklem, orta eklem, uç eklem, parmak ucu).
PARMAKLAR = {
    "isaret": (5, 6, 7, 8),
    "orta": (9, 10, 11, 12),
    "yuzuk": (13, 14, 15, 16),
    "serce": (17, 18, 19, 20),
}


def argumanlari_oku():
    """Komut satırındaki --video seçeneğini ve eşikleri okur."""
    ayristirici = argparse.ArgumentParser(description="Kamerada ya da videoda bir elin 21 noktasını ve pozunu gösterir.")
    ayristirici.add_argument("--video", help="Kamera yerine açılacak yerel video dosyası (ör. klip.mp4)")
    ayristirici.add_argument("--sikistirma-esigi", type=float, default=SIKISTIRMA_ESIGI,
                             help=f"SIKISTIRMA için uç oranı sınırı (varsayılan {SIKISTIRMA_ESIGI})")
    ayristirici.add_argument("--acik-aci", type=float, default=ACIK_ACI_ESIGI,
                             help=f"Düz parmak için en küçük eklem açısı, derece (varsayılan {ACIK_ACI_ESIGI})")
    ayristirici.add_argument("--bukuk-aci", type=float, default=BUKUK_ACI_ESIGI,
                             help=f"Bükülü parmak için en büyük eklem açısı, derece (varsayılan {BUKUK_ACI_ESIGI})")
    ayristirici.add_argument("--en-kucuk-payda", type=float, default=EN_KUCUK_PAYDA,
                             help=f"Oranın paydası için en küçük piksel mesafesi (varsayılan {EN_KUCUK_PAYDA})")
    ayristirici.add_argument("--hazir-esigi", type=float, default=HAZIR_ESIGI,
                             help=f"Tıklamaya hazır olmak için uç oranı sınırı (varsayılan {HAZIR_ESIGI})")
    ayristirici.add_argument("--art-arda-kare", type=int, default=ART_ARDA_KARE,
                             help=f"Bir koşulun kaç kare art arda görülmesi gerektiği (varsayılan {ART_ARDA_KARE})")
    ayristirici.add_argument("--guven-esigi", type=float, default=GUVEN_ESIGI,
                             help=f"MediaPipe'ın eli bulmak ve izlemek için istediği en düşük güven puanı (varsayılan {GUVEN_ESIGI})")
    return ayristirici.parse_args()


def el_bulucuyu_olustur(guven_esigi=GUVEN_ESIGI):
    """Modeli yükler ve video modunda çalışan bir Hand Landmarker hazırlar.
    guven_esigi: MediaPipe bu puanın altında kalan elleri hiç döndürmez, yani el "güvenle görülmüyor" sayılır."""
    if not MODEL_YOLU.exists():
        sys.exit(
            f"HATA: Model dosyası bulunamadı: {MODEL_YOLU.name}\n"
            "second_week klasöründe şu komutla indir:\n"
            f"  curl -L -o hand_landmarker.task {MODEL_ADRESI}"
        )

    secenekler = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL_YOLU)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=guven_esigi,
        min_hand_presence_confidence=guven_esigi,
        min_tracking_confidence=guven_esigi,
    )
    return mp.tasks.vision.HandLandmarker.create_from_options(secenekler)


def kaynagi_ac(video_yolu):
    """Video verildiyse onu, verilmediyse kamerayı açar."""
    if video_yolu:
        if not Path(video_yolu).exists():
            sys.exit(f"HATA: '{video_yolu}' diye bir video dosyası bulunamadı.")
        kaynak = cv2.VideoCapture(video_yolu)
        if not kaynak.isOpened():
            sys.exit(f"HATA: '{video_yolu}' açılamadı. MP4 ya da MOV gibi bir video dosyası dene.")
        return kaynak

    kaynak = cv2.VideoCapture(0)
    if not kaynak.isOpened():
        sys.exit(
            "HATA: Kamera açılamadı.\n"
            "- Sistem Ayarları > Gizlilik ve Güvenlik > Kamera bölümünden\n"
            "  programı çalıştırdığın uygulamaya (Cursor ya da Terminal) izin ver, sonra onu kapatıp yeniden aç.\n"
            "- Kamerayı başka bir uygulama (Zoom, FaceTime) kullanıyor olabilir, onu kapat.\n"
            "- Kamera olmadan bir videoyla dene:  .venv/bin/python el_hareketi.py --video klip.mp4"
        )
    return kaynak


def piksele_cevir(el_noktalari, genislik, yukseklik):
    """MediaPipe'ın 0-1 arasındaki noktalarını piksele çevirir: her nokta (x, y, z) olur.
    z (derinlik) de x ile aynı ölçekte verildiği için genişlikle çarpılır."""
    return [(nokta.x * genislik, nokta.y * yukseklik, nokta.z * genislik) for nokta in el_noktalari]


def mesafe(a, b):
    """İki nokta arasındaki düz çizgi uzunluğu (ekran düzleminde, x ve y ile), piksel."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


def eklem_acisi(a, b, c):
    """b noktasındaki açı, derece: a-b ve c-b kollarının arasındaki açı.
    Düz parmakta yaklaşık 180, tam bükülü parmakta çok daha küçük olur."""
    v1 = [a[i] - b[i] for i in range(3)]
    v2 = [c[i] - b[i] for i in range(3)]
    uzunluk = math.hypot(*v1) * math.hypot(*v2)
    if uzunluk == 0:
        return 180.0
    cos_deger = sum(v1[i] * v2[i] for i in range(3)) / uzunluk
    cos_deger = max(-1.0, min(1.0, cos_deger))  # yuvarlama hatası acos'u bozmasın
    return math.degrees(math.acos(cos_deger))


def parmak_durumu(noktalar, parmak, esikler):
    """Bir parmağın 'duz', 'bukuk' ya da 'arada' olduğunu eklem açılarına bakarak söyler."""
    bilek = noktalar[0]
    kok, orta, uc_eklem, uc = (noktalar[i] for i in PARMAKLAR[parmak])
    kok_eklem_acisi = eklem_acisi(bilek, kok, orta)  # parmağın avuçla birleştiği eklem
    orta_eklem_acisi = eklem_acisi(kok, orta, uc_eklem)
    uc_eklem_acisi = eklem_acisi(orta, uc_eklem, uc)

    # Yumrukta parmak en çok kök ve orta eklemden bükülür; ikisinden biri yeterince kapalıysa bükülü say.
    if kok_eklem_acisi < esikler.bukuk_aci or orta_eklem_acisi < esikler.bukuk_aci:
        return "bukuk"
    if orta_eklem_acisi > esikler.acik_aci and uc_eklem_acisi > esikler.acik_aci:
        return "duz"
    return "arada"


def uc_orani(noktalar, esikler):
    """4 (başparmak ucu) ile 8 (işaret ucu) arasını, 0 (bilek) ile 9 (orta parmak kökü) arasına böler.
    Payda çok küçükse oran güvenilmez: None döndürür ve kare geçersiz sayılır."""
    payda = mesafe(noktalar[0], noktalar[9])
    if payda < esikler.en_kucuk_payda:
        return None
    return mesafe(noktalar[4], noktalar[8]) / payda


def poz_bul(oran, durumlar, esikler):
    """Oran ve parmak durumlarından pozun adını çıkarır. Kuralların sırası önceliği belirler."""
    if oran is None:
        return "GECERSIZ KARE"
    if durumlar["orta"] == "duz" and oran < esikler.sikistirma_esigi:
        return "SIKISTIRMA"  # öncelikli kural
    if all(durum == "duz" for durum in durumlar.values()):
        return "ACIK EL"
    if all(durum == "bukuk" for durum in durumlar.values()):
        return "YUMRUK"
    return "DIGER POZ"


class SikistirmaTakibi:
    """Sıkıştırma hareketini kareler boyunca izler ve tıklama olaylarını üretir.

    Üç durum var:
      BEKLIYOR: açık parmakları görmeyi bekliyor (program başında ve el kaybolunca).
      HAZIR:    parmaklar açık görüldü, sıkıştırma gelirse tıklama olacak.
      KAPALI:   tıklama oldu, parmaklar hâlâ kapalı; yeniden açılana kadar yeni tıklama yok.
    """

    def __init__(self, esikler):
        self.esikler = esikler
        self.durum = "BEKLIYOR"
        self.acik_sayac = 0  # oranın art arda kaç karedir hazır eşiğinin üstünde olduğu
        self.kapali_sayac = 0  # orta parmak açıkken oranın art arda kaç karedir sıkıştırma eşiğinin altında olduğu
        self.tiklama_sayisi = 0

    def guncelle(self, el_guvenli, oran, orta_duz):
        """Her karede bir kez çağrılır. Bu karede tıklama olduysa True döndürür."""
        if not el_guvenli or oran is None:
            # El kayboldu ya da güvenilmez: sayaçları sıfırla, yeniden açık parmak görmeyi bekle.
            self.acik_sayac = 0
            self.kapali_sayac = 0
            self.durum = "BEKLIYOR"
            return False

        # "Art arda" sayıyoruz: koşul bozulduğu karede sayaç sıfıra döner.
        self.acik_sayac = self.acik_sayac + 1 if oran > self.esikler.hazir_esigi else 0
        kapali = orta_duz and oran < self.esikler.sikistirma_esigi
        self.kapali_sayac = self.kapali_sayac + 1 if kapali else 0

        if self.durum in ("BEKLIYOR", "KAPALI") and self.acik_sayac >= self.esikler.art_arda_kare:
            self.durum = "HAZIR"
        elif self.durum == "HAZIR" and self.kapali_sayac >= self.esikler.art_arda_kare:
            self.durum = "KAPALI"
            self.tiklama_sayisi += 1
            return True

        # Oran iki eşiğin arasındaysa yukarıdaki koşullar tutmaz ve durum olduğu gibi kalır.
        return False


class HedefOyunu:
    """Ekranın ortasındaki hedef daireyi, rengini ve isabet sayacını tutar."""

    def __init__(self):
        self.renk_sirasi = 0  # HEDEF_RENKLERI listesinde şu anki rengin sırası
        self.isabet_sayisi = 0

    def daire(self, genislik, yukseklik):
        """Hedefin merkezini ve yarıçapını görüntü boyutuna göre hesaplar."""
        merkez = (genislik // 2, yukseklik // 2)
        yaricap = int(min(genislik, yukseklik) * HEDEF_YARICAP_ORANI)
        return merkez, yaricap

    def icinde_mi(self, imlec, genislik, yukseklik):
        """İmleç hedef dairenin içinde mi? Merkeze uzaklık yarıçaptan küçükse içindedir."""
        if imlec is None:
            return False
        merkez, yaricap = self.daire(genislik, yukseklik)
        return math.hypot(imlec[0] - merkez[0], imlec[1] - merkez[1]) <= yaricap

    def tiklama_geldi(self, imlec, genislik, yukseklik):
        """Bir tıklama olayı geldiğinde çağrılır. İmleç hedefteyse rengi değiştirir,
        sayacı bir artırır ve True döndürür. Hedef dışındaysa hiçbir şeyi değiştirmez."""
        if not self.icinde_mi(imlec, genislik, yukseklik):
            return False
        self.renk_sirasi = (self.renk_sirasi + 1) % len(HEDEF_RENKLERI)  # sona gelince başa dön
        self.isabet_sayisi += 1
        return True

    def ciz(self, kare, imlec):
        """Hedefi, renk göstergesini, sayacı ve imleci karenin üzerine çizer."""
        yukseklik, genislik = kare.shape[:2]
        merkez, yaricap = self.daire(genislik, yukseklik)
        renk_adi, renk = HEDEF_RENKLERI[self.renk_sirasi]

        # Hedef: kalın renkli halka, belirgin olsun diye dışında beyaz bir çizgi ve ortada artı işareti.
        cv2.circle(kare, merkez, yaricap, renk, 8)
        cv2.circle(kare, merkez, yaricap + 6, YAZI_RENGI, 2)
        cv2.line(kare, (merkez[0] - 15, merkez[1]), (merkez[0] + 15, merkez[1]), renk, 3)
        cv2.line(kare, (merkez[0], merkez[1] - 15), (merkez[0], merkez[1] + 15), renk, 3)

        # Renk göstergesi ve sayaç: sağ üst köşede dolu bir kare, yanında rengin adı ve sayaç.
        x = genislik - 260
        cv2.rectangle(kare, (x, 10), (x + 40, 50), renk, -1)
        cv2.rectangle(kare, (x, 10), (x + 40, 50), YAZI_RENGI, 2)
        yazi_yaz(kare, renk_adi, 0, x + 50)
        yazi_yaz(kare, f"Sayac: {self.isabet_sayisi}", 1, x)

        # İmleç: işaret parmağı ucunda sarı bir halka. Hedefin içindeyse içi de doluyor.
        if imlec is not None:
            nokta = (int(imlec[0]), int(imlec[1]))
            cv2.circle(kare, nokta, 14, IMLEC_RENGI, 3)
            if self.icinde_mi(imlec, genislik, yukseklik):
                cv2.circle(kare, nokta, 7, IMLEC_RENGI, -1)


def eli_ciz(kare, noktalar):
    """Bir elin 21 noktasını ve aralarındaki bağları karenin üzerine çizer."""
    pikseller = [(int(n[0]), int(n[1])) for n in noktalar]

    for baslangic, bitis in EL_BAGLARI:
        cv2.line(kare, pikseller[baslangic], pikseller[bitis], CIZGI_RENGI, 2)
    for piksel in pikseller:
        cv2.circle(kare, piksel, 5, NOKTA_RENGI, -1)


def yazi_yaz(kare, yazi, satir, x=15):
    """Okunması kolay olsun diye siyah kenarlı beyaz yazı yazar. Varsayılan yer sol üst köşe."""
    konum = (x, 40 + satir * 40)
    cv2.putText(kare, yazi, konum, cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 5)
    cv2.putText(kare, yazi, konum, cv2.FONT_HERSHEY_SIMPLEX, 1.0, YAZI_RENGI, 2)


def kareyi_isle(kare, sonuc, esikler, takip):
    """Bulunan eli çizer, oranı, pozu ve tıklama durumunu karenin üzerine yazar.
    Pozun adını, bu karede tıklama olup olmadığını ve imlecin (işaret parmağı ucu) yerini döndürür."""
    if not sonuc.hand_landmarks:
        takip.guncelle(False, None, False)
        yazi_yaz(kare, "EL YOK", 0)
        yazi_yaz(kare, f"Durum: {takip.durum}  Olay: {takip.tiklama_sayisi}", 2)
        return "EL YOK", False, None

    yukseklik, genislik = kare.shape[:2]
    noktalar = piksele_cevir(sonuc.hand_landmarks[0], genislik, yukseklik)
    eli_ciz(kare, noktalar)

    # Başparmak ucu (4) ile işaret ucu (8) arasındaki çizgi.
    cv2.line(kare, (int(noktalar[4][0]), int(noktalar[4][1])),
             (int(noktalar[8][0]), int(noktalar[8][1])), UC_CIZGISI_RENGI, 3)

    oran = uc_orani(noktalar, esikler)
    durumlar = {parmak: parmak_durumu(noktalar, parmak, esikler) for parmak in PARMAKLAR}
    poz = poz_bul(oran, durumlar, esikler)

    # Buraya geldiysek MediaPipe eli güven eşiğinin üstünde buldu (eşik el_bulucuyu_olustur içinde verildi).
    tiklandi = takip.guncelle(True, oran, durumlar["orta"] == "duz")

    yazi_yaz(kare, poz, 0)
    yazi_yaz(kare, f"Oran: {oran:.2f}" if oran is not None else "Oran: -", 1)
    yazi_yaz(kare, f"Durum: {takip.durum}  Olay: {takip.tiklama_sayisi}", 2)
    if takip.durum != "HAZIR":
        yazi_yaz(kare, f"Hazir olmak icin basparmagi ac (oran > {esikler.hazir_esigi:.2f})", 3)
    imlec = (noktalar[8][0], noktalar[8][1])  # işaret parmağı ucu
    return poz, tiklandi, imlec


if __name__ == "__main__":
    argumanlar = argumanlari_oku()
    kaynak = kaynagi_ac(argumanlar.video)
    el_bulucu = el_bulucuyu_olustur(argumanlar.guven_esigi)
    takip = SikistirmaTakibi(argumanlar)
    hedef = HedefOyunu()

    baslangic_zamani = time.monotonic()
    son_zaman_damgasi = -1

    try:
        while True:
            okundu, kare = kaynak.read()
            if not okundu:
                print("Video bitti." if argumanlar.video else "HATA: Kameradan görüntü alınamadı.")
                break

            if not argumanlar.video:
                kare = cv2.flip(kare, 1)  # kamerada ayna görüntüsü: sağ elin ekranın sağında görünür

            # OpenCV kareyi BGR sırasıyla tutar, MediaPipe ise RGB bekler.
            rgb = cv2.cvtColor(kare, cv2.COLOR_BGR2RGB)
            mp_kare = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

            # Zaman damgası milisaniye cinsinden ve her karede bir öncekinden büyük olmalı.
            zaman_damgasi = int((time.monotonic() - baslangic_zamani) * 1000)
            if zaman_damgasi <= son_zaman_damgasi:
                zaman_damgasi = son_zaman_damgasi + 1
            son_zaman_damgasi = zaman_damgasi

            sonuc = el_bulucu.detect_for_video(mp_kare, zaman_damgasi)
            onceki_durum = takip.durum
            _, tiklandi, imlec = kareyi_isle(kare, sonuc, argumanlar, takip)
            if takip.durum != onceki_durum:
                print(f"Durum: {onceki_durum} -> {takip.durum}")
            if tiklandi:
                yukseklik, genislik = kare.shape[:2]
                if hedef.tiklama_geldi(imlec, genislik, yukseklik):
                    print(f"TIKLAMA #{takip.tiklama_sayisi}: hedefte, yeni renk {HEDEF_RENKLERI[hedef.renk_sirasi][0]}, "
                          f"sayac {hedef.isabet_sayisi}")
                else:
                    print(f"TIKLAMA #{takip.tiklama_sayisi}: hedef disinda, renk ve sayac degismedi")
            hedef.ciz(kare, imlec)

            cv2.imshow(PENCERE_ADI, kare)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        print(f"Toplam tıklama: {takip.tiklama_sayisi}, hedefe isabet: {hedef.isabet_sayisi}")
        kaynak.release()
        el_bulucu.close()
        cv2.destroyAllWindows()

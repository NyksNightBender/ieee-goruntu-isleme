# IEEE Görüntü İşleme Ekibi - 2. hafta: kamerasız senaryo testi
# el_hareketi.py'deki tıklama takibini ve hedef daireyi, kamera olmadan, elle hazırlanmış
# kare dizileriyle dener. Her karede MediaPipe'ın vereceği bilgiyi biz uyduruyoruz:
# el var mı, uç oranı kaç, orta parmak düz mü, işaret parmağı ucu (imleç) nerede.
#
# Çalıştırmak için (second_week klasöründeyken):
#   .venv/bin/python senaryo_testi.py
# Sonuç, README'ye yapıştırılabilecek bir Markdown tablosu olarak yazılır.

import argparse

from el_hareketi import ART_ARDA_KARE, HAZIR_ESIGI, HEDEF_RENKLERI, SIKISTIRMA_ESIGI, HedefOyunu, SikistirmaTakibi

GENISLIK, YUKSEKLIK = 640, 480  # hayali kamera görüntüsü
SANIYEDEKI_KARE = 30
HEDEF_ICI = (320, 240)  # ekranın ortası: hedefin tam merkezi
HEDEF_DISI = (80, 80)  # sol üst köşe: hedefin dışı

# Hazır kare tipleri: (el görünüyor mu, uç oranı, orta parmak düz mü)
ACIK = (True, 0.80, True)  # parmaklar açık
SIKISTIR = (True, 0.15, True)  # başparmak ile işaret ucu birleşik, orta parmak açık
EL_YOK = (False, None, False)


def kareler(tip, imlec, adet):
    """Aynı kareden 'adet' tane üretir: her biri (el var mı, oran, orta düz mü, imleç)."""
    el_var, oran, orta_duz = tip
    return [(el_var, oran, orta_duz, imlec if el_var else None)] * adet


# Prompt'taki beş durum, sırayla ve aynı oturumda: (durumun adı, beklenen sonuç, kareler).
SENARYOLAR = [
    ("Daireye işaret edip birleştirme",
     "Tek tıklama, renk değişir, sayaç 1 olur",
     kareler(ACIK, HEDEF_ICI, 10) + kareler(SIKISTIR, HEDEF_ICI, 5)),
    ("Birleşik tutma (1 saniye)",
     "Yeni tıklama yok, renk ve sayaç aynı kalır",
     kareler(SIKISTIR, HEDEF_ICI, SANIYEDEKI_KARE)),
    ("Açıp ikinci kez birleştirme",
     "İkinci tıklama, renk bir daha değişir, sayaç 2 olur",
     kareler(ACIK, HEDEF_ICI, 10) + kareler(SIKISTIR, HEDEF_ICI, 5)),
    ("Hedef dışında birleştirme",
     "Tıklama olayı olur ama renk ve sayaç değişmez",
     kareler(ACIK, HEDEF_DISI, 10) + kareler(SIKISTIR, HEDEF_DISI, 5)),
    ("Eli görüntüden çıkarma",
     "Tıklama yok, durum BEKLIYOR'a döner, renk ve sayaç aynı kalır",
     kareler(ACIK, HEDEF_ICI, 10) + kareler(SIKISTIR, HEDEF_ICI, 2) + kareler(EL_YOK, None, 15)
     + kareler(SIKISTIR, HEDEF_ICI, 5)),
]


def calistir(esikler):
    takip = SikistirmaTakibi(esikler)
    hedef = HedefOyunu()
    satirlar = []

    for ad, beklenen, kare_listesi in SENARYOLAR:
        olay = 0
        for el_var, oran, orta_duz, imlec in kare_listesi:
            if takip.guncelle(el_var, oran, orta_duz):
                olay += 1
                hedef.tiklama_geldi(imlec, GENISLIK, YUKSEKLIK)
        gerceklesen = (f"{olay} tıklama olayı, renk {HEDEF_RENKLERI[hedef.renk_sirasi][0]}, "
                       f"sayaç {hedef.isabet_sayisi}, durum {takip.durum}")
        satirlar.append((ad, beklenen, gerceklesen))

    return satirlar


if __name__ == "__main__":
    ayristirici = argparse.ArgumentParser(description="Tıklama ve hedef davranışını kamerasız dener.")
    ayristirici.add_argument("--sikistirma-esigi", type=float, default=SIKISTIRMA_ESIGI)
    ayristirici.add_argument("--hazir-esigi", type=float, default=HAZIR_ESIGI)
    ayristirici.add_argument("--art-arda-kare", type=int, default=ART_ARDA_KARE)
    esikler = ayristirici.parse_args()

    print(f"Başlangıç: renk {HEDEF_RENKLERI[0][0]}, sayaç 0\n")
    print("| Durum | Beklenen | Gerçekleşen |")
    print("|---|---|---|")
    for ad, beklenen, gerceklesen in calistir(esikler):
        print(f"| {ad} | {beklenen} | {gerceklesen} |")

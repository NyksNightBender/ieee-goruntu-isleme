# IEEE Görüntü İşleme Ekibi - 1. hafta: renk takibi
# Bir fotoğrafı okur, BGR'den HSV'ye çevirir,
# seçilen rengin maskesini çıkarır, en büyük bölgeyi kutu ve merkez noktasıyla işaretler.
# Maske ve işaretli sonuç ciktilar/ klasörüne kaydedilir.
#
# Çalıştırmak için (first_week klasöründeyken):
#   .venv/bin/python renk_takibi.py ornekler/kirmizi_kutu.webp kirmizi
# Renk seçenekleri: kirmizi, mavi, yesil, sari (yazılmazsa kirmizi)

import sys
from pathlib import Path

import cv2
import numpy as np

DESTEKLENEN_UZANTILAR = {".jpg", ".jpeg", ".png", ".webp"}
EKRAN_EN_FAZLA_GENISLIK = 900
EN_KUCUK_ALAN = 500  # piksel kare; bundan küçük bölgeler gürültü sayılır
KUTU_RENGI = (80, 235, 255)  # BGR: sarı

# Her renk adı, bir veya daha fazla (alt, üst) HSV aralığıyla eşleşir: ((H, S, V), (H, S, V)).
araliklar = {
    "kirmizi": [((0, 100, 60), (10, 255, 255)), ((170, 100, 60), (179, 255, 255))],
    "mavi": [((100, 95, 55), (130, 255, 255))],
    "yesil": [((35, 70, 35), (80, 255, 255))],
    "sari": [((19, 95, 55), (35, 255, 255))],
}


def fotografi_oku(yol):
    """Fotoğrafı okur. Okuyamazsa Türkçe bir hata mesajıyla programı durdurur."""
    dosya = Path(yol)

    if not dosya.exists():
        sys.exit(f"HATA: '{yol}' diye bir dosya bulunamadı. Dosya adını ve klasörü kontrol et.")

    if dosya.suffix.lower() not in DESTEKLENEN_UZANTILAR:
        sys.exit(f"HATA: '{dosya.suffix}' uzantısı desteklenmiyor. Sadece JPG, PNG veya WebP kullan.")

    goruntu = cv2.imread(str(dosya))

    if goruntu is None:
        sys.exit(f"HATA: '{yol}' okunamadı. Dosya bozuk olabilir ya da gerçekten bir fotoğraf olmayabilir.")

    return goruntu


def ekrana_sigdir(goruntu):
    """Görüntü ekrandan genişse, oranını bozmadan küçültür."""
    genislik = goruntu.shape[1]
    if genislik <= EKRAN_EN_FAZLA_GENISLIK:
        return goruntu
    oran = EKRAN_EN_FAZLA_GENISLIK / genislik
    return cv2.resize(goruntu, None, fx=oran, fy=oran)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("KULLANIM: .venv/bin/python renk_takibi.py fotograf.jpg [kirmizi|mavi|yesil|sari]")

    secilen_renk = sys.argv[2] if len(sys.argv) > 2 else "kirmizi"
    if secilen_renk not in araliklar:
        sys.exit(f"HATA: '{secilen_renk}' diye bir renk seçeneği yok. Şunlardan birini yaz: kirmizi, mavi, yesil, sari")

    bgr = fotografi_oku(sys.argv[1])
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h = hsv[:, :, 0]

    print(f"H kanalı: en küçük {h.min()}, en büyük {h.max()}")
    print("Not: OpenCV'de H (renk tonu) 0-179 arasıdır. Renk çemberi 0-360 derecedir,")
    print("     ama bir baytta en fazla 255 saklanabildiği için OpenCV açıyı ikiye böler.")

    # Seçilen rengin bütün aralıkları aynı maskeye eklenir. Kırmızıda iki, diğerlerinde bir aralık var.
    mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for alt, ust in araliklar[secilen_renk]:
        mask = cv2.bitwise_or(mask, cv2.inRange(hsv, alt, ust))

    beyaz_piksel = cv2.countNonZero(mask)
    print(f"{secilen_renk} maskesi: {beyaz_piksel} beyaz piksel (fotoğrafın %{100 * beyaz_piksel / mask.size:.1f} kadarı)")
    if beyaz_piksel == 0:
        print(f"{secilen_renk} bulunamadı: maske tamamen siyah.")

    # Maskedeki beyaz bölgelerin dış sınırlarını bul, küçükleri ele, en büyüğünü seç.
    konturlar, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    uygun = [k for k in konturlar if cv2.contourArea(k) >= EN_KUCUK_ALAN]
    nesne = max(uygun, key=cv2.contourArea, default=None)
    print(f"Bulunan bölge: {len(konturlar)}, {EN_KUCUK_ALAN} piksel kareden büyük olan: {len(uygun)}")

    isaretli = bgr.copy()
    if nesne is not None:
        x, y, w, h = cv2.boundingRect(nesne)
        merkez = (x + w // 2, y + h // 2)
        cv2.rectangle(isaretli, (x, y), (x + w - 1, y + h - 1), KUTU_RENGI, 3)
        cv2.circle(isaretli, merkez, 5, KUTU_RENGI, -1)
        print(f"En büyük bölge: alan {cv2.contourArea(nesne):.0f} piksel kare, kutu {w}x{h}, merkez {merkez}")
    else:
        print("Uygun bölge yok: fotoğraf kutusuz kaldı.")

    cikti_klasoru = Path("ciktilar")
    cikti_klasoru.mkdir(exist_ok=True)
    on_ek = f"{Path(sys.argv[1]).stem}_{secilen_renk}"
    cv2.imwrite(str(cikti_klasoru / f"{on_ek}_maske.png"), mask)
    cv2.imwrite(str(cikti_klasoru / f"{on_ek}_sonuc.png"), isaretli)
    print(f"Kaydedildi: ciktilar/{on_ek}_maske.png ve ciktilar/{on_ek}_sonuc.png")

    kaynak_goster = ekrana_sigdir(isaretli)
    cv2.imshow("Sonuc", kaynak_goster)
    cv2.moveWindow("Sonuc", 50, 80)

    maske_baslik = f"{secilen_renk} maskesi (beyaz = {secilen_renk})"
    cv2.imshow(maske_baslik, ekrana_sigdir(mask))
    cv2.moveWindow(maske_baslik, 50 + kaynak_goster.shape[1] + 20, 80)
    print("Pencereleri kapatmak için pencerelerden birine tıklayıp bir tuşa bas.")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

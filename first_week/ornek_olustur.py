# Denemek için örnek fotoğraflar üretir:
#   ornek.png         soldan sağa gökkuşağı (H kanalını incelemek için)
#   kirmizi_kutu.png  masada gölgeli kırmızı bir kutu
#   kirmizisiz.png    aynı masa, kırmızı yerine mavi kutu ve yeşil top
# Çalıştırmak için (first_week klasöründeyken):
#   .venv/bin/python ornek_olustur.py

import cv2
import numpy as np

genislik, yukseklik = 600, 300

hsv = np.zeros((yukseklik, genislik, 3), dtype=np.uint8)
hsv[:, :, 0] = np.linspace(0, 179, genislik).astype(np.uint8)
hsv[:, :, 1] = 255
hsv[:, :, 2] = 255

bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
cv2.imwrite("ornek.png", bgr)
print("ornek.png kaydedildi.")


def masa():
    """Bej bir masa: yukarıdan aşağıya hafifçe kararan, biraz kumlu bir zemin."""
    zemin = np.zeros((400, 600, 3), dtype=np.uint8)
    for satir in range(400):
        zemin[satir, :] = (170 - satir // 8, 200 - satir // 8, 215 - satir // 8)
    gurultu = np.random.default_rng(1).integers(-6, 7, zemin.shape)
    return np.clip(zemin.astype(int) + gurultu, 0, 255).astype(np.uint8)


def kutu_ciz(resim, on_yuz, ust_yuz, yan_yuz):
    """Üç yüzü görünen bir kutu çizer. Yüzlerin parlaklığı farklı, böylece gölge oluşur."""
    cv2.ellipse(resim, (300, 330), (190, 30), 0, 0, 360, (90, 110, 125), -1)  # kutunun gölgesi
    cv2.fillPoly(resim, [np.array([(160, 150), (210, 100), (450, 100), (400, 150)])], ust_yuz)
    cv2.fillPoly(resim, [np.array([(400, 150), (450, 100), (450, 270), (400, 320)])], yan_yuz)
    cv2.rectangle(resim, (160, 150), (400, 320), on_yuz, -1)


kirmizi = masa()
kutu_ciz(kirmizi, on_yuz=(30, 30, 200), ust_yuz=(70, 70, 235), yan_yuz=(20, 15, 130))
cv2.imwrite("kirmizi_kutu.png", kirmizi)
print("kirmizi_kutu.png kaydedildi.")

kirmizisiz = masa()
kutu_ciz(kirmizisiz, on_yuz=(200, 90, 30), ust_yuz=(235, 130, 70), yan_yuz=(140, 60, 20))
cv2.circle(kirmizisiz, (520, 280), 45, (40, 170, 40), -1)
cv2.imwrite("kirmizisiz.png", kirmizisiz)
print("kirmizisiz.png kaydedildi.")

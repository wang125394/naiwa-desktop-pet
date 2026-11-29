import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QImage, QBitmap, QRegion
from PyQt5.QtCore import Qt
app = QApplication(sys.argv)
img = QImage(50, 50, QImage.Format_Grayscale8)
img.fill(0)
for y in range(10, 30):
    for x in range(5, 20):
        img.setPixel(x, y, 255)
bm = QBitmap.fromImage(img)
print("fromImage region", QRegion(bm).boundingRect(), QRegion(bm).isEmpty())
# 用 mono + packbits
import numpy as np
acc = (np.frombuffer(img.constBits(), np.uint8).reshape(50, img.bytesPerLine())[:, :50]) > 96
bits = np.packbits(acc, axis=1)
pad = (-bits.shape[1]) % 4
if pad:
    bits = np.hstack([bits, np.zeros((50, pad), np.uint8)])
print("stride", bits.shape[1])
mi = QImage(bits.tobytes(), 50, 50, bits.shape[1], QImage.Format_Mono)
print("mono region", QRegion(QBitmap.fromImage(mi)).boundingRect())
print("mono->bitmap null", QBitmap.fromImage(mi).isNull())


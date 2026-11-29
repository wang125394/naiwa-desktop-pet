import sys, os
sys.path.insert(0, "src")
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QRegion, QPixmap
from PyQt5.QtCore import Qt
import pet as P

app = QApplication(sys.argv)
w = P.Pet()
print("mask region:", w.mask().boundingRect())
pm = w.scaled["idle"]
print("pm size", pm.size(), "hasalpha", pm.hasAlphaChannel())
bm = pm.mask()
print("bitmap null?", bm.isNull(), bm.size())
reg = QRegion(bm)
print("region from mask bm:", reg.boundingRect(), reg.isEmpty())
grab = w.grab()
grab.save("build/grab.png")
print("grab saved", grab.size())
# 统计非透明像素
img = grab.toImage()
import numpy as np
a = np.frombuffer(img.constBits(), np.uint8).reshape(img.height(), img.bytesPerLine())
print("grab mean", a.mean())

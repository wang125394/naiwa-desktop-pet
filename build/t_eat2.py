# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen
from PyQt5.QtCore import Qt, QPointF, QRectF

app = QApplication(sys.argv)
w = pet.Pet()
w.feet = QPointF(0, 0)
it = {"name": "C:/Windows/notepad.exe", "x": 200.0, "y": 300.0, "r": 276.0, "b": 376.0}
w.approach_icon(it, 1.0)
w.eat_to = QPointF(w.file_anchor)
w.feet = QPointF(w.file_anchor)
w.set_state("eat_open")
w.show_food = False

shots = []
for t in (0.0, 0.10, 0.20, 0.32, 0.50):
    w.t = t
    w.repaint()
    pm = QPixmap(w.size()); pm.fill(Qt.transparent); w.render(pm)
    # 把图标按真实位置画上去
    ic = w.icon_center
    local = w.mapFromGlobal(ic.toPoint())
    r = QRectF(local.x() - 23, local.y() - 23, 46, 46)
    out = QPixmap(pm.width(), pm.height()); out.fill(Qt.white)
    p = QPainter(out)
    p.drawPixmap(0, 0, pm)
    p.setPen(QPen(QColor(70, 130, 220), 2))
    p.setBrush(QColor(240, 246, 255))
    p.drawRoundedRect(r, 8, 8)
    p.end()
    shots.append(out)

cw, ch = 300, 400
sheet = QPixmap(cw * len(shots), ch); sheet.fill(Qt.white)
p = QPainter(sheet)
for i, s in enumerate(shots):
    p.drawPixmap(i * cw, 0, s.scaled(cw, ch, Qt.KeepAspectRatio, Qt.SmoothTransformation))
p.end()
sheet.save(r"build\eat_reach.png")
print("saved")

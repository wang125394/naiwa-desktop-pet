# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)
w = pet.Pet()

def grab(t):
    pm = QPixmap(w.size()); pm.fill(Qt.transparent); w.render(pm); return pm.copy()

shots = []
for code in ("light", "ball", "squat"):
    w.play_action(code)
    for i in range(4):
        w.action_t = i * 0.30
        w.repaint()
        shots.append(grab(0))

cw, ch = 250, 330
out = QPixmap(cw * 4, ch * 3); out.fill(Qt.white)
p = QPainter(out)
for k, s in enumerate(shots):
    r, c = divmod(k, 4)
    p.drawPixmap(c * cw, r * ch, s.scaled(cw, ch, Qt.KeepAspectRatio, Qt.SmoothTransformation))
p.end()
out.save(r"build\act_seq.png")
print("saved build\\act_seq.png")

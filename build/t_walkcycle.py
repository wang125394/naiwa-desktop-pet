import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)
w = pet.Pet()
w.after_eat_leave = False
w.state = "walk_to_file"
w.face_dir = -1.0

def snap():
    pm = QPixmap(w.size()); pm.fill(Qt.transparent); w.render(pm); return pm.copy()

shots = []
# 6 帧覆盖一个完整步态周期（3.6Hz -> 单帧 0.278s）
for i in range(6):
    w.t = 0.139 + i * 0.278
    shots.append(snap())

cw, ch = 250, 330
out = QPixmap(cw * 6, ch); out.fill(Qt.white)
p = QPainter(out)
for k, s in enumerate(shots):
    p.drawPixmap(k * cw, 0, s.scaled(cw, ch, Qt.KeepAspectRatio, Qt.SmoothTransformation))
p.end()
out.save(r"build\walk_cycle.png")
print("ok")

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)
w = pet.Pet()
w.after_eat_leave = False
w.state = "walk_away"

def snap():
    pm = QPixmap(w.size()); pm.fill(Qt.transparent); w.render(pm); return pm.copy()

shots = []
ts = [0.55 + i * 0.081 for i in range(8)]
for t in ts:
    w.t = t
    w.mirror = int(t * 12.4) % 2 == 0   # 与 step 里一致
    shots.append(snap())

cw, ch = 240, 310
out = QPixmap(cw * 4, ch * 2); out.fill(Qt.white)
p = QPainter(out)
for k, s in enumerate(shots):
    r, c = divmod(k, 4)
    p.drawPixmap(c * cw, r * ch, s.scaled(cw, ch, Qt.KeepAspectRatio, Qt.SmoothTransformation))
p.end()
out.save(r"build\run_seq.png")
print("ok")

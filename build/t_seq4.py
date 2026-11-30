import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)
w = pet.Pet()
w.after_eat_leave = False
w.mirror = False
w.show()

def snap():
    pm = QPixmap(w.size())
    pm.fill(Qt.transparent)
    w.render(pm)
    return pm.copy()

shots = []
for t in [0.3, 0.6, 0.9, 1.2, 1.5, 1.8]:
    w.state = "walk_to_file"; w.t = t; w.face_dir = -1.0
    shots.append(snap())

w.state = "eat_open"; w.t = 0.05; w.show_food = True
shots.append(snap())
w.t = 0.5; shots.append(snap())
w.state = "lick"; w.t = 0.3; shots.append(snap())

cols = 4
cw, ch = 230, 300
out = QPixmap(cw * cols, ch * 2)
out.fill(Qt.white)
p = QPainter(out)
for k, s in enumerate(shots):
    r, c = divmod(k, cols)
    p.drawPixmap(c * cw, r * ch, s.scaled(cw, ch, Qt.KeepAspectRatio, Qt.SmoothTransformation))
p.end()
out.save(r"build\seq_check.png")

w.mirror = False
print("mouth_h", round(w.mouth_h(),1), "mouth_dx", round(w.mouth_dx(),1))
w.mirror = True
print("mirror mouth_dx", round(w.mouth_dx(),1))

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter

app = QApplication(sys.argv)
w = pet.Pet()
w.state = "walk_away"
w.t = 0.0
w.after_eat_leave = False
w.mirror = False
w.show()

ts = [0.55 + i * 0.0806 for i in range(8)]
shots = []
pm = QPixmap(w.size())
for t in ts:
    w.t = t
    pm.fill(pet.Qt.GlobalColor.transparent if hasattr(pet,"Qt") else __import__("PyQt5.QtCore",fromlist=["Qt"]).Qt.transparent)
    w.render(pm)
    shots.append(pm.copy())

cols = 4
cw, ch = 240, 310
out = QPixmap(cw * cols, ch * 2)
out.fill(pet.Qt.GlobalColor.transparent if hasattr(pet,"Qt") else __import__("PyQt5.QtCore",fromlist=["Qt"]).Qt.transparent)
p = QPainter(out)
for k, s in enumerate(shots):
    r, c = divmod(k, cols)
    p.drawPixmap(c * cw, r * ch, s.scaled(cw, ch, 1, 1))
p.end()
out.save(r"build\run_seq.png")
print("win size", w.size())
for t in ts:
    w.t = t
    print(round(t, 2), w.pose()[0])

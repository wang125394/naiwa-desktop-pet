import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer, QPointF, Qt
from PyQt5.QtGui import QPixmap, QPainter

app = QApplication(sys.argv)
w = pet.Pet()
w.after_eat_leave = False
w.feet = QPointF(200, 400)
w.show()
w.walk_speed = 300
w.walk_target = QPointF(900, 400)
w.face_dir = -1.0
w.mirror = False
w.state = "walk_to_file"
w.t = 0.0

shots = []
keys = []

def tick():
    dt = 0.05
    w.step(dt)
    w.update()
    keys.append(w.pose()[0])
    if len(shots) < 6 and len(keys) % 6 == 0:
        pm = QPixmap(w.size()); pm.fill(Qt.transparent); w.render(pm)
        shots.append(pm.copy())
    if len(shots) >= 6 or w.state != "walk_to_file":
        cw, ch = 250, 330
        out = QPixmap(cw * len(shots), ch); out.fill(Qt.white)
        p = QPainter(out)
        for k, s in enumerate(shots):
            p.drawPixmap(k * cw, 0, s.scaled(cw, ch, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        p.end()
        out.save(r"build\live_walk.png")
        print("state:", w.state, "keys:", keys[:30])
        app.quit()
        return
    QTimer.singleShot(45, tick)

QTimer.singleShot(200, tick)
app.exec_()

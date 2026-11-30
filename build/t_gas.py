import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer, QPointF, QRectF
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show()
desk = os.path.join(os.path.expanduser("~"), "Desktop")
f = os.path.join(desk, "气体消散测试.txt")
open(f, "w", encoding="utf-8").write("gas\n")
w.target_path = f
w.eaten_backup = P.backup_file(f)
w.feet = QPointF(760, 1000); w.sync_window()
w.icon_rect = QRectF(620, 900, 90, 80)
w.set_state("chew")
shots = {}


def cap(name):
    app.processEvents()
    app.primaryScreen().grabWindow(0, int(w.x()) - 130, int(w.y()) - 20, w.width() + 260, w.height() + 60).save("build/" + name + ".png")


def tick():
    w.t += 0.016
    w.step(0.016)
    w.update()
    if w.state == "poop":
        for k, thr in (("g1", 1.05), ("g2", 1.35), ("g3", 1.65)):
            if k not in shots and w.t > thr:
                shots[k] = True
                cap(k)
                print(k, "t", round(w.t, 2), flush=True)
    if w.state == "walk_away":
        print("gone to run; gas frames captured:", sorted(shots), flush=True)
        QTimer.singleShot(100, app.quit)


tm = QTimer(); tm.timeout.connect(tick); tm.start(16)
QTimer.singleShot(16000, app.quit)
app.exec_()
if os.path.exists(f):
    os.remove(f)
print("cleaned", flush=True)

import sys, os, time, ctypes
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer, QPointF, QRectF
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show()
w.pets = None
desk = os.path.join(os.path.expanduser("~"), "Desktop")
f = os.path.join(desk, "奶蛙拉测试.txt")
open(f, "w", encoding="utf-8").write("吃掉再拉出来\n")
w.target_path = f
w.eaten_backup = P.backup_file(f)
w.feet = QPointF(760, 980); w.sync_window()
w.icon_rect = QRectF(620, 900, 90, 80)
w.set_state("chew")

state = {"shot1": False, "shot2": False, "done": False}
t0 = time.time()


def tick():
    w.t += 0.016
    w.step(0.016)
    w.update()
    if w.state == "poop" and not state["shot1"] and w.t > 0.55:
        state["shot1"] = True
        app.processEvents()
        g = app.primaryScreen().grabWindow(0, int(w.x()) - 90, int(w.y()) - 20, w.width() + 180, w.height() + 60)
        g.save("build/poop_flow1.png")
        print("shot1 state", w.state, "t", round(w.t, 2), flush=True)
    if w.state == "poop" and not state["shot2"] and w.t > 1.15:
        state["shot2"] = True
        app.processEvents()
        print("shot2 t", round(w.t, 2), "file back:", os.path.exists(f), flush=True)
    if w.state == "walk_away" and not state["done"]:
        state["done"] = True
        print("done: file restored =", os.path.exists(f), "state", w.state, flush=True)
        QTimer.singleShot(200, app.quit)


tm = QTimer(); tm.timeout.connect(tick); tm.start(16)
QTimer.singleShot(15000, app.quit)
app.exec_()
if os.path.exists(f):
    os.remove(f)
print("cleaned", flush=True)

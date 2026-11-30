import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer, QPointF, QRectF
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show()
desk = os.path.join(os.path.expanduser("~"), "Desktop")
f = os.path.join(desk, "奶蛙耙耙测试.txt")
open(f, "w", encoding="utf-8").write("PPPP\n")
w.target_path = f
w.eaten_backup = P.backup_file(f)
w.feet = QPointF(760, 1000); w.sync_window()
w.icon_rect = QRectF(620, 900, 90, 80)
w.icon_rect = QRectF(620, 900, 90, 80)
w.set_state("chew")

shots = {"p1": False, "p2": False}


def tick():
    w.t += 0.016
    w.step(0.016)
    w.update()
    if w.state == "poop" and not shots["p1"] and w.t > 1.06:
        shots["p1"] = True
        app.processEvents()
        app.primaryScreen().grabWindow(0, int(w.x()) - 110, int(w.y()) - 20, w.width() + 220, w.height() + 60).save("build/pile1.png")
        print("pile shot t", round(w.t, 2), flush=True)
    if w.state == "poop" and not shots["p2"] and w.t > 1.8:
        shots["p2"] = True
        app.processEvents()
        app.primaryScreen().grabWindow(0, int(w.x()) - 110, int(w.y()) - 20, w.width() + 220, w.height() + 60).save("build/pile2.png")
    if w.state == "walk_away":
        print("run away; pile hidden? state", w.state, "file:", os.path.exists(f), flush=True)
        QTimer.singleShot(100, app.quit)


tm = QTimer(); tm.timeout.connect(tick); tm.start(16)
QTimer.singleShot(16000, app.quit)
app.exec_()
if os.path.exists(f):
    os.remove(f)
print("cleaned", flush=True)

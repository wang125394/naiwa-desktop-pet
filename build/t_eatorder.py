import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer, QPointF, QRectF
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show()
desk = os.path.join(os.path.expanduser("~"), "Desktop")
f = os.path.join(desk, "奶蛙时序测试.txt")
open(f, "w", encoding="utf-8").write("张嘴就进回收站，跑前拉出来\n")

w.target_path = f
w.feet = QPointF(700, 1000); w.sync_window()
w.eat_to = QPointF(720, 980)
w.icon_rect = QRectF(620, 900, 90, 80)
w.set_state("eat_dash")
seen = {}
t0 = time.time()


def tick():
    w.t += 0.016
    w.step(0.016)
    if "open" not in seen and w.state == "eat_open":
        seen["open"] = True
        print("mouth open at t=%.2f  file still there? %s" % (w.t, os.path.exists(f)), flush=True)
    if "chew" not in seen and w.state == "chew":
        seen["chew"] = True
    if "poop" not in seen and w.state == "poop":
        seen["poop"] = True
        print("poop start, file? ", os.path.exists(f), flush=True)
    if w.state == "walk_away":
        print("ready to run: file restored?", os.path.exists(f), "| backup used:", bool(w.poop_path), flush=True)
        QTimer.singleShot(100, app.quit)
        return
    if time.time() - t0 > 14:
        print("timeout, state", w.state, flush=True)
        app.quit()


tm = QTimer(); tm.timeout.connect(tick); tm.start(16)
app.exec_()
if os.path.exists(f):
    os.remove(f)
print("cleaned", flush=True)

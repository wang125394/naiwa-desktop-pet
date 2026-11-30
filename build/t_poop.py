import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF, QRectF
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show(); app.processEvents()

desk = os.path.join(os.path.expanduser("~"), "Desktop")
f = os.path.join(desk, "奶蛙测试文件.txt")
with open(f, "w", encoding="utf-8") as fh:
    fh.write("这是要被吃掉再拉出来的文件\n奶蛙测试\n")

w.target_path = f
w.feet = QPointF(700, 900); w.sync_window()
w.icon_rect = QRectF(560, 820, 90, 80)
w.set_state("chew")
shot = False
for i in range(1200):
    w.t += 0.016
    w.step(0.016)
    if w.state == "poop" and 0.5 < w.t < 0.7 and not shot:
        shot = True
        app.processEvents()
        app.primaryScreen().grabWindow(0, int(w.x()) - 80, int(w.y()) - 20, w.width() + 160, w.height() + 60).save("build/poop_pose.png")
        print("poop frame grabbed at t", round(w.t, 2))
    if w.state == "walk_away":
        print("recycled->pooped, file back:", os.path.exists(f), "state", w.state)
        break
app.processEvents()
print("exists", os.path.exists(f), "size", os.path.getsize(f) if os.path.exists(f) else 0)
print("content ok:", open(f, encoding="utf-8").read().strip().startswith("这是要被吃掉") if os.path.exists(f) else False)
os.remove(f)
print("cleaned")

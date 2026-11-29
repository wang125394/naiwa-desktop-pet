import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF
import pet as P

app = QApplication(sys.argv)
dpr = app.primaryScreen().devicePixelRatio() or 1.0
icons = P.read_desktop_icons()
it = [i for i in icons if "奶蛙" in i["name"]][0]
w = P.Pet(); w.show(); app.processEvents()
w.feet = QPointF(1100, 1350); w.sync_window(); app.processEvents()
w.approach_icon(it, dpr)
n = 0
for i in range(1500):
    w.t += 0.016; w.step(0.016); app.processEvents()
    if w.state == "walk_to_file" and i % 25 == 0 and n < 4:
        g = app.primaryScreen().grabWindow(0, w.x(), w.y(), w.Ww, w.Hh)
        g.save(f"build/wk_{n}.png")
        n += 1
    if w.state != "walk_to_file":
        break
print("walk shots", n, "win", w.Ww, w.Hh)

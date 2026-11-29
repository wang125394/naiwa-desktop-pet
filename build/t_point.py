import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPoint, QPointF
import pet as P
app = QApplication(sys.argv)
w = P.Pet()
w.show()
app.processEvents()
dpr = app.primaryScreen().devicePixelRatio() or 1.0
icons = P.read_desktop_icons()
it = [i for i in icons if i["name"] == "奶蛙桌宠.exe"][0]
w.approach_icon(it, dpr)
print("icon_rect", w.icon_rect, "mirror", w.mirror, "target", w.walk_target)
# 走
for _ in range(1200):
    w.t += 0.016; w.step(0.016)
    if w.state != "walk_to_file": break
print("state", w.state)
for _ in range(200):
    w.t += 0.016; w.step(0.016)
    if w.state != "laugh_at_file": break
print("state", w.state, "overlay", w.overlay is not None)
app.processEvents()
for _ in range(70):
    w.t += 0.016; w.step(0.016); app.processEvents()
print("state", w.state, "overlay visible", w.overlay.isVisible() if w.overlay else None, "hand", w.hand_global())
grab = app.primaryScreen().grabWindow(0, 0, 1050, 520, 500)
grab.save("build/point_shot.png")
print("saved")



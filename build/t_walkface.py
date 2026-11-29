import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF
import pet as P

app = QApplication(sys.argv)
dpr = app.primaryScreen().devicePixelRatio() or 1.0
icons = P.read_desktop_icons()
it = [i for i in icons if "奶蛙" in i["name"]][0]
print("icon", it)
shots = []
for tag, startx in (("from_right", 900), ("from_left", -60)):
    w = P.Pet()
    w.show()
    app.processEvents()
    w.feet = QPointF(startx, 1300)
    w.sync_window()
    w.approach_icon(it, dpr)
    walked = 0
    frames = []
    for i in range(1500):
        w.t += 0.016
        w.step(0.016)
        walked += 1
        if i % 40 == 0 and w.state == "walk_to_file":
            g = w.grab()
            frames.append((i, g))
        if w.state != "walk_to_file":
            break
    print(tag, "walk frames", walked * 0.016, "s -> state", w.state, "mirror", w.mirror,
          "feet", w.feet.x(), w.feet.y())
    for i, g in frames[:3]:
        g.save(f"build/walk_{tag}_{i}.png")
    # 走到指点阶段
    for i in range(600):
        w.t += 0.016; w.step(0.016)
        if w.state == "point_ask" and w.overlay and w.overlay.isVisible():
            break
    app.processEvents()
    for i in range(40):
        w.t += 0.016; w.step(0.016); app.processEvents()
    if w.overlay:
        print(tag, "hand", w.hand_global(), "icon", w.icon_rect)
    g = app.primaryScreen().grabWindow(0, 0, 1050, 700, 500)
    g.save(f"build/point_{tag}.png")
    w.close()
print("done")

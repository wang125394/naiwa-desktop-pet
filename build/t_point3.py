import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF, QRectF
import pet as P

app = QApplication(sys.argv)
P.resolve_path = lambda n: r"C:\Windows\System32\notepad.exe"
w = P.Pet(); w.show(); app.processEvents()

def case(name, icon, feet_x):
    it = {"name": "x.txt", "x": icon.x(), "y": icon.y(), "r": icon.x() + icon.width(), "b": icon.y() + icon.height()}
    w.feet = QPointF(feet_x, icon.y() + 200); w.sync_window(); app.processEvents()
    w.approach_icon(it, 1.0)
    for _ in range(400):
        w.t += 0.016; w.step(0.016)
        if w.state != "walk_to_file":
            break
    print(name, "state", w.state, "mirror", w.mirror, "target", (round(w.walk_target.x()), round(w.walk_target.y())))
    # 跳过笑，直接指
    w.t = 0; w.set_state("point_ask")
    for _ in range(6):
        w.t += 0.016; w.step(0.016); app.processEvents()
    tip, ic = w.hand_global(), w.icon_rect.center()
    print("   tip", round(tip.x()), round(tip.y()), "iconC", round(ic.x()), round(ic.y()),
          "d", round(tip.x() - ic.x()), round(tip.y() - ic.y()), "k", round(w.point_k, 3))
    app.processEvents(); app.processEvents()
    g = app.primaryScreen().grabWindow(0, int(w.x()) - 60, int(w.y()) - 20, w.width() + 200, w.height() + 40)
    g.save(f"build/point2_{name}.png")
    w.overlay.hide()

case("right", QRectF(600, 420, 100, 90), 1200)
case("left", QRectF(1500, 1000, 100, 90), 900)

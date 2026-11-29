import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show(); app.processEvents()
w.feet = QPointF(1200, 1500); w.sync_window(); app.processEvents()
w.mirror = True
w.away_run = False
w._sprint_beat = -1
w.set_state("walk_away")
shots = [0.10, 0.35, 0.60, 0.95, 1.30]
idx = 0
for i in range(200):
    w.t += 0.016; w.step(0.016); app.processEvents()
    if idx < len(shots) and w.t >= shots[idx]:
        g = app.primaryScreen().grabWindow(0, w.x(), w.y(), w.Ww, w.Hh)
        g.save(f"build/sp_{idx}.png")
        print(idx, "t", round(w.t, 2), "feet", round(w.feet.x()), "run", getattr(w, "away_run", None))
        idx += 1
    if w.state != "walk_away" or idx >= len(shots):
        break
print("end state", w.state)

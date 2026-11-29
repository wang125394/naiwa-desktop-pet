import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show(); app.processEvents()
w.feet = QPointF(1500, 1500); w.sync_window()
app.processEvents()
w.set_state("walk_away")
n = 0
for i in range(400):
    w.t += 0.016; w.step(0.016); app.processEvents()
    if w.away_air and i % 15 == 0 and n < 6:
        g = app.primaryScreen().grabWindow(0, w.x(), w.y(), w.Ww, w.Hh)
        g.save(f"build/air_{n}.png")
        print(n, "t", round(w.t, 2), "state", w.state)
        n += 1
    if w.t > 2.5:
        break

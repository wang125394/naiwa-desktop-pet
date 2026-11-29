import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
import pet as P
app = QApplication(sys.argv)
w = P.Pet(); w.show()
w.feet = P.QPointF(1600, 1500); w.sync_window()
w.set_state("walk_away")
print("H", w.H, "draw", w.draw_w, w.draw_h, "win", w.Ww, w.Hh, "feet", w.feet)
for i in range(200):
    w.t += 0.016; w.step(0.016); app.processEvents()
    if i in (20, 55, 90):
        print("t=%.2f state=%s feet=(%.0f,%.0f) spin=%.0f" % (w.t, w.state, w.feet.x(), w.feet.y(), w.away_spin))
        app.primaryScreen().grabWindow(0, max(0,int(w.feet.x()-300)), max(0,int(w.feet.y()-500)), 700, 600).save("build/away_%d.png" % i)
    if w.state == "walk_return":
        print("flew off at t=%.2f -> walk_return" % w.t); break
print("final state", w.state)

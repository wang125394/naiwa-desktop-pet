import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF, QPoint
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show(); app.processEvents()
w.feet = QPointF(2000, 1500); w.sync_window(); app.processEvents()
w.summon(QPoint(2450, 1450))
print("after summon state", w.state, "feet", w.feet.x(), w.feet.y(), "win", w.x(), w.y())
for i in range(260):
    w.t += 0.016; w.step(0.016)
print("later state", w.state)
g = P.QScreen.grabWindow if False else None
pm = app.primaryScreen().grabWindow(0, w.x(), w.y(), w.Ww, w.Hh)
pm.save("build/summon.png")
print("saved")


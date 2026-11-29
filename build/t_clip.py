import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show(); app.processEvents()
print("win", w.Ww, w.Hh, "anchor", w.anchor_x, w.anchor_y)


def measure(tag):
    g = w.grab().toImage().convertToFormat(4)
    ptr = g.bits(); ptr.setsize(g.byteCount())
    a = np.frombuffer(ptr, np.uint8).reshape(g.height(), g.bytesPerLine() // 4, 4)
    al = a[:, :g.width(), 3]
    ys, xs = np.nonzero(al > 8)
    print(tag, "size", g.width(), g.height(), "alpha bbox", (xs.min(), ys.min(), xs.max(), ys.max()),
          "top gap", ys.min(), "left gap", xs.min(), "right gap", g.width() - xs.max())


w.feet = QPointF(1500, 1500); w.sync_window()
w.set_state("walk_away")
for i in range(300):
    w.t += 0.016; w.step(0.016)
    if w.away_air and i % 12 == 0:
        app.processEvents()
        measure("air t=%.2f" % w.t)
    if w.t > 3.0:
        break

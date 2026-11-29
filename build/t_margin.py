import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF
import pet as P

app = QApplication(sys.argv)

def shot_bbox(w, tag):
    g = app.primaryScreen().grabWindow(0, w.x(), w.y(), w.Ww, w.Hh).toImage().convertToFormat(4)
    ptr = g.bits(); ptr.setsize(g.byteCount())
    a = np.frombuffer(ptr, np.uint8).reshape(g.height(), g.bytesPerLine() // 4, 4)[:, :g.width(), :3].astype(np.int16)
    r, gg, b = a[..., 0], a[..., 1], a[..., 2]
    yellow = (r > 130) & (gg > 100) & (b < 110) & (r - b > 60)
    ys, xs = np.nonzero(yellow)
    if len(xs) == 0:
        print(tag, "no body"); return
    print(tag, "margins L%d R%d T%d B%d" % (xs.min(), g.width() - 1 - xs.max(), ys.min(), g.height() - 1 - ys.max()))

w = P.Pet(); w.show(); app.processEvents()
w.feet = QPointF(1500, 1500); w.sync_window(); app.processEvents()
w.set_state("walk_away")
for i in range(220):
    w.t += 0.016; w.step(0.016); app.processEvents()
    if i % 20 == 0:
        shot_bbox(w, "away t=%.2f air=%s" % (w.t, getattr(w, "away_air", False)))
    if w.t > 2.4:
        break

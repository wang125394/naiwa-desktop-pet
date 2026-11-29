import sys, os, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF
import pet as P

app = QApplication(sys.argv)
dpr = app.primaryScreen().devicePixelRatio() or 1.0
icons = P.read_desktop_icons()
it = [i for i in icons if "奶蛙" in i["name"]][0]
w = P.Pet(); w.show(); app.processEvents()
w.feet = QPointF(900, 1300); w.sync_window()
w.approach_icon(it, dpr)
print("state", w.state, "target", w.walk_target, "feet", w.feet)
keys = []
for i in range(90):
    w.t += 0.02; w.step(0.02)
    k, sx, sy, rot, bob = w.pose()
    keys.append(k)
print("keys seq:", "".join("A" if k.endswith("1") else "B" if k.endswith("2") else "?" for k in keys[:80]))
g = w.grab()
print("first grab", g.size())
hashes = []
for i in range(8):
    w.t += 0.09; w.step(0.09)
    app.processEvents()
    g = w.grab()
    g.save(f"build/cyc_{i}.png")
    hashes.append(hashlib.md5(g.toImage().bits().asstring(g.width()*g.height()*4)).hexdigest()[:8])
print("hashes", hashes)
print("state now", w.state)

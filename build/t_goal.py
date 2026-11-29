import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
import pet as P
app = QApplication(sys.argv)
w = P.Pet()
w.show()
icons = P.read_desktop_icons()
dpr = app.primaryScreen().devicePixelRatio() or 1.0
print("screen", app.primaryScreen().geometry(), "dpr", dpr, "n", len(icons))
it = [i for i in icons if i["name"] == "奶蛙桌宠.exe"]
print("icon", it[:1])
w.approach_icon(it[0], dpr)
print("target", w.walk_target, "anchor", w.file_anchor, "start feet", w.feet)
t0 = time.time()
while w.state == "walk_to_file" and time.time() - t0 < 12:
    w.t += 0.016
    w.step(0.016)
print("walk %.2fs ->" % (time.time()-t0), w.state, "feet", w.feet)

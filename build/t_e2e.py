import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
import pet as P
app = QApplication(sys.argv)
test = r"C:\Users\86186\Desktop\桌宠测试.txt"
with open(test, "w", encoding="utf-8") as f:
    f.write("hello")
print("created", os.path.exists(test))
w = P.Pet()
import time
icons = []
for _ in range(30):
    icons = P.read_desktop_icons()
    if any(i["name"].startswith("桌宠测试") for i in icons): break
    time.sleep(0.5)
it = [i for i in icons if i["name"].startswith("桌宠测试")]
print("icon found", it[:1])
dpr = app.primaryScreen().devicePixelRatio() or 1.0
w.approach_icon(it[0], dpr)
for _ in range(600):
    w.step(0.016)
    if w.state != "walk_to_file":
        break
print("state after walk", w.state, "path", w.target_path)
w.open_dialog(); app.processEvents()
w.on_answer(True)
for _ in range(400):
    w.step(0.016)
    if w.state in ("full", "laugh2"):
        break
print("state", w.state, "exists after eat", os.path.exists(test))


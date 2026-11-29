import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF
import pet as P
app = QApplication(sys.argv)
w = P.Pet()
# 模拟：点了桌面上一个文件（用假图标）
w.icons = [{"name": "奶蛙桌宠.exe", "x": 100, "y": 1000, "r": 300, "b": 1200}]
w.approach_icon(w.icons[0], 1.0)
print("state", w.state, "target", w.walk_target, "anchor", w.file_anchor)
for i in range(400):
    w.step(0.016)
print("after walk", w.state, "feet", w.feet)
w.open_dialog(); app.processEvents()
print("dialog", w.dialog is not None)
w.on_answer(True)
print("after yes", w.state, "eat_to", w.eat_to)
for i in range(60):
    w.step(0.016)
print("dash done ->", w.state)
w.step(0.8); print("->", w.state)
print("OK")

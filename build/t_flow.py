import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
import pet as P

app = QApplication(sys.argv)
w = P.Pet()

# 1) 变色
for idx in (0, 3, 5):
    w.apply_color(idx)
    key, sx, sy, rot, bob = "laugh", 1, 1, 0, 0
    pm = w.current_pm("idle")
    print("tint", idx, pm.size(), pm.toImage().pixelColor(110, 150).getRgb())
w.grab().save(os.path.join(os.path.dirname(__file__), "grab_tint.png"))

# 2) 缩放
for h in (200, 520, 300):
    w.apply_height(h)
print("size", w.Ww, w.Hh, "mask", w.mask().boundingRect())

# 3) 回收站删除
tmp = os.path.join(os.path.dirname(__file__), "回收站测试.txt")
with open(tmp, "w", encoding="utf-8") as f:
    f.write("test")
print("exists before", os.path.exists(tmp))
print("recycle ->", P.recycle(tmp))
print("exists after", os.path.exists(tmp))

# 4) 状态机走查（不吃真文件）
w.target_path = None
w.set_state("eat_open"); w.t = 0.8; w.step(0)
print("after eat_open:", w.state)
w.t = 2.2; w.step(0); print("after chew:", w.state)
w.t = 1.7; w.step(0); print("after full:", w.state)
w.t = 2.1; w.step(0); print("after laugh2:", w.state)
print("walk target", w.walk_target)

# 5) 每个状态都能画出图
for st in ["idle", "walk_to_file", "laugh_at_file", "point_ask", "eat_open", "chew", "full", "laugh2", "walk_away"]:
    w.set_state(st); w.t = 0.3
    w.repaint()
    print("pose", st, w.pose())
print("ALL OK")

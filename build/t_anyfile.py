import sys, os, ctypes
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPoint
import pet as P
from PIL import Image

app = QApplication(sys.argv)
desk = os.path.join(os.path.expanduser("~"), "Desktop")
png = os.path.join(desk, "点击测试图片.png")
txt = os.path.join(desk, "点击测试文档.txt")
Image.new("RGB", (40, 40), (240, 200, 80)).save(png)
open(txt, "w", encoding="utf-8").write("hello\n")

w = P.Pet(); w.show(); app.processEvents()

# 刷新桌面（让新文件出现在图标列表里）
P.shell32.SHChangeNotify(2, 0x0005, ctypes.c_wchar_p(png), None)
P.shell32.SHChangeNotify(2, 0x0005, ctypes.c_wchar_p(txt), None)
import time; time.sleep(1.0)

icons = P.read_desktop_icons()
names = [i["name"] for i in icons]
print("icons:", names, flush=True)


def center(it):
    return QPoint(int((it["x"] + it["r"]) / 2), int((it["y"] + it["b"]) / 2))


for target in ("点击测试图片.png", "点击测试文档.txt"):
    it = next((i for i in icons if i["name"] == target), None)
    if not it:
        print(target, "NOT in icon list", flush=True)
        continue
    c = center(it)
    cls = P.window_class_at(c.x(), c.y())
    path = P.resolve_path(it["name"])
    print(target, "rect", (it["x"], it["y"], it["r"], it["b"]), "cls", cls, "path", path, flush=True)
    w.state = "idle"; w.set_state("idle")
    w.handle_desktop_click(QPoint(c.x(), c.y()))
    app.processEvents()
    print("  -> state", w.state, "target", w.walk_target, "path", w.target_path, flush=True)
    w.set_state("idle"); w.target_path = None

os.remove(png); os.remove(txt)
print("cleaned", flush=True)

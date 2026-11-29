import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
import pet as P
app = QApplication(sys.argv)
w = P.Pet()
m = w.build_menu()
print("menu actions:", [a.text() for a in m.actions()])
print("size sub:", [a.text() for a in m.actions()[0].menu().actions()])
print("color sub:", [a.text() for a in m.actions()[2].menu().actions()])
d = P.AskDialog("CO短视频脚本-最终修订版本-2026年11月29日版-真的非常长的文件名.docx", w)
d.show(); app.processEvents()
print("dialog size", d.size())
d.grab().save(os.path.join(os.path.dirname(__file__), "grab_dialog.png"))
print("class at desktop:", P.window_class_at(60, 60))
print("class at chrome:", P.window_class_at(1200, 300))
print("resolve 豆包文案.txt ->", P.resolve_path("豆包文案.txt"))
print("resolve 奶蛙桌宠 ->", P.resolve_path("奶蛙桌宠"))
print("icons:", len(P.read_desktop_icons()))


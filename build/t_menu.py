import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF, QPoint
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show(); app.processEvents()
print("summon_enabled default:", w.summon_enabled)
m = w.build_menu()
print("menu:", [a.text() for a in m.actions() if a.text()])
w.toggle_summon(False)
print("after toggle:", w.summon_enabled, "saved:", w.qsettings.value("summon_enabled", True, type=bool))
w.toggle_summon(True)
print("restored:", w.summon_enabled, w.qsettings.value("summon_enabled", True, type=bool))
w.feet = QPointF(2000, 1500); w.sync_window(); app.processEvents()
w.summon(QPoint(2400, 1400))
print("state", w.state, "feet", round(w.feet.x()), round(w.feet.y()))

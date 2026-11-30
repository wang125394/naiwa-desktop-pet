import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen
from PyQt5.QtCore import Qt, QPointF

app = QApplication(sys.argv)
w = pet.Pet()
w.after_eat_leave = False
w.mirror = False
w.show()

w.state = "eat_open"; w.t = 0.2; w.show_food = True
pm = QPixmap(w.size()); pm.fill(Qt.transparent); w.render(pm)
pm = pm.copy()
p = QPainter(pm)
p.setPen(QPen(QColor(255, 0, 0), 3))
# 画面坐标下的嘴点
mx = w.anchor_x + w.mouth_dx()
my = w.anchor_y - w.mouth_h()
p.drawLine(QPointF(mx - 14, my), QPointF(mx + 14, my))
p.drawLine(QPointF(mx, my - 14), QPointF(mx, my + 14))
p.end()
pm.save(r"build\eat_mark.png")
print("mouth point", mx, my, "anchor", w.anchor_x, w.anchor_y)

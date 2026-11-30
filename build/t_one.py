import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
app = QApplication(sys.argv)
w = pet.Pet()
w.after_eat_leave = False
w.state = "walk_away"
w.mirror = True
w.t = 0.63
pm = QPixmap(w.size()); pm.fill(Qt.transparent); w.render(pm)
pm.save(r"build\one_run3.png")
print("saved")

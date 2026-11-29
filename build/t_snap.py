import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer
import pet as P

app = QApplication(sys.argv)
w = P.Pet()
w.feet.setX(700)
w.feet.setY(900)
w.sync_window()
w.show()

def snap():
    print("state", w.state, "pos", w.pos(), "visible", w.isVisible(), "mask", w.mask().boundingRect())
    scr = app.primaryScreen()
    scr.grabWindow(0).save(os.path.join(os.path.dirname(__file__), "scr_grab.png"))
    print("screen size", scr.size(), "dpr", scr.devicePixelRatio(), "geom", scr.geometry())
    app.quit()

QTimer.singleShot(2500, snap)
app.exec_()

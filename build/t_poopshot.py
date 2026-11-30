import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer, QPointF
import pet as P

app = QApplication(sys.argv)
w = P.Pet(); w.show()
w.feet = QPointF(800, 1100); w.sync_window()


def do_shot(tval, name):
    w.state = "poop"; w.t = tval; w.update()


def cap(name):
    g = app.primaryScreen().grabWindow(0, int(w.x()) - 70, int(w.y()) - 20, w.width() + 140, w.height() + 60)
    g.save("build/" + name + ".png")
    print("saved", name, flush=True)


QTimer.singleShot(400, lambda: do_shot(0.4, "a"))
QTimer.singleShot(600, lambda: cap("poop_a"))
QTimer.singleShot(700, lambda: do_shot(1.0, "b"))
QTimer.singleShot(950, lambda: cap("poop_b"))
QTimer.singleShot(1100, app.quit)
app.exec_()
print("done", flush=True)

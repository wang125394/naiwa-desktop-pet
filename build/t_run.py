import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import QTimer

app = QApplication(sys.argv)
w = pet.Pet()
w.set_state("walk_away")
w.after_eat_leave = False
w.move(200, 300)
w.show()

shots = []
ts = [0.55 + i * 0.0806 for i in range(8)]  # 6.2Hz*2 -> 一步两拍
idx = {"i": 0}

def tick():
    i = idx["i"]
    if i >= len(ts):
        # 拼图
        cols = 4
        cw, ch = 260, 340
        out = QPixmap(cw * cols, ch * 2)
        out.fill(0)
        p = QPainter(out)
        for k, pm in enumerate(shots):
            r, c = divmod(k, cols)
            p.drawPixmap(c * cw, r * ch, pm.scaled(cw, ch, 1, 1))
        p.end()
        out.save(r"build\run_seq.png")
        print("keys", w.__dict__.get("_dbg_keys", None))
        app.quit()
        return
    w.t = ts[i]
    w.update()
    app.processEvents()
    shots.append(w.grab())
    idx["i"] += 1
    QTimer.singleShot(60, tick)

QTimer.singleShot(300, tick)
app.exec_()
print("saved build\\run_seq.png")

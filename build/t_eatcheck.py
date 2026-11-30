# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pet
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF, Qt
from PyQt5.QtGui import QPixmap, QPainter, QColor

app = QApplication(sys.argv)
w = pet.Pet()
print("draw_w %.1f draw_h %.1f mouth_h %.1f mouth_dx %.1f tip_dx %.1f" %
      (w.draw_w, w.draw_h, w.mouth_h(), w.mouth_dx(), w.tip_dx_stand()))
print("win %dx%d" % (w.Ww, w.Hh))

# 造一个屏幕上的假图标（桌面图标大约 76x76）
for (ix, iy, label) in [(200, 300, "left"), (1500, 900, "right"), (1200, 150, "topedge")]:
    w.feet = QPointF(0.0, 0.0)
    it = {"name": "C:/Windows/notepad.exe", "x": float(ix), "y": float(iy),
          "r": float(ix + 76), "b": float(iy + 76)}
    w.approach_icon(it, 1.0)
    w.set_state("eat_open")
    w.t = 0.30
    dx, dy, rot = w.lead_amount()
    mx = w.anchor_x + w.mouth_dx() + dx
    my = w.anchor_y - w.mouth_h() + dy
    ic = w.icon_center
    fx, fy = w.anchor_x + dx, w.anchor_y + dy
    print("%s side mirror=%s icon(%.0f,%.0f) anchor(%.0f,%.0f) mouth(%.0f,%.0f) rot %.1f  gap(%.0f,%.0f)  feet_on_icon=%s"
          % (label, w.mirror, ic.x(), ic.y(), fx, fy, mx, my, rot,
             mx - ic.x(), my - ic.y(),
             w.icon_rect.contains(QPointF(fx, fy))))

    # 出图核对：把图标画上去，抓一帧
    w.t = 0.30
    w.repaint()
pm = None
for i, (ix, iy) in enumerate([(200, 300)]):
    w.feet = QPointF(0.0, 0.0)
    it = {"name": "C:/Windows/notepad.exe"}
    w.approach_icon({"name": "C:/Windows/notepad.exe", "x": float(ix), "y": float(iy),
                     "r": float(ix + 76), "b": float(iy + 76)}, 1.0)
    w.set_state("eat_open")
    w.t = 0.30
    w.show_food = True
    shot = QPixmap(w.size()); shot.fill(Qt.transparent)
    w.render(shot)
    out = QPixmap(shot.width(), shot.height()); out.fill(Qt.white)
    p = QPainter(out)
    p.drawPixmap(0, 0, shot)
    ic = w.icon_center
    # 图标中心在窗口内坐标
    gp = w.mapFromGlobal(w.icon_center.toPoint())
    p.setPen(Qt.red); p.setBrush(Qt.NoBrush)
    p.drawRect(gp.x() - 3, gp.y() - 3, 6, 6)
    p.end()
    out.save(r"build\eat_check.png")
print("saved build\\eat_check.png")

import sys, ctypes
from PyQt5.QtWidgets import QApplication, QWidget, QLabel
from PyQt5.QtCore import Qt, QTimer

app = QApplication(sys.argv)

a = QWidget(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
a.setStyleSheet("background:#FF0000;")
a.setGeometry(300, 200, 200, 150)
a.setWindowTitle("REDTRANS")
a.show()

b = QWidget(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
b.setAttribute(Qt.WA_TranslucentBackground)
b.setStyleSheet("background: rgba(0, 0, 0, 0);")
lbl = QLabel("透明蓝", b)
lbl.setStyleSheet("background:#0000FF; color:white; font-size:20px;")
lbl.setGeometry(0, 0, 200, 150)
b.setGeometry(550, 200, 200, 150)
b.show()

print("shown", a.windowHandle(), b.windowHandle(), flush=True)
QTimer.singleShot(6000, app.quit)
app.exec_()

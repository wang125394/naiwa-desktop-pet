import sys
from PyQt5.QtWidgets import QApplication
app = QApplication(sys.argv)
s = app.primaryScreen()
s.grabWindow(0).scaled(1280, 800).save("build/full_scaled.png")
print("ok")

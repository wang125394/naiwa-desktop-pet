import sys
from PyQt5.QtWidgets import QApplication
app = QApplication(sys.argv)
s = app.primaryScreen()
g = s.grabWindow(0, 1900, 950, 660, 650)
g.save("build/br.png")
print(s.geometry(), s.size())

import ctypes, sys
u = ctypes.WinDLL("user32")
print("before QApplication: SM_CXSCREEN", u.GetSystemMetrics(0), u.GetSystemMetrics(1))
from PyQt5.QtWidgets import QApplication
app = QApplication(sys.argv)
print("after QApplication: SM_CXSCREEN", u.GetSystemMetrics(0), u.GetSystemMetrics(1))
s = app.primaryScreen()
print("qt", s.geometry(), s.size(), "dpr", s.devicePixelRatio())
import pet as P
print("icon", P.read_desktop_icons()[0])

# -*- coding: utf-8 -*-
"""
奶蛙桌宠 —— Windows 桌面宠物
功能：透明无边框置顶窗口 / 左键拖动 / 点击桌面文件走过去 / 确认后吃掉并删除到回收站
      点击大笑（狂笑音效）/ 拖拽文件删除 / 右键菜单（大小、置顶、变色、退出）/ 滚轮缩放
"""
import os
import sys
import math
import time
import random
import ctypes
import winsound
import threading
from ctypes import wintypes as w

import numpy as np
from PyQt5.QtCore import (Qt, QTimer, QPoint, QPointF, QRect, QRectF, pyqtSignal, QElapsedTimer,
                          QSettings)
from PyQt5.QtGui import (QPixmap, QPainter, QColor, QTransform, QImage, QIcon, QFont,
                         QRegion, QBitmap, QCursor, QPen, QBrush, QPainterPath,
                         QRadialGradient)
from PyQt5.QtWidgets import (QApplication, QWidget, QFrame, QLabel, QPushButton, QMenu,
                             QAction, QVBoxLayout, QHBoxLayout, QGraphicsDropShadowEffect)

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
shell32 = ctypes.WinDLL("shell32", use_last_error=True)

CANVAS_W, CANVAS_H = 1312, 1797
RATIO = CANVAS_W / CANVAS_H
FEET_FRAC = 0.0762          # 画布底部到脚底的空白比例

FRAME_FILES = {
    "idle": "0_original.png",
    "walk1": "walk1.png",
    "walk2": "walk2.png",
    # 走向文件的两相走姿（正面 3/4，真换腿）
    "walk3a": "walk3a.png",
    "walk3b": "walk3b.png",
    # 运球两相（右键"浪子篮球"）
    "walk5a": "walk5a.png",
    "walk5b": "walk5b.png",
    "walk4a": "walk4a.png",
    "walk4b": "walk4b.png",
    "ball1": "ball1.png",
    "ball2": "ball2.png",
    # 3/4 侧身朝左的走姿帧：走向文件时正对着文件方向走
    "walkL1": "walkL1.png",
    "walkL2": "walkL2.png",
    # 百米蹲式起跑预备姿势
    "start": "start.png",
    "laugh": "laugh.png",
    "point": "point.png",
    "mouth": "mouth.png",
    "chew": "chew.png",
    "full": "full.png",
    # 蹲着“拉”的憋劲姿势
    "poop": "poop.png",
    # 真人式奔跑两相：一帧抬膝前跨、一帧蹬地后伸，交替成跑步循环
    "run1": "run1.png",
    "run2": "run2.png",
    # 跑步的反相位（另一条腿抬起），和 run1 交替成真跑步
    "run3": "run3.png",
    # 走向文件用的真人式走路两相：手脚交叉摆动（前脚与对侧手臂同时向前）
    "walkW1": "walkX1.png",
    "walkW2": "walkX2.png",
    # 吃完舔嘴
    "lick": "lick.png",
}

# mouth.png 里嘴的位置（按 alpha/粉色像素测出的归一化坐标）
MOUTH_FX, MOUTH_FY = 0.501, 0.315


def rpath(*parts):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


# ---------------------------------------------------------------- 音效（专用线程，保证一定出声）
_snd_thread = None
_snd_lock = threading.Lock()
_snd_cv = threading.Condition()
_snd_req = {"name": None, "seq": 0}


def _snd_worker():
    done = 0
    while True:
        with _snd_cv:
            while _snd_req["seq"] == done:
                _snd_cv.wait()
            name = _snd_req["name"]
            done = _snd_req["seq"]
        try:
            # 所有播放都在这个线程里做：先停掉上一段，再用异步方式播新的，
            # 这样 UI 线程永远不会被音频阻塞（PlaySound 是“按线程”记账的）
            winsound.PlaySound(None, 0)
            winsound.PlaySound(rpath("assets", name),
                               winsound.SND_FILENAME | winsound.SND_ASYNC
                               | winsound.SND_NODEFAULT)
        except Exception:
            pass


def play_sound(name):
    """请求播放一段音效；新的请求会打断上一段（真正做到“一次动作一声”）"""
    global _snd_thread
    try:
        if _snd_thread is None:
            with _snd_lock:
                if _snd_thread is None:
                    _snd_thread = threading.Thread(target=_snd_worker, daemon=True)
                    _snd_thread.start()
        with _snd_cv:
            _snd_req["name"] = name
            _snd_req["seq"] += 1
            _snd_cv.notify_all()
    except Exception:
        pass


# ---------------------------------------------------------------- 回收站删除
class SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [("hwnd", w.HWND),
                ("wFunc", ctypes.c_uint),
                ("pFrom", ctypes.c_wchar_p),
                ("pTo", ctypes.c_wchar_p),
                ("fFlags", ctypes.c_ushort),
                ("fAnyOperationsAborted", w.BOOL),
                ("hNameMappings", ctypes.c_void_p),
                ("lpszProgressTitle", ctypes.c_wchar_p)]


FO_DELETE = 3
FOF_ALLOWUNDO = 0x40
FOF_NOCONFIRMATION = 0x10
FOF_SILENT = 0x04
FOF_NOERRORUI = 0x0400


def recycle(path):
    """删除到回收站"""
    if not path or not os.path.exists(path):
        return False
    try:
        buf = ctypes.create_unicode_buffer(ctypes.sizeof(ctypes.c_wchar) * (len(path) + 2))
        for i, ch in enumerate(path):
            buf[i] = ch
        op = SHFILEOPSTRUCTW()
        op.hwnd = None
        op.wFunc = FO_DELETE
        op.pFrom = ctypes.cast(buf, ctypes.c_wchar_p)
        op.pTo = None
        op.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI
        rc = shell32.SHFileOperationW(ctypes.byref(op))
        return rc == 0
    except Exception:
        return False


def backup_file(path, limit=80 * 1024 * 1024):
    """吃掉之前先把内容存一份，等会儿“拉”出来时原样吐回桌面"""
    try:
        if not path or not os.path.isfile(path):
            return None
        if os.path.getsize(path) > limit:
            return None
        with open(path, "rb") as f:
            data = f.read()
        return {"path": path, "data": data}
    except Exception:
        return None


def notify_shell_create(path):
    """让桌面立刻刷新出新文件（不然要等资源管理器自己发现）"""
    try:
        shell32.SHChangeNotify(2, 0x0005, ctypes.c_wchar_p(path), None)   # SHCNE_CREATE, SHCNF_PATHW
    except Exception:
        pass


def restore_file(bk):
    """把吃下去的东西“拉”回原处：写回原路径；同名已存在就加 (1)(2)"""
    if not bk:
        return None
    path, data = bk["path"], bk["data"]
    try:
        root, ext = os.path.splitext(path)
        target, n = path, 1
        while os.path.exists(target) and n < 40:
            target = "%s (%d)%s" % (root, n, ext)
            n += 1
        with open(target, "wb") as f:
            f.write(data)
        notify_shell_create(target)
        return target
    except Exception:
        return None


# ---------------------------------------------------------------- 桌面图标
LVM_FIRST = 0x1000
LVM_GETITEMCOUNT = LVM_FIRST + 4
LVM_GETITEMRECT = LVM_FIRST + 14
LVM_GETITEMTEXTW = LVM_FIRST + 115

PROCESS_VM_OPERATION = 0x0008
PROCESS_VM_READ = 0x0010
PROCESS_VM_WRITE = 0x0020
MEM_COMMIT = 0x1000
MEM_RESERVE = 0x2000
PAGE_READWRITE = 0x04


class LVITEMW(ctypes.Structure):
    _fields_ = [("mask", ctypes.c_uint), ("iItem", ctypes.c_int), ("iSubItem", ctypes.c_int),
                ("state", ctypes.c_uint), ("stateMask", ctypes.c_uint),
                ("pszText", ctypes.c_void_p), ("cchTextMax", ctypes.c_int),
                ("iImage", ctypes.c_int), ("lParam", ctypes.c_void_p),
                ("iIndent", ctypes.c_int), ("iGroupId", ctypes.c_int),
                ("cColumns", ctypes.c_uint), ("puColumns", ctypes.c_void_p)]


def _find_desktop_listview():
    progman = user32.FindWindowW("Progman", None)
    defview = user32.FindWindowExW(progman, 0, "SHELLDLL_DefView", None)
    if defview:
        lv = user32.FindWindowExW(defview, 0, "SysListView32", None)
        if lv:
            return lv
    found = []

    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def cb(hwnd, lp):
        d = user32.FindWindowExW(hwnd, 0, "SHELLDLL_DefView", None)
        if d:
            lv = user32.FindWindowExW(d, 0, "SysListView32", None)
            if lv:
                found.append(lv)
        return True

    user32.EnumWindows(cb, 0)
    return found[0] if found else None


def read_desktop_icons():
    """返回 [{'name','x','y','r','b'}]，坐标为物理像素"""
    hwnd = _find_desktop_listview()
    if not hwnd:
        return []
    pid = w.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    hproc = kernel32.OpenProcess(PROCESS_VM_OPERATION | PROCESS_VM_READ | PROCESS_VM_WRITE,
                                 False, pid)
    if not hproc:
        return []
    addr = kernel32.VirtualAllocEx(hproc, None, 4096, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE)
    if not addr:
        kernel32.CloseHandle(hproc)
        return []
    items = []
    try:
        count = user32.SendMessageW(hwnd, LVM_GETITEMCOUNT, 0, 0)
        origin = w.POINT(0, 0)
        user32.ClientToScreen(hwnd, ctypes.byref(origin))
        zero = (ctypes.c_char * 16)()
        for i in range(count):
            kernel32.WriteProcessMemory(hproc, addr, zero, 16, None)
            if not user32.SendMessageW(hwnd, LVM_GETITEMRECT, i, addr):
                continue
            rect = w.RECT(0, 0, 0, 0)
            kernel32.ReadProcessMemory(hproc, addr, ctypes.byref(rect), 16, None)
            text_addr, item_addr = addr + 0x100, addr + 0x200
            lvi = LVITEMW()
            lvi.mask = 1
            lvi.iItem = i
            lvi.iSubItem = 0
            lvi.pszText = ctypes.c_void_p(text_addr)
            lvi.cchTextMax = 260
            kernel32.WriteProcessMemory(hproc, item_addr, ctypes.byref(lvi),
                                        ctypes.sizeof(lvi), None)
            user32.SendMessageW(hwnd, LVM_GETITEMTEXTW, i, item_addr)
            buf = ctypes.create_unicode_buffer(300)
            kernel32.ReadProcessMemory(hproc, text_addr, buf, 520, None)
            items.append({"name": buf.value,
                          "x": origin.x + rect.left, "y": origin.y + rect.top,
                          "r": origin.x + rect.right, "b": origin.y + rect.bottom})
    finally:
        kernel32.VirtualFreeEx(hproc, addr, 0, 0x8000)
        kernel32.CloseHandle(hproc)
    return items


DESKTOP_CLASSES = {"SysListView32", "SHELLDLL_DefView", "Progman", "WorkerW",
                   "SysHeader32", "DirectUIHWND", "CtrlNotifySink"}


# ------------------------------------------------------------ 鼠标钩子（防漏点）
_click_lock = threading.Lock()
_click_events = []            # [(x, y)] 物理像素坐标
_hook_active = False


def start_mouse_hook():
    """装一个低级鼠标钩子：闪一下就松开的极短点击也不会被轮询漏掉"""
    global _hook_active
    try:
        u32 = ctypes.windll.user32
        k32 = ctypes.windll.kernel32
        WH_MOUSE_LL = 14
        WM_LBUTTONDOWN, WM_LBUTTONUP = 0x0201, 0x0202

        class MSLLHOOKSTRUCT(ctypes.Structure):
            _fields_ = [("pt", w.POINT), ("mouseData", w.DWORD),
                        ("flags", w.DWORD), ("time", w.DWORD),
                        ("dwExtraInfo", ctypes.c_void_p)]

        HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_int,
                                      ctypes.c_void_p, ctypes.c_void_p)
        pressed = {}

        # 声明参数类型，避免大整数（lParam 指针）转换溢出把整条钩子链弄断
        u32.SetWindowsHookExW.restype = ctypes.c_void_p
        u32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int,
                                       ctypes.c_void_p, ctypes.c_void_p]
        u32.CallNextHookEx.restype = ctypes.c_int

        def proc(nCode, wParam, lParam):
            try:
                if nCode >= 0:
                    info = ctypes.cast(lParam, ctypes.POINTER(MSLLHOOKSTRUCT)).contents
                    x, y = int(info.pt.x), int(info.pt.y)
                    if wParam == WM_LBUTTONDOWN:
                        pressed["p"] = (x, y, time.time())
                    elif wParam == WM_LBUTTONUP and "p" in pressed:
                        px, py, t0 = pressed.pop("p")
                        if time.time() - t0 < 0.8 and abs(x - px) + abs(y - py) < 14:
                            with _click_lock:
                                _click_events.append((x, y))
            except Exception:
                pass
            try:
                return u32.CallNextHookEx(None, nCode, wParam, lParam)
            except Exception:
                return 0

        cb = HOOKPROC(proc)

        def run():
            global _hook_active
            try:
                h = u32.SetWindowsHookExW(WH_MOUSE_LL, cb, None, 0)
                if not h:
                    return
                _hook_active = True
                msg = w.MSG()
                while u32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                    u32.TranslateMessage(ctypes.byref(msg))
                    u32.DispatchMessageW(ctypes.byref(msg))
            except Exception:
                pass

        threading.Thread(target=run, daemon=True).start()
        return cb
    except Exception:
        return None


def pop_clicks():
    with _click_lock:
        out = list(_click_events)
        _click_events.clear()
    return out


_hook_ref = None      # 保住回调引用，别被 GC



def window_class_at(x, y):
    """点 (物理像素) 处的窗口类名链，用来确认点在桌面上而不是别的窗口"""
    pt = w.POINT(int(x), int(y))
    hwnd = user32.WindowFromPoint(pt)
    names = []
    for _ in range(6):
        if not hwnd:
            break
        buf = ctypes.create_unicode_buffer(128)
        user32.GetClassNameW(hwnd, buf, 128)
        names.append(buf.value)
        hwnd = user32.GetParent(hwnd)
    return names


def desktop_dirs():
    res = []
    buf = ctypes.create_unicode_buffer(300)
    for csidl in (0x0010, 0x0019):        # 用户桌面 / 公共桌面
        if shell32.SHGetFolderPathW(None, csidl, None, 0, buf) == 0:
            p = buf.value
            if p and os.path.isdir(p):
                res.append(p)
    return res


def resolve_path(name):
    """把桌面图标显示名映射成真实文件路径"""
    if not name:
        return None
    cands = [name]
    for suffix in (" - 快捷方式", " - Shortcut"):
        if name.endswith(suffix):
            cands.append(name[:-len(suffix)])
    for d in desktop_dirs():
        for c in cands:
            p = os.path.join(d, c)
            if os.path.exists(p):
                return p
            for ext in (".lnk", ".url", ".exe", ".txt", ".docx", ".doc", ".pdf", ".jpg", ".png", ".mp4", ".zip"):
                if os.path.exists(p + ext):
                    return p + ext
        try:
            stem = os.path.splitext(name)[0].casefold()
            for e in os.listdir(d):
                full = os.path.join(d, e)
                if not os.path.isfile(full):
                    continue
                if os.path.splitext(e)[0].casefold() == stem:
                    return full
                if e.casefold() == name.casefold():
                    return full
                # 名字里带点（比如 11月29日 (1).mp3）也能对上
                if e.rsplit(".", 1)[0].casefold() == stem:
                    return full
        except Exception:
            pass
    return None


# ---------------------------------------------------------------- 询问小窗
class AskDialog(QWidget):
    answered = pyqtSignal(bool)

    def __init__(self, filename, parent_pet):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setWindowTitle("是它吗")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(14, 14, 14, 14)
        card = QFrame(self)
        card.setObjectName("card")
        card.setStyleSheet("""
            QFrame#card { background:#FFFFFF; border:2px solid #F2C34B; border-radius:16px; }
            QLabel#q { color:#2b2b2b; font-size:15px; font-weight:700; }
            QLabel#f { color:#6d6d6d; font-size:13px; }
            QPushButton { font-size:13px; padding:7px 14px; border-radius:12px; }
            QPushButton#yes { background:#FFD84D; border:none; color:#3a2c00; font-weight:700; }
            QPushButton#yes:hover { background:#FFC82E; }
            QPushButton#no { background:#F2F2F2; border:none; color:#555; }
            QPushButton#no:hover { background:#E7E7E7; }
        """)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(26)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 110))
        card.setGraphicsEffect(shadow)

        lay = QVBoxLayout(card)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(8)
        q = QLabel("是它吗？")
        q.setObjectName("q")
        f = QLabel(filename if len(filename) <= 26 else filename[:24] + "…")
        f.setObjectName("f")
        f.setWordWrap(True)
        lay.addWidget(q)
        lay.addWidget(f)
        row = QHBoxLayout()
        row.setSpacing(10)
        self.btn_yes = QPushButton("是的就是它")
        self.btn_yes.setObjectName("yes")
        self.btn_yes.setCursor(Qt.PointingHandCursor)
        self.btn_no = QPushButton("不对搞错了")
        self.btn_no.setObjectName("no")
        self.btn_no.setCursor(Qt.PointingHandCursor)
        row.addWidget(self.btn_yes)
        row.addWidget(self.btn_no)
        lay.addLayout(row)
        outer.addWidget(card)

        self.btn_yes.clicked.connect(lambda: self._answer(True))
        self.btn_no.clicked.connect(lambda: self._answer(False))
        self.adjustSize()

    def _answer(self, ok):
        self.hide()
        self.answered.emit(ok)
        self.deleteLater()


# ---------------------------------------------------------------- 指文件用的箭头层
class PointerOverlay(QWidget):
    """从奶蛙手指出发、指向文件图标的弧线箭头 + 图标高亮框；完全点击穿透"""
    def __init__(self, pet):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                         | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.pet = pet
        self.t = 0.0
        self.hand = QPointF()
        self.icon = QRectF()

    def place(self, hand, icon):
        self.hand = QPointF(hand)
        self.icon = QRectF(icon)
        m = 76
        x0 = int(min(hand.x(), icon.left()) - m)
        y0 = int(min(hand.y(), icon.top()) - m)
        x1 = int(max(hand.x(), icon.right()) + m)
        y1 = int(max(hand.y(), icon.bottom()) + m)
        self.setGeometry(x0, y0, x1 - x0, y1 - y0)
        self.hl = QPointF(hand.x() - x0, hand.y() - y0)
        self.il = QRectF(icon.left() - x0, icon.top() - y0, icon.width(), icon.height())
        self.update()

    def tick(self, dt):
        self.t += dt
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing, True)
        if self.il.isNull() or self.il.isEmpty():
            return
        # 用户要求不要箭头：只留一个呼吸高亮框，指着文件的是奶蛙自己的手指
        ph = 0.5 + 0.5 * math.sin(self.t * 5.0)
        a = int(90 + 110 * ph)
        p.setPen(QPen(QColor(255, 226, 92, a), 3))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(self.il.adjusted(-5, -5, 5, 5), 8, 8)
        p.end()


# ---------------------------------------------------------------- 桌宠主体
class Pet(QWidget):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setAcceptDrops(True)
        self.setWindowTitle("奶蛙桌宠")

        self.H = 360
        self.color_idx = 0
        self.topmost = True
        self.busy = False

        self.state = "idle"
        self.t = 0.0
        self.dialog = None
        self.icons = []
        self.icons_ts = 0.0
        self.target_path = None
        self.menu_open = False

        self.frames = {}
        for key, fn in FRAME_FILES.items():
            pm = QPixmap(rpath("assets", fn))
            self.frames[key] = pm
        self.scaled = {}
        self.walk_lean = 0.0
        self.action_name = None
        self.action_t = 0.0
        self.tinted = {}
        self.tint_cache = {}

        self.pos_ = None
        self.drag = None
        self.prev_down = False
        self.prev_rdown = False
        self.press_pt = QPoint()
        self.press_t = 0.0
        self.drag_files = None
        # 右键召唤开关：默认开启，可随时关（设置会记住）
        self.qsettings = QSettings("NaiwaPet", "NaiwaPet")
        self.summon_enabled = self.qsettings.value("summon_enabled", True, type=bool)
        # 吃掉的文件内容备份（“拉”出来时用）
        self.eaten_backup = None
        self._pooped = False
        self.poop_path = None

        self.walk_target = None
        self.eat_to = None
        self.file_anchor = None
        self.icon_center = None
        self.walk_speed = 190.0
        self.after_eat_leave = True
        self.mirror = False
        self.icon_rect = None
        self.overlay = None
        self.point_k = 1.0
        self.point_lean = 0.0
        self.away_spin = 0.0
        self.away_air = False
        self.away_vx = 0.0
        self.away_vy = 0.0
        # 拉出来的那一坨（透明 PNG）
        self.pile_pm = QPixmap(rpath("assets", "poop_pile.png"))

        self.resize_self(self.H)
        scr = QApplication.primaryScreen().availableGeometry()
        self.feet = QPointF(scr.right() - self.Ww * 0.7, scr.bottom() - 24)
        self.sync_window()

        self.rebuild_scaled()
        self.rebuild_mask()

        self.clock = QElapsedTimer()
        self.clock.start()
        self.last_ms = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.on_tick)
        self.timer.start(16)

        self.poll = QTimer(self)
        self.poll.timeout.connect(self.on_poll)
        self.poll.start(35)

        self.keep = QTimer(self)
        self.keep.timeout.connect(self.keep_top)
        self.keep.start(2500)

    def keep_top(self):
        """有些程序（含动态壁纸）会抢最前，定时用 Win32 把桌宠重新抬到最上层"""
        if not self.topmost or self.menu_open:
            return
        try:
            self.raise_()
        except Exception:
            pass
        try:
            hwnd = int(self.winId())
            user32.SetWindowPos(ctypes.c_void_p(hwnd), ctypes.c_void_p(-1), 0, 0, 0, 0,
                                0x0001 | 0x0002 | 0x0010)   # NOSIZE|NOMOVE|NOACTIVATE
        except Exception:
            pass
        try:
            if self.overlay is not None and self.overlay.isVisible():
                self.overlay.raise_()
                user32.SetWindowPos(ctypes.c_void_p(int(self.overlay.winId())),
                                    ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
        except Exception:
            pass

    # ---------------- 尺寸 / 帧 ----------------
    def resize_self(self, H):
        self.H = max(110, min(900, int(H)))
        self.draw_h = self.H
        self.draw_w = int(self.H * RATIO)
        self.pad_bottom = max(10, int(self.H * 0.10))
        self.ground_off = int(self.draw_h * FEET_FRAC)
        # 留白要够，跑步时头往上顶/被风拉长/歪着飞都不能被窗口边裁掉
        self.Ww = int(self.draw_w * 1.44)
        self.Hh = int(self.draw_h * 1.26) + self.pad_bottom
        self.anchor_x = self.Ww // 2
        self.anchor_y = self.Hh - self.pad_bottom - self.ground_off
        self.resize(self.Ww, self.Hh)

    def rebuild_scaled(self):
        self.scaled = {}
        for k, pm in self.frames.items():
            self.scaled[k] = pm.scaled(max(1, self.draw_w), max(1, self.draw_h),
                                       Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.tinted = {}
        self.shadows = {}
        for k, pm in self.scaled.items():
            try:
                self.shadows[k] = make_shadow_pm(pm, blur=4, strength=0.62)
            except Exception:
                pass

    def shadow_pm(self, key):
        return self.shadows.get(key) or self.shadows.get("idle")

    def current_pm(self, key):
        if self.color_idx == 0:
            return self.scaled.get(key, self.scaled["idle"])
        ck = (self.color_idx, key)
        if ck in self.tinted:
            return self.tinted[ck]
        pm = tint_pixmap(self.scaled.get(key, self.scaled["idle"]),
                         COLOR_SHIFTS[self.color_idx][1])
        self.tinted[ck] = pm
        return pm

    def rebuild_mask(self):
        """用所有姿态的并集做遮罩，保证手臂张开时不被裁掉"""
        if os.environ.get("NAIWA_NOMASK"):
            self.clearMask()
            return
        try:
            acc = np.zeros((self.Hh, self.Ww), dtype=np.uint8)
            ox = int(round(self.anchor_x - self.draw_w / 2.0))
            oy = int(round(self.anchor_y - self.draw_h + self.ground_off))
            for pm in self.scaled.values():
                img = pm.toImage().convertToFormat(QImage.Format_RGBA8888)
                ptr = img.bits()
                ptr.setsize(img.byteCount())
                arr = np.frombuffer(ptr, np.uint8).reshape(img.height(), img.bytesPerLine() // 4, 4)[:, :, 3]
                m = np.zeros((self.Hh, self.Ww), dtype=np.uint8)
                src = arr[:max(0, min(arr.shape[0], self.Hh - oy)),
                           :max(0, min(arr.shape[1], self.Ww - ox))]
                if src.size:
                    m[oy:oy + src.shape[0], ox:ox + src.shape[1]] = src
                acc = np.maximum(acc, m)
            acc = np.where(acc > 96, 255, 0).astype(np.uint8)
            # 姿态会歪、会往上顶：把整块遮罩按“动作幅度包络”扩一圈，
            # 否则头/手臂摆到边界外就被窗口裁掉（用户看到的“有的地方看不到”）
            dx = int(self.draw_h * 0.16)
            dy = int(self.draw_h * 0.08)

            def shift(a, sx_, sy_):
                out = np.zeros_like(a)
                h, w = a.shape
                ys0, ys1 = max(0, -sy_), min(h, h - sy_)
                yd0 = max(0, sy_)
                xs0, xs1 = max(0, -sx_), min(w, w - sx_)
                xd0 = max(0, sx_)
                out[yd0:yd0 + (ys1 - ys0), xd0:xd0 + (xs1 - xs0)] = a[ys0:ys1, xs0:xs1]
                return out

            for sx_ in (0, -dx, dx):
                for sy_ in (0, -dy, -2 * dy):
                    acc = np.maximum(acc, shift(acc, sx_, sy_))
            # 脚底接触阴影也要在遮罩内，否则会被窗口裁掉
            try:
                yy, xx = np.ogrid[0:self.Hh, 0:self.Ww]
                rx = self.draw_w * 0.34
                ry = self.draw_h * 0.045
                ell = (((xx - self.anchor_x) / rx) ** 2
                       + ((yy - self.anchor_y) / max(1.0, ry)) ** 2) <= 1.0
                acc[ell] = 255
            except Exception:
                pass
            # 外扩几像素，避免张开手臂/旋转时被裁掉
            for _ in range(12):
                acc = np.maximum.reduce([acc, np.roll(acc, 1, 0), np.roll(acc, -1, 0),
                                         np.roll(acc, 1, 1), np.roll(acc, -1, 1)])
            buf = np.zeros((self.Hh, self.Ww, 4), dtype=np.uint8)
            buf[..., 3] = acc
            qimg = QImage(buf.tobytes(), self.Ww, self.Hh, self.Ww * 4,
                          QImage.Format_RGBA8888).copy()
            bm = QPixmap.fromImage(qimg).mask()
            region = QRegion(bm)
            if not region.isEmpty():
                self.setMask(region)
        except Exception:
            pass

    # ---------------- 坐标 ----------------
    def sync_window(self):
        self.move(int(self.feet.x() - self.anchor_x), int(self.feet.y() - self.anchor_y))

    # 歪头指文件姿势里“指尖”的画布坐标（归一化，从 point.png 的 alpha 实测得到）
    HAND_FX, HAND_FY = 0.090, 0.343

    def tip_h_stand(self):
        """站直时指尖离地面的高度（像素）"""
        return self.draw_h - self.ground_off - self.HAND_FY * self.draw_h

    def tip_dx_stand(self):
        """站直时指尖相对脚底中心的水平偏移（向左为正，单位像素）"""
        return (0.5 - self.HAND_FX) * self.draw_w

    def mouth_h(self):
        """张着嘴那一帧里嘴心离脚底（地线）的高度（像素）"""
        return self.draw_h - self.ground_off - MOUTH_FY * self.draw_h

    def mouth_dx(self):
        """嘴心相对脚底中心的水平偏移（镜像后自动反向，单位像素）"""
        dx = -(0.5 - MOUTH_FX) * self.draw_w
        return -dx if self.mirror else dx

    def lead_amount(self):
        """吃的时候整个人向前探：脚不动，身体压过去让嘴够到文件（不是整个人站上去）"""
        if self.state != "eat_open" or getattr(self, "icon_center", None) is None:
            return 0.0, 0.0, 0.0
        prog = min(1.0, self.t / 0.26)
        prog = prog * prog * (3 - 2 * prog)          # 缓入
        # 用脚底（真实屏幕坐标）算，不能用窗口内的 anchor（anchor 是常量）
        mx = self.feet.x() + self.mouth_dx()
        my = self.feet.y() - self.mouth_h()
        dx = self.icon_center.x() - mx
        dy = self.icon_center.y() - my
        rot = 0.0
        if abs(dx) > 2:
            # 嘴离地约 mouth_h 高，绕脚底转一点就能把嘴送到文件那边
            deg = math.degrees(math.asin(max(-0.8, min(0.8, dx / max(1.0, self.mouth_h())))))
            rot = max(-24.0, min(24.0, deg))
            if self.mirror:
                rot = -rot          # 先旋转后镜像，镜像时要反一下才往文件那边倒
        dx = max(-self.draw_w * 0.36, min(self.draw_w * 0.36, dx))
        dy = max(-self.draw_h * 0.30, min(self.draw_h * 0.16, dy))
        # 注意：translate 在 scale(-1,1) 之前做，镜像不会翻转平移量，所以 dx 直接用
        return dx * prog, dy * prog, rot * prog

    def hand_global(self):
        """指着文件的那只手的屏幕坐标（随缩放/镜像/下蹲换算）"""
        k = max(0.72, min(1.0, getattr(self, "point_k", 1.0)))
        fx = (1.0 - self.HAND_FX) if self.mirror else self.HAND_FX
        dx0 = -self.draw_w / 2.0 + fx * self.draw_w
        dy0 = -self.draw_h + self.ground_off + self.HAND_FY * self.draw_h
        sxk = 1.0 + (1.0 - k) * 0.30
        return QPointF(self.feet.x() + dx0 * sxk, self.feet.y() + dy0 * k)

    def show_pointer(self):
        try:
            if self.overlay is None:
                self.overlay = PointerOverlay(self)
            icon = QRectF(self.icon_rect) if self.icon_rect is not None else QRectF(self.feet.x() - 20,
                                                                                    self.feet.y() - 40, 40, 40)
            # 站着指：指尖要落在文件“中间高度”上。人物偏高就往下站一点，绝不蹲成一团
            tip_h = self.tip_h_stand()
            want = self.feet.y() - icon.center().y()          # 站立时指尖超出文件中心多少
            if want > 0:
                k = max(0.86, min(1.0, want / max(1.0, tip_h)))
            else:
                k = 1.0
            self.point_k = k
            if k > 0.97:
                # 还是偏高就整只往下挪一点（幅度很小，看起来像在“走近一步”）
                dy = (icon.center().y() + tip_h) - self.feet.y()
                scr = self.screen_geo()
                ny = min(self.feet.y() + dy, scr.bottom() - 30)
                if abs(dy) > 1 and ny > self.feet.y():
                    self.feet = QPointF(self.feet.x(), ny)
                    self.sync_window()
            # 歪头已经画在图里了，这里只做很轻的侧倾，避免整体歪成“摔倒”
            self.point_lean = 3.0 if self.mirror else -3.0
            self.overlay.place(self.hand_global(), icon)
            self.overlay.show()
        except Exception:
            self.overlay = None

    def hide_pointer(self):
        try:
            if self.overlay is not None:
                self.overlay.hide()
        except Exception:
            pass

    def feet_from_pos(self):
        return QPointF(self.x() + self.anchor_x, self.y() + self.anchor_y)

    def set_state(self, st, keep_t=False):
        if st != "point_ask":
            self.hide_pointer()
        self.state = st
        if not keep_t:
            self.t = 0.0

    def play_action(self, name):
        """右键菜单里的表演动作：闪电步 / 浪子篮球 / 深蹲"""
        if self.busy_states():
            return
        self.action_name = name
        self.action_t = 0.0
        self._act_beat = -1
        self.set_state("action")

    def busy_states(self):
        return self.state in ("eat_dash", "eat_open", "chew", "lick", "full", "laugh2", "poop",
                              "walk_away", "walk_return")

    # ---------------- 主循环 ----------------
    def on_tick(self):
        ms = self.clock.elapsed()
        dt = min(0.05, max(0.001, (ms - self.last_ms) / 1000.0))
        self.last_ms = ms
        self.t += dt
        self.step(dt)
        if self.overlay is not None and self.overlay.isVisible():
            self.overlay.tick(dt)
        self.update()

    def step(self, dt):
        st, t = self.state, self.t
        if st == "walk_away":
            # 吃饱了：先摆出百米蹲式起跑预备，枪响一样弹射起跑，一路冲出屏幕
            scr = self.screen_geo()
            if t < 0.5:
                # 蓄力阶段原地不动，只有身体在微微抖
                self.away_run = False
            else:
                if not getattr(self, "away_run", False):
                    self.away_run = True
                    play_sound("whoosh.wav")
                spd = 520.0 + min(560.0, (t - 0.5) * 900.0)
                if int(t / 0.42) != getattr(self, "_sprint_beat", -1):
                    self._sprint_beat = int(t / 0.42)
                    play_sound("step.wav")
                # 跑起来左右腿交替：两帧不同相位的奔跑帧来回换（视频里就是一脚高一脚低）
                self.feet = QPointF(self.feet.x() + spd * dt, self.feet.y())
            self.sync_window()
            if self.feet.x() > scr.right() + self.Ww * 0.45 or t > 3.2:
                self.away_run = False
                self.feet = QPointF(scr.left() - self.Ww * 0.5, scr.bottom() - 60)
                self.walk_target = QPointF(scr.left() + scr.width() * random.uniform(0.2, 0.7),
                                           scr.bottom() - 8)
                self.set_state("walk_return")
            return
        if st in ("walk_to_file", "walk_return"):
            spd = self.walk_speed
            if st == "walk_to_file":
                # 慢慢走，且全程正对文件：朝文件方向走，身体朝那边倾
                vx = self.walk_target.x() - self.feet.x()
                if abs(vx) > 6:
                    self.face_dir = 1.0 if vx > 0 else -1.0
                    # 朝右走就镜像（侧视图镜像后仍是侧视，腿的前后关系不变），朝左走用原图
                    self.mirror = vx > 0
                # 两帧本身就是左右脚交替，不再逐拍镜像（镜像会让画面左右翻面）
                dist = math.hypot(self.walk_target.x() - self.feet.x(),
                                  self.walk_target.y() - self.feet.y())
                spd = max(90.0, min(150.0, dist / 9.0))
                gait_ph = (t * 4.0) % 1.0
            elif st == "walk_return":
                spd = 150
            if int(t / 0.62) != getattr(self, "_step_beat", -1):
                self._step_beat = int(t / 0.62)
                play_sound("step.wav")
            arrived = self.move_feet(self.walk_target, spd * dt)
            if arrived:
                if st == "walk_to_file":
                    # 到了立刻转身正对文件（镜像是“面向左”），再指
                    if self.icon_rect is not None:
                        self.mirror = self.icon_rect.center().x() > self.feet.x()
                    self.face_dir = 0.0
                    self.set_state("laugh_at_file")
                    play_sound("laugh.wav")
                elif st == "walk_return":
                    self.set_state("idle")
        elif st == "laugh_at_file":
            # 笑够了再抬手侧身指文件，指的同时放用户给的提示音
            if t > 3.0:
                self.set_state("point_ask")
                play_sound("point.wav")
        elif st == "point_ask":
            if self.overlay is None or not self.overlay.isVisible():
                self.show_pointer()
            if not self.dialog and t > 0.6:
                self.open_dialog()
        elif st == "eat_dash":
            if self.move_feet(self.eat_to, 320 * dt):
                # 张大嘴的那一刻文件就进回收站，之后不再吐回来
                if self.target_path:
                    recycle(self.target_path)
                    self.target_path = None
                self.eaten_backup = None
                self.show_food = True
                self.set_state("eat_open")
        elif st == "eat_open":
            if t > 0.7:
                self.show_food = False
                self.set_state("chew")
                play_sound("chomp.wav")
        elif st == "chew":
            if t > 2.1:
                self.set_state("lick")
        elif st == "lick":
            # 吃完舔一下嘴：舌头在嘴边抹一圈
            if t > 0.95:
                self.set_state("full")
                play_sound("burp.wav")
        elif st == "full":
            if t > 1.6:
                self.set_state("laugh2")
                play_sound("laugh.wav")
        elif st == "laugh2":
            if t > 3.2:
                if self.after_eat_leave:
                    # 笑完蹲下来放个屁，然后起跑跑出屏幕
                    self._pooped = False
                    self.set_state("poop")
                else:
                    self.set_state("idle")
        elif st == "action":
            self.action_t += dt
            an = self.action_name or "light"
            if an == "light":
                beat, gap, dur = 0.14, "step.wav", 2.8
            elif an == "ball":
                beat, gap, dur = 0.32, "whoosh.wav", 3.2
            else:
                beat, gap, dur = 0.62, "burp.wav", 2.6
            if int(self.action_t / beat) != getattr(self, "_act_beat", -1):
                self._act_beat = int(self.action_t / beat)
                play_sound(gap)
            if self.action_t > dur:
                self.action_name = None
                self.set_state("idle")
        elif st == "poop":
            if not self._pooped and t > 0.95:
                self._pooped = True
                play_sound("toot.wav")
            if t > 2.0:
                scr = self.screen_geo()
                self.walk_target = QPointF(scr.right() + self.Ww * 0.6, self.feet.y() - 20)
                # 起跑帧原图朝左，往右冲就镜像过去
                self.mirror = True
                self.away_run = False
                self._sprint_beat = -1
                self.set_state("walk_away")

    def move_feet(self, target, step_len):
        cur = self.feet
        dx, dy = target.x() - cur.x(), target.y() - cur.y()
        dist = math.hypot(dx, dy)
        if dist <= step_len or dist < 2:
            self.feet = QPointF(target)
            self.sync_window()
            return True
        self.feet = QPointF(cur.x() + dx / dist * step_len, cur.y() + dy / dist * step_len)
        self.sync_window()
        return False

    def screen_geo(self):
        scr = QApplication.screenAt(self.feet.toPoint()) or QApplication.primaryScreen()
        return scr.availableGeometry()

    # ---------------- 绘制 ----------------
    def pose(self):
        st, t = self.state, self.t
        key, sx, sy, rot, bob = "idle", 1.0, 1.0, 0.0, 0.0
        if st == "idle":
            ph = t % 2.8
            bob = math.sin(ph / 2.8 * 2 * math.pi) * self.H * 0.006
            sy = 1 + math.sin(ph / 2.8 * 2 * math.pi) * 0.006
            sx = 2 - sy
        elif st == "action":
            # 右键点出来的小表演（切菜单里的"表演动作"）
            at = self.action_t
            an = self.action_name or "light"
            if an == "light":
                # 闪电步：原地高频换腿踩点，噼里啪啦一顿快步
                key = "walk3a" if int(at * 7.0) % 2 == 0 else "walk3b"
                bob = -abs(math.sin(at * 7.0 * math.pi)) * self.H * 0.018
                rot = math.sin(at * 13.0) * 1.2
            elif an == "ball":
                # 浪子篮球：两相运球，球从上打到地面
                key = "ball1" if int(at * 3.2) % 2 == 0 else "ball2"
                bob = -abs(math.sin(at * 3.2 * math.pi)) * self.H * 0.014
                rot = 0.0
            elif an == "squat":
                # 深蹲：蹲下去再站起来，一上一下
                ph = (at * 1.5) % 1.0
                key = "poop" if ph < 0.5 else "walk3a"
                bob = 0.0
                rot = 0.0
        elif st == "walk_away":
            dn = -1.0 if self.mirror else 1.0
            if t < 0.5:
                # 百米蹲式起跑：压低身子蓄力，只有细微的前后抖
                key = "start"
                ph = (t / 0.5) % 1.0
                rot = dn * (-4.0) + math.sin(t * 26.0) * 1.2
                sy = 0.985 + math.sin(t * 13.0) * 0.008
                sx = 1.0 + math.sin(t * 13.0) * 0.010
                bob = math.sin(t * 20.0) * self.H * 0.006
            else:
                # 冲刺跑：视频里那种一脚高抬、一脚蹬地的跑，两帧逐拍交替换腿
                ph = (t * 12.4) % 1.0
                key = "run1" if int(t * 12.4) % 2 == 0 else "run3"
                stride = abs(math.sin(ph * math.pi))
                rot = math.sin(ph * 2 * math.pi) * 2.0
                sy = 1.0 + stride * 0.030
                sx = 1.0 - stride * 0.020
                bob = -stride * self.H * 0.028
        elif st in ("walk_to_file", "walk_return"):
            if st == "walk_to_file":
                # 走向文件：侧身朝左的三视图走姿，两帧真换腿（左脚一步、右脚一步）；
                # 文件在右边就整张镜像过去（侧视图镜像后还是侧视，脚的前后关系不变）
                hz = 3.1
                key = "walk5a" if int(t * hz) % 2 == 0 else "walk5b"
            else:
                hz = 8.0
                key = "walk1" if int(t * hz) % 2 == 0 else "walk2"
            ph = (t * hz) % 1.0
            if st == "walk_to_file":
                # 小步走：只有极轻微的落地贴合，身体朝目标方向微微前倾（不再靠镜像翻面）
                bob = -abs(math.sin(ph * math.pi)) * self.H * 0.004
                rot = 0.0
                sy = 1.0
                sx = 1.0
            else:
                bob = -abs(math.sin(ph * math.pi)) * self.H * 0.035
            # 朝文件走过去时身体前倾、正对着文件方向（镜像时旋转要反向抵消）
            if st != "walk_to_file":
                rot = math.sin(ph * 2 * math.pi) * 6.5
                sy = 1 + abs(math.sin(ph * math.pi)) * 0.02
                sx = 2 - sy
        elif st in ("laugh_at_file", "laugh2"):
            key = "laugh"
            rot = math.sin(t * 9.0) * 5.0
            sy = 1 + math.sin(t * 11.0) * 0.030
            sx = 1 - math.sin(t * 11.0) * 0.022
            bob = -abs(math.sin(t * 9.0)) * self.H * 0.012
        elif st == "point_ask":
            key = "point"
            k = max(0.72, min(1.0, getattr(self, "point_k", 1.0)))
            sy = k
            sx = 1.0 + (1.0 - k) * 0.30
            lean = getattr(self, "point_lean", 0.0)
            rot = lean + math.sin(t * 5.0) * 1.2
            bob = math.sin(t * 3.0) * self.H * 0.005
        elif st == "eat_dash":
            key = "mouth"
            sy = 0.92 + math.sin(t * 22.0) * 0.02
            sx = (2 - sy) * 1.03
            rot = math.sin(t * 20.0) * 2.2
            bob = -abs(math.sin(t * 14.0)) * self.H * 0.022
        elif st == "eat_open":
            key = "mouth"
            sy = 0.88 + math.sin(t * 16.0) * 0.020
            sx = (2 - sy) * 1.02
            rot = math.sin(t * 18.0) * 1.6
        elif st == "chew":
            ph = (t % 0.42) / 0.42
            key = "chew" if ph < 0.6 else "mouth"
            sy = 0.945
            sx = 1.0 + math.sin(t * 2 * math.pi / 0.42) * 0.035
            rot = math.sin(t * 2 * math.pi / 0.42) * 0.8
        elif st == "lick":
            # 舔嘴：舌头左右抹，头跟着小幅度点一点
            key = "lick"
            wob = math.sin(t * 2 * math.pi / 0.95 * 2.0)
            sy = 1.0 + wob * 0.010
            sx = 1.0 - wob * 0.008
            rot = 1.6 * math.sin(t * 5.4)
            bob = -abs(math.sin(t * 5.4)) * self.H * 0.006
        elif st == "full":
            key = "full"
            sy = 1.0 + math.sin(t * 2 * math.pi / 1.1) * 0.018
            sx = 1.0 + math.sin(t * 2 * math.pi / 1.1) * 0.010
            rot = math.sin(t * 3.0) * 2.0
        elif st == "poop":
            # 蹲到底憋着使劲：身子小幅抖、憋气时整个人往上顶一下再压下去
            key = "poop"
            strain = math.sin(t * 17.0)
            rot = strain * 1.6
            sy = 1.0 + strain * 0.012
            sx = 2 - sy
            if 0.45 < t <= 0.95:
                bob = -self.H * 0.012 * abs(math.sin(t * 12.0))
            elif 0.95 < t <= 1.25:
                bob = -self.H * 0.020 * (1.0 - (t - 0.95) / 0.30)
            else:
                bob = math.sin(t * 4.0) * self.H * 0.003
        return key, sx, sy, rot, bob

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform, True)
        p.save()
        key, sx, sy, rot, bob = self.pose()
        pm = self.current_pm(key)
        # 起跑帧的身体在画布里位置偏上，往下补一段让它真的蹲在地上
        low_fix = 0.0
        if key == "start":
            low_fix = self.draw_h * 0.127
        elif key == "poop":
            low_fix = self.draw_h * 0.079
        elif key == "run1":
            # 跑步帧脚底在画布里比走姿高，按 alpha bbox 往下补，两帧补到同一条地线不跳
            low_fix = self.draw_h * 0.0495
        elif key == "run2":
            low_fix = self.draw_h * 0.0245
        elif key == "run3":
            low_fix = self.draw_h * 0.0473
        elif key == "walk4a":
            low_fix = self.draw_h * (-0.0228)
        elif key == "walk4b":
            low_fix = self.draw_h * (-0.0184)
        elif key == "walk5a":
            low_fix = self.draw_h * (-0.0200)
        elif key == "walk5b":
            low_fix = self.draw_h * (-0.0173)
        elif key == "ball1":
            low_fix = self.draw_h * 0.0612
        elif key == "ball2":
            low_fix = self.draw_h * 0.0412
        # 3D 立体感：脚底接触阴影 + 身体投影
        grounded = True
        if grounded:
            p.setPen(Qt.NoPen)
            # 外圈：一层很淡的环境投影，范围收紧，别在浅色桌面上糊成一片灰
            sw2 = self.draw_w * 0.70
            g2 = QRadialGradient(QPointF(self.anchor_x, self.anchor_y + 3), sw2 * 0.50)
            g2.setColorAt(0.0, QColor(28, 20, 10, 60))
            g2.setColorAt(0.50, QColor(28, 20, 10, 22))
            g2.setColorAt(1.0, QColor(28, 20, 10, 0))
            p.setBrush(QBrush(g2))
            p.drawEllipse(QPointF(self.anchor_x, self.anchor_y + 3), sw2 * 0.50, self.draw_h * 0.048)
            # 内圈：脚底接触阴影，浓一点、窄一点，接地更实
            sw = self.draw_w * 0.60
            g = QRadialGradient(QPointF(self.anchor_x, self.anchor_y + 1), sw * 0.46)
            g.setColorAt(0.0, QColor(16, 10, 4, 165))
            g.setColorAt(0.50, QColor(16, 10, 4, 70))
            g.setColorAt(1.0, QColor(16, 10, 4, 0))
            p.setBrush(QBrush(g))
            p.drawEllipse(QPointF(self.anchor_x, self.anchor_y + 1), sw * 0.46, self.draw_h * 0.030)
        lead_dx, lead_dy, lead_rot = self.lead_amount()
        p.translate(self.anchor_x + lead_dx, self.anchor_y + bob + low_fix + lead_dy)
        p.rotate(rot + lead_rot)
        if self.mirror:
            p.scale(-1.0, 1.0)
        p.scale(sx, sy)
        shp = self.shadow_pm(key)
        if grounded and shp is not None and key not in ("run1", "run2", "run3", "walk3a", "walk3b", "walk4a", "walk4b", "walk5a", "walk5b", "poop"):
            p.setOpacity(0.36)
            p.drawPixmap(QRectF(-self.draw_w / 2.0 + self.draw_w * 0.030,
                                -self.draw_h + self.ground_off + self.draw_h * 0.042,
                                self.draw_w, self.draw_h),
                         shp, QRectF(0, 0, shp.width(), shp.height()))
            p.setOpacity(1.0)
        p.drawPixmap(QRectF(-self.draw_w / 2.0, -self.draw_h + self.ground_off,
                            self.draw_w, self.draw_h),
                     pm, QRectF(0, 0, pm.width(), pm.height()))

        # 吃东西时嘴边的小文件：正好卡在嘴里，一口缩进去
        if self.state == "eat_open" and getattr(self, "show_food", False):
            prog = min(1.0, self.t / 0.7)
            fs = self.H * 0.115 * (1 - 0.92 * prog)
            cx = (MOUTH_FX - 0.5) * self.draw_w
            cy = -self.draw_h + self.ground_off + MOUTH_FY * self.draw_h
            p.setOpacity(1 - prog * 0.4)
            p.setPen(QPen(QColor(210, 210, 210), 1))
            p.setBrush(QBrush(QColor(255, 255, 255)))
            p.drawRoundedRect(QRectF(cx - fs / 2, cy - fs / 2, fs, fs * 1.05), 3, 3)
            p.setPen(QPen(QColor(120, 120, 120), 1))
            for i in range(3):
                y = cy - fs / 2 + fs * 0.30 + i * fs * 0.22
                p.drawLine(QPointF(cx - fs * 0.34, y), QPointF(cx + fs * 0.34, y))
            p.setOpacity(1.0)
        p.restore()

        # 只有“噗”出来的气体，不画屎（用户要求）

        # “噗”的一下放出来的那股气：黄绿色小云团边飘边散，散完就没了
        if self.state == "poop" and 0.95 <= self.t <= 1.72:
            age = self.t - 0.95
            prog = min(1.0, age / 0.76)
            side = -1.0 if self.mirror else 1.0
            bx = self.anchor_x + side * self.draw_w * 0.16
            by = self.anchor_y - self.draw_h * 0.085
            p.setPen(Qt.NoPen)
            for i in range(7):
                ph = prog - i * 0.045
                if ph <= 0:
                    continue
                r = self.draw_w * (0.085 + 0.16 * min(1.0, ph * 1.6 + i * 0.09))
                dx = side * self.draw_w * (0.06 + 0.36 * ph) * (1 + i * 0.18)
                dy = -self.draw_h * (0.02 + 0.20 * ph) * (1 + (i % 2) * 0.38)
                # 别飘出窗口（不然会被窗口边裁出一条硬边）
                lim = max(0.0, (self.Ww - 8) - bx - r)
                dx = min(dx, lim) if side > 0 else max(dx, -lim)
                alpha = int(235 * (1.0 - min(1.0, ph)) ** 1.7)
                if alpha <= 0:
                    continue
                col = QColor(232, 240, 186, alpha)
                g2 = QRadialGradient(QPointF(bx + dx, by + dy), r)
                g2.setColorAt(0.0, col)
                g2.setColorAt(0.55, QColor(236, 244, 198, int(alpha * 0.66)))
                g2.setColorAt(1.0, QColor(232, 240, 186, 0))
                p.setBrush(QBrush(g2))
                p.drawEllipse(QPointF(bx + dx, by + dy), r, r * 0.82)
            p.setBrush(Qt.NoBrush)
        p.end()

    # ---------------- 鼠标 ----------------
    def mousePressEvent(self, ev):
        if ev.button() == Qt.LeftButton:
            self.drag = ev.globalPos() - self.frameGeometry().topLeft()
            self.press_global = ev.globalPos()
            ev.accept()

    def mouseMoveEvent(self, ev):
        if self.drag is not None and ev.buttons() & Qt.LeftButton:
            self.move(ev.globalPos() - self.drag)
            self.feet = self.feet_from_pos()
            ev.accept()

    def mouseReleaseEvent(self, ev):
        if ev.button() == Qt.LeftButton:
            moved = False
            if self.drag is not None and getattr(self, "press_global", None) is not None:
                moved = (ev.globalPos() - self.press_global).manhattanLength() > 6
            self.drag = None
            if not moved:
                self.on_pet_click()
            ev.accept()

    def on_pet_click(self):
        if self.busy_states() or self.state == "point_ask":
            return
        self.set_state("laugh2")
        self.after_eat_leave = False
        play_sound("laugh.wav")

    def wheelEvent(self, ev):
        d = ev.angleDelta().y()
        if d == 0:
            return
        self.set_height(self.H + (26 if d > 0 else -26))

    def set_height(self, H):
        feet = self.feet_from_pos()
        self.resize_self(H)
        self.rebuild_scaled()
        self.rebuild_mask()
        self.feet = feet
        self.sync_window()

    def contextMenuEvent(self, ev):
        self.menu_open = True
        m = self.build_menu()
        m.exec_(ev.globalPos())
        self.menu_open = False

    def build_menu(self):
        m = QMenu(self)
        m.setStyleSheet("""
            QMenu { background:#FFFFFF; border:1px solid #E6E6E6; border-radius:10px; padding:6px; font-size:13px; }
            QMenu::item { padding:6px 22px 6px 14px; border-radius:6px; }
            QMenu::item:selected { background:#FFF3C4; }
            QMenu::separator { height:1px; background:#EEE; margin:4px 6px; }
        """)
        size_menu = m.addMenu("调整大小")
        for label, h in (("小", 200), ("标准", 300), ("大", 400), ("特大", 520)):
            act = size_menu.addAction(label)
            act.triggered.connect(lambda _, hh=h: self.apply_height(hh))
        top = m.addAction("置顶开关")
        top.setCheckable(True)
        top.setChecked(self.topmost)
        top.triggered.connect(self.toggle_top)
        color_menu = m.addMenu("变换颜色")
        for i, (label, _) in enumerate(COLOR_SHIFTS):
            act = color_menu.addAction(label)
            act.triggered.connect(lambda _, ii=i: self.apply_color(ii))
        act_menu = m.addMenu("表演动作")
        for label, code in (("闪电步", "light"), ("浪子篮球", "ball"), ("深蹲", "squat")):
            act = act_menu.addAction(label)
            act.triggered.connect(lambda _, cc=code: self.play_action(cc))
        m.addSeparator()
        act_sum = m.addAction("召唤到鼠标这里")
        act_sum.triggered.connect(lambda: self.summon(QCursor.pos()))
        ac = m.addAction("右键召唤开关")
        ac.setCheckable(True)
        ac.setChecked(self.summon_enabled)
        ac.triggered.connect(self.toggle_summon)
        m.addSeparator()
        act_quit = m.addAction("退出程序")
        act_quit.triggered.connect(self.close_pet)
        return m

    def apply_height(self, H):
        self.set_height(H)

    def toggle_summon(self, on):
        self.summon_enabled = bool(on)
        try:
            self.qsettings.setValue("summon_enabled", self.summon_enabled)
            self.qsettings.sync()
        except Exception:
            pass

    def apply_color(self, idx):
        self.color_idx = idx
        self.update()

    def toggle_top(self, checked):
        self.topmost = bool(checked)
        self.setWindowFlag(Qt.WindowStaysOnTopHint, self.topmost)
        self.show()

    def close_pet(self):
        try:
            winsound.PlaySound(None, winsound.SND_PURGE)
        except Exception:
            pass
        QApplication.quit()

    # ---------------- 拖拽文件进来 ----------------
    def dragEnterEvent(self, ev):
        if ev.mimeData().hasUrls() and self.state in ("idle", "laugh2", "point_ask"):
            ev.acceptProposedAction()
        else:
            ev.ignore()

    def dragMoveEvent(self, ev):
        ev.acceptProposedAction()

    def dropEvent(self, ev):
        urls = [u.toLocalFile() for u in ev.mimeData().urls() if u.isLocalFile()]
        paths = [p for p in urls if os.path.isfile(p)]
        if not paths:
            ev.ignore()
            return
        ev.acceptProposedAction()
        if self.dialog:
            return
        self.target_path = paths[0]
        self.file_anchor = None
        self.icon_rect = None
        self.mirror = False
        self.after_eat_leave = False
        self.set_state("eat_open")
        play_sound("laugh.wav")

    # ---------------- 桌面点击检测 ----------------
    def on_poll(self):
        p = QCursor.pos()
        # 钩子抓到的点击优先（极短点击也不漏）
        for (cx, cy) in pop_clicks():
            dpr = QApplication.primaryScreen().devicePixelRatio() or 1.0
            self.handle_desktop_click(QPoint(int(cx / dpr), int(cy / dpr)))
        down = bool(user32.GetAsyncKeyState(0x01) & 0x8000)
        if not _hook_active:
            if down and not self.prev_down:
                self.press_pt = p
                self.press_t = time.time()
            elif not down and self.prev_down:
                dur = time.time() - self.press_t
                if dur < 0.75 and (p - self.press_pt).manhattanLength() < 14:
                    self.handle_desktop_click(p)
            self.prev_down = down
        # 右键召唤：在桌面空白处点右键，奶蛙就"啪"地出现在鼠标旁边
        rdown = bool(user32.GetAsyncKeyState(0x02) & 0x8000)
        if rdown and not getattr(self, "prev_rdown", False):
            self.rpress_pt = p
            self.rpress_t = time.time()
        elif not rdown and getattr(self, "prev_rdown", False):
            if self.summon_enabled and (time.time() - self.rpress_t) < 0.6 and \
                    (p - self.rpress_pt).manhattanLength() < 14:
                self.summon(p)
        self.prev_rdown = rdown

    def summon(self, pt):
        """右键召唤：把奶蛙移到鼠标旁边并大笑打招呼"""
        try:
            if self.dialog or (self.busy_states() and self.state != "idle"):
                return
            scr = self.screen_geo()
            if self.geometry().contains(pt):
                return   # 点在奶蛙自身上就交给它的右键菜单
            fx = pt.x() + self.draw_w * 0.30
            fy = pt.y() + self.H * 0.30
            fx = max(scr.left() + self.Ww * 0.55, min(fx, scr.right() - self.Ww * 0.55))
            fy = max(scr.top() + self.Hh * 0.60, min(fy, scr.bottom() - 54))
            self.feet = QPointF(float(fx), float(fy))
            self.mirror = False
            self.away_run = False
            self._sprint_beat = -1
            self.sync_window()
            self.set_state("laugh2")
            self.after_eat_leave = False
            play_sound("ding.wav")
        except Exception:
            pass

    def handle_desktop_click(self, pt):
        if self.busy_states() or self.state == "point_ask" or self.menu_open or self.dialog:
            return
        if self.geometry().contains(pt):
            return
        if self.drag is not None:
            return
        now = time.time()
        # 新建的桌面文件要能立刻响应：点的时候强制重读一次桌面图标
        self.icons = read_desktop_icons()
        self.icons_ts = now
        if not self.icons:
            return
        dpr = QApplication.primaryScreen().devicePixelRatio() or 1.0
        ppx = QPoint(int(pt.x() * dpr), int(pt.y() * dpr))
        cls = window_class_at(ppx.x(), ppx.y())
        on_desktop = any(c in DESKTOP_CLASSES for c in cls)
        # 类名偶尔读不到（桌面窗口刚重建/坐标换算抖动）：只要点到图标本身，照样响应
        if not on_desktop and cls:
            return
        hit = None
        for it in self.icons:
            if it["x"] <= ppx.x() <= it["r"] and it["y"] <= ppx.y() <= it["b"]:
                hit = it
                break
        if hit is None and on_desktop:
            # 点偏了一点也算：取 40 像素内最近的图标
            best, bd = None, 1e9
            for it in self.icons:
                dx = max(it["x"] - ppx.x(), 0, ppx.x() - it["r"])
                dy = max(it["y"] - ppx.y(), 0, ppx.y() - it["b"])
                d = (dx * dx + dy * dy) ** 0.5
                if d < bd:
                    best, bd = it, d
            if best is not None and bd <= 40 * dpr:
                hit = best
        if hit is not None:
            self.approach_icon(hit, dpr)

    def approach_icon(self, it, dpr):
        path = resolve_path(it["name"])
        # 文件、图片、文档、快捷方式、文件夹都算：文件夹也能整个丢进回收站
        if not path or not os.path.exists(path):
            return
        self.target_path = path
        self.pending_name = it["name"]
        cx = (it["x"] + it["r"]) / 2.0 / dpr
        icon_left = it["x"] / dpr
        icon_top = it["y"] / dpr
        icon_w = (it["r"] - it["x"]) / dpr
        icon_h = (it["b"] - it["y"]) / dpr
        self.icon_rect = QRectF(icon_left, icon_top, icon_w, icon_h)
        scr = self.screen_geo()
        # 从哪边过来就停在哪边，正对着文件走过去；那边没地方站就换另一边
        from_right = self.feet.x() >= cx
        gap = icon_w * 0.55 + self.draw_w * 0.20
        mar = self.draw_w * 0.26
        ok_right = (cx + gap) <= scr.right() - mar
        ok_left = (cx - gap) >= scr.left() + mar
        if from_right and ok_right:
            side = 1
        elif (not from_right) and ok_left:
            side = -1
        elif ok_right:
            side = 1
        elif ok_left:
            side = -1
        else:
            side = 1 if from_right else -1
        self.face_dir = -1.0 if side == 1 else 1.0
        # 原图侧身朝左、食指指左前方：文件在右边才镜像，指手才对着文件
        self.mirror = side == -1
        # 站位：让站直时的指尖正好压到文件中间（横向压图标中部，纵向对准图标中心高度）
        tip_tx = cx + side * icon_w * 0.28
        tip_h = self.tip_h_stand()
        stop_x = tip_tx + side * self.tip_dx_stand()
        stop_y = (it["b"] + it["y"]) / 2.0 / dpr + tip_h
        stop_x = max(scr.left() + mar, min(stop_x, scr.right() - mar))
        stop_y = min(max(stop_y, scr.top() + self.Hh * 0.4), scr.bottom() - 30)
        self.walk_target = QPointF(stop_x, stop_y)
        # 确认后"探头去吃"：朝文件方向挪一小步（side 是站位那侧，所以要取反），
        # 剩下的距离靠吃饭时整个人往前探（见 lead_amount），脚不会踩到图标上
        eat_x = stop_x - side * (icon_w * 0.45)
        eat_y = stop_y
        self.icon_center = QPointF(cx, (it["b"] + it["y"]) / 2.0 / dpr)
        self.file_anchor = QPointF(eat_x, eat_y)
        self.set_state("walk_to_file")

    def open_dialog(self):
        name = getattr(self, "pending_name", "") or os.path.basename(self.target_path or "")
        if not name and self.target_path:
            name = os.path.basename(self.target_path)
        # 文件夹吃下去是整包进回收站，弹窗里标一下，别误删
        if self.target_path and os.path.isdir(self.target_path) and name:
            name = name + "（整个文件夹）"
        self.dialog = AskDialog(name, self)
        self.dialog.answered.connect(self.on_answer)
        geo = self.geometry()
        scr = self.screen_geo()
        self.dialog.adjustSize()
        dw, dh = self.dialog.width(), self.dialog.height()
        x = geo.right() + 10
        if x + dw > scr.right():
            x = geo.left() - dw - 10
        x = max(scr.left() + 4, min(x, scr.right() - dw - 4))
        y = geo.top() + int(self.H * 0.18)
        y = max(scr.top() + 4, min(y, scr.bottom() - dh - 4))
        self.dialog.move(x, y)
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()

    def on_answer(self, ok):
        self.dialog = None
        if ok and self.target_path:
            self.after_eat_leave = True
            self.eat_to = (QPointF(self.file_anchor) if self.file_anchor
                           else QPointF(self.feet))
            self.set_state("eat_dash")
            # 吃之前不笑了：扑过去这一段只有 mouth 帧，笑声留到吃完之后
        else:
            self.target_path = None
            self.set_state("laugh2")
            self.after_eat_leave = False

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key_Escape:
            self.close_pet()


# ---------------------------------------------------------------- 变色
COLOR_SHIFTS = [
    ("原色", 0), ("橘红", 20), ("青柠", 45), ("薄荷", 85),
    ("天蓝", 150), ("紫罗兰", 215), ("玫红", 300),
]


def make_shadow_pm(pm, blur=4, strength=0.6):
    """从帧的 alpha 生成一张模糊的深色投影，用来做“跳出屏幕”的立体感"""
    img = pm.toImage().convertToFormat(QImage.Format_RGBA8888)
    ptr = img.bits()
    ptr.setsize(img.byteCount())
    arr = np.frombuffer(ptr, np.uint8).reshape(img.height(), img.bytesPerLine() // 4, 4)
    a = arr[:, : img.width(), 3].astype(np.float32)
    for _ in range(blur):
        a = (a * 4.0 + np.roll(a, 1, 0) + np.roll(a, -1, 0)
             + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 8.0
    alpha = np.clip(a * strength, 0, 255).astype(np.uint8)
    h, w = alpha.shape
    buf = np.zeros((h, w, 4), dtype=np.uint8)
    buf[..., 0] = 28
    buf[..., 1] = 20
    buf[..., 2] = 10
    buf[..., 3] = alpha
    qimg = QImage(buf.tobytes(), w, h, w * 4, QImage.Format_RGBA8888).copy()
    return QPixmap.fromImage(qimg)


def tint_pixmap(pm, hue_shift_deg):
    img = pm.toImage().convertToFormat(QImage.Format_RGBA8888)
    w_, h_ = img.width(), img.height()
    ptr = img.bits()
    ptr.setsize(img.byteCount())
    arr = np.frombuffer(ptr, np.uint8).reshape(h_, img.bytesPerLine() // 4, 4)[:, :w_, :].copy()
    rgb = arr[..., :3].astype(np.float32) / 255.0
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    diff = mx - mn + 1e-6
    # hue
    hh = np.zeros_like(mx)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    cond = mx == r
    hh[cond] = ((g[cond] - b[cond]) / diff[cond]) % 6
    cond = (mx == g) & ~(mx == r)
    hh[cond] = (b[cond] - r[cond]) / diff[cond] + 2
    cond = (mx == b) & ~(mx == r) & ~(mx == g)
    hh[cond] = (r[cond] - g[cond]) / diff[cond] + 4
    hh = (hh * 60.0 + hue_shift_deg) % 360.0
    s = np.where(mx > 0, diff / np.maximum(mx, 1e-6), 0)
    v = mx
    c = v * s
    hp = hh / 60.0
    xx = c * (1 - np.abs(hp % 2 - 1))
    seg = (hp.astype(np.int32) % 6)
    z = np.zeros_like(c)
    rp = np.select([seg == 0, seg == 1, seg == 2, seg == 3, seg == 4, seg == 5],
                   [c, xx, z, z, xx, c])
    gp = np.select([seg == 0, seg == 1, seg == 2, seg == 3, seg == 4, seg == 5],
                   [xx, c, c, xx, z, z])
    bp = np.select([seg == 0, seg == 1, seg == 2, seg == 3, seg == 4, seg == 5],
                   [z, z, xx, c, c, xx])
    m = v - c
    out = np.stack([rp + m, gp + m, bp + m], axis=2) * 255.0
    arr[..., :3] = np.clip(out, 0, 255).astype(np.uint8)
    qimg = QImage(arr.tobytes(), w_, h_, w_ * 4, QImage.Format_RGBA8888).copy()
    return QPixmap.fromImage(qimg)


# ---------------------------------------------------------------- main
def main():
    global _hook_ref
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    icon_path = rpath("assets", "pet.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    _hook_ref = start_mouse_hook()
    pet = Pet()
    pet.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()










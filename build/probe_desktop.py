# -*- coding: utf-8 -*-
"""探测桌面图标列表（SysListView32），用于点击文件后走过去"""
import ctypes
from ctypes import wintypes as w

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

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


def find_listview():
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


def read_icons():
    hwnd = find_listview()
    if not hwnd:
        return []
    pid = w.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    hproc = kernel32.OpenProcess(PROCESS_VM_OPERATION | PROCESS_VM_READ | PROCESS_VM_WRITE, False, pid)
    if not hproc:
        return []
    addr = kernel32.VirtualAllocEx(hproc, None, 4096, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE)
    count = user32.SendMessageW(hwnd, LVM_GETITEMCOUNT, 0, 0)
    items = []
    origin = w.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(origin))
    for i in range(count):
        # rect
        rect = w.RECT(0, 0, 0, 0)
        zero = (ctypes.c_char * 16)()
        kernel32.WriteProcessMemory(hproc, addr, zero, 16, None)
        ok = user32.SendMessageW(hwnd, LVM_GETITEMRECT, i, addr)
        kernel32.ReadProcessMemory(hproc, addr, ctypes.byref(rect), 16, None)
        if not ok:
            continue
        # text
        text_addr = addr + 0x100
        item_addr = addr + 0x200
        lvi = LVITEMW()
        lvi.mask = 1
        lvi.iItem = i
        lvi.iSubItem = 0
        lvi.pszText = ctypes.c_void_p(text_addr)
        lvi.cchTextMax = 260
        kernel32.WriteProcessMemory(hproc, item_addr, ctypes.byref(lvi), ctypes.sizeof(lvi), None)
        user32.SendMessageW(hwnd, LVM_GETITEMTEXTW, i, item_addr)
        buf = ctypes.create_unicode_buffer(300)
        kernel32.ReadProcessMemory(hproc, text_addr, buf, 520, None)
        name = buf.value
        items.append({"name": name,
                      "x": origin.x + rect.left, "y": origin.y + rect.top,
                      "r": origin.x + rect.right, "b": origin.y + rect.bottom})
    kernel32.VirtualFreeEx(hproc, addr, 0, 0x8000)
    kernel32.CloseHandle(hproc)
    return items


if __name__ == "__main__":
    items = read_icons()
    print("count", len(items))
    for it in items[:25]:
        print(it)

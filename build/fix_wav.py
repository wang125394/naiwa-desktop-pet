# -*- coding: utf-8 -*-
"""修正 WAV 头（data 块长度不规范会导致 winsound 播放失败），重写为标准 PCM WAV"""
import sys, os, wave

def fix(path):
    raw = open(path, "rb").read()
    idx = raw.find(b"data")
    if idx < 0:
        print("no data chunk", path)
        return
    payload = raw[idx + 8:]
    # 去掉尾部可能的奇数填充
    if len(payload) % 2:
        payload = payload[:-1]
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(40000)
        w.writeframes(payload)
    with wave.open(path, "rb") as w:
        print(os.path.basename(path), "ok", w.getnchannels(), w.getsampwidth(),
              w.getframerate(), w.getnframes(), round(w.getnframes() / w.getframerate(), 2), "s")

for p in sys.argv[1:]:
    fix(p)

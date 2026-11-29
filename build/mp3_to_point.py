import sys, os
import numpy as np
import soundfile as sf
import wave

src = r"C:\Users\86186\Desktop\11月29日 (1).mp3"
dst = os.path.join(os.path.dirname(__file__), "..", "src", "assets", "point.wav")
dst = os.path.abspath(dst)
data, sr = sf.read(src, dtype="float32", always_2d=True)
print("in", data.shape, sr)
# 单声道 + 22050Hz
mono = data.mean(axis=1)
if sr != 22050:
    n = int(round(len(mono) * 22050 / sr))
    idx = np.linspace(0, len(mono) - 1, n)
    mono = np.interp(idx, np.arange(len(mono)), mono).astype(np.float32)
    sr = 22050
# 峰值归一 + 轻微补长（避免突兀截断）
peak = float(np.max(np.abs(mono))) or 1.0
mono = mono / peak * 0.92
fade = min(1200, len(mono) // 8)
mono[:fade] *= np.linspace(0, 1, fade)
mono[-fade:] *= np.linspace(1, 0, fade)
pcm = (mono * 32767).astype(np.int16)
with wave.open(dst, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(pcm.tobytes())
print("out", dst, len(pcm) / sr, "s", os.path.getsize(dst), "bytes")

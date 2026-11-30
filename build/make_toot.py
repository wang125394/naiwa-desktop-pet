"""合成一声卡通“噗”——短、闷、带点气泡尾音"""
import wave, numpy as np

SR = 22050
dur = 0.46
t = np.linspace(0, dur, int(SR * dur), endpoint=False)
env = np.exp(-t * 9.0) * (1 - np.exp(-t * 60.0))
# 基频从 120Hz 掉到 55Hz，再加点抖动
f = 120 * np.exp(-t * 2.2) + 55
phase = 2 * np.pi * np.cumsum(f) / SR
tone = np.sin(phase) + 0.28 * np.sin(2 * phase)
# 气声噪：低频调制过的噪声
rng = np.random.default_rng(7)
noise = rng.normal(0, 1, t.size)
k = int(SR * 0.01)
noise = np.convolve(noise, np.ones(k) / k, mode="same")
trem = 0.55 + 0.45 * np.sin(2 * np.pi * 26 * t)
sig = (0.62 * tone + 0.5 * noise * trem) * env
sig = sig / (np.max(np.abs(sig)) + 1e-9) * 0.9
fade = int(SR * 0.02)
sig[:fade] *= np.linspace(0, 1, fade)
sig[-fade:] *= np.linspace(1, 0, fade)
pcm = (sig * 32767).astype(np.int16)
with wave.open(r"C:\Users\86186\Doubao\chats\2026-11-29\new-chat-6\src\assets\toot.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("ok", dur, "s")

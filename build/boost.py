import wave, numpy as np
for f in ("laugh", "burp", "chomp"):
    p = f"src/assets/{f}.wav"
    w = wave.open(p, "rb"); n, sw, ch, sr = w.getnframes(), w.getsampwidth(), w.getnchannels(), w.getframerate()
    data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    w.close()
    peak = float(np.max(np.abs(data))) or 1.0
    gain = min(2.2, 29000.0 / peak)
    data2 = np.clip(data * gain, -32767, 32767).astype(np.int16)
    out = wave.open(p, "wb"); out.setnchannels(ch); out.setsampwidth(sw); out.setframerate(sr)
    out.writeframes(data2.tobytes()); out.close()
    print(f, "peak %.0f gain %.2f -> %.0f" % (peak, gain, float(np.max(np.abs(data2)))))

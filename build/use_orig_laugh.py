import wave, shutil
src = r"C:\Users\86186\Desktop\naiwa-pet-v2.5.1-portable\原版笑声.wav"
r = wave.open(src, "rb")
p = r.getparams()
data = r.readframes(r.getnframes()); r.close()
w = wave.open("src/assets/laugh.wav", "wb")
w.setnchannels(p.nchannels); w.setsampwidth(p.sampwidth); w.setframerate(p.framerate)
w.writeframes(data); w.close()
c = wave.open("src/assets/laugh.wav", "rb")
print("laugh.wav", c.getnchannels(), c.getframerate(), round(c.getnframes()/c.getframerate(), 2), "s")

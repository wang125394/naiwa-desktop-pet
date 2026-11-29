import sys, os, time, threading
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import pet as P
t0 = time.time()
P.play_sound("laugh.wav")
time.sleep(0.8)
P.play_sound("burp.wav")   # 打断上一段
time.sleep(2.6)
print("sound pipeline alive, %.2fs" % (time.time() - t0))

import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import pet as P
t0 = time.time()
for n in ("laugh.wav", "burp.wav", "chomp.wav", "ding.wav", "step.wav", "whoosh.wav"):
    P.play_sound(n)
    dt = time.time() - t0
    print(n, "non-blocking ok %.3fs" % dt)
    assert dt < 1.0
time.sleep(1.5)
print("done, total %.2fs (调用本身不阻塞)" % (time.time() - t0))

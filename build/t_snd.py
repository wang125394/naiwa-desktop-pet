import winsound, time
print([a for a in dir(winsound) if a.startswith("SND")])
t0 = time.time()
winsound.PlaySound(r"src\assets\laugh.wav", winsound.SND_FILENAME | winsound.SND_NODEFAULT)
print("sync elapsed %.2f (应为 ~4s)" % (time.time() - t0))

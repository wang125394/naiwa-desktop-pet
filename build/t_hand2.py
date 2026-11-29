from PIL import Image
import numpy as np
im = Image.open(r"src\ready\point2.png").convert("RGBA")
a = np.asarray(im)[:, :, 3]
H, W = a.shape
ys, xs = np.where(a > 140)
print("bbox", xs.min(), ys.min(), xs.max(), ys.max(), W, H)
x0 = xs.min()
rows = ys[xs <= x0 + 6]
print("leftmost x", x0, "y range", rows.min(), rows.max(), "mean", rows.mean())
print("fx", x0 / W, "fy", float(np.median(rows)) / H)
# bottom (feet)
print("feety", ys.max() / H)
alpha = a.astype(float)
print("opaque ratio", (a > 200).mean().round(3))

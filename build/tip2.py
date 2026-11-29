from PIL import Image
import numpy as np
im = Image.open("src/assets/point.png").convert("RGBA")
a = np.array(im); al = a[:, :, 3]; H, W = al.shape
ys, xs = np.where(al > 180)
# 指尖：左下方向，限制在手臂区域（左半、腰部以上）
m = (xs < W * 0.45) & (ys < H * 0.72) & (ys > H * 0.35)
tx, ty = xs[m].min(), ys[m][xs[m].argmin()]
print("W,H", W, H, "tip", tx, ty, "frac", round(tx/W, 3), round(ty/H, 3))

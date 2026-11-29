from PIL import Image
import numpy as np
for name in ("point",):
    im = Image.open(f"src/assets/{name}.png").convert("RGBA")
    a = np.array(im)[:, :, 3]
    ys, xs = np.where(a > 180)
    # 左上极端点（手指尖）
    score = xs + ys
    i = int(np.argmin(score))
    print(name, "size", im.size, "tip(ul)", xs[i], ys[i],
          "frac", round(xs[i]/im.size[0], 3), round(ys[i]/im.size[1], 3))
    # 手附近区域均值，用于画箭头起点
    region = (xs < im.size[0]*0.55) & (ys < im.size[1]*0.55)
    print("  hand region centroid", int(xs[region].mean()), int(ys[region].mean()),
          "frac", round(xs[region].mean()/im.size[0],3), round(ys[region].mean()/im.size[1],3))

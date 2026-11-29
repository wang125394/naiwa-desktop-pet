from PIL import Image
import numpy as np, os
d = "src/ready"
names = sorted(os.listdir(d))
frames = [Image.open(os.path.join(d, n)).convert("RGBA") for n in names]
w, h = frames[0].size
sheet = Image.new("RGB", (w*4, h*2), (30, 30, 34))
for i, f in enumerate(frames):
    bg = Image.new("RGB", f.size, (30, 30, 34))
    bg.paste(f, (0, 0), f)
    sheet.paste(bg, ((i % 4) * w, (i // 4) * h))
sheet.resize((w*4//2, h*2//2)).save("build/ready_sheet.png")
for n, f in zip(names, frames):
    a = np.array(f)[:, :, 3]
    ys, xs = np.where(a > 20)
    print(n, "bbox", xs.min(), ys.min(), xs.max(), ys.max())

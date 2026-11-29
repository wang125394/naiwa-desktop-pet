import os
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..", "src", "assets")
names = ["0_original", "walk1", "walk2", "laugh", "point", "mouth", "chew", "full"]
thumbs = []
for n in names:
    im = Image.open(os.path.join(ROOT, n + ".png")).convert("RGBA")
    im.thumbnail((260, 360), Image.LANCZOS)
    thumbs.append((n, im))

W, H = 260, 380
sheet = Image.new("RGB", (W * 4, H * 2))
for i, (n, im) in enumerate(thumbs):
    cell = Image.new("RGB", (W, H), (90, 140, 200))   # 蓝底看白边
    # 棋盘格
    for y in range(0, H, 20):
        for x in range(0, W, 20):
            if (x // 20 + y // 20) % 2 == 0:
                cell.paste((120, 170, 230), (x, y, x + 20, y + 20))
    cell.paste(im, ((W - im.width) // 2, H - im.height - 10), im)
    sheet.paste(cell, (W * (i % 4), H * (i // 4)))
sheet.save(os.path.join(os.path.dirname(__file__), "preview.png"))

# ico
src = Image.open(os.path.join(ROOT, "0_original.png")).convert("RGBA")
bbox = src.getbbox()
crop = src.crop(bbox)
side = max(crop.size)
canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
canvas.paste(crop, ((side - crop.width) // 2, (side - crop.height) // 2), crop)
canvas.save(os.path.join(ROOT, "pet.ico"), sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
print("done")

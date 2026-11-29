# -*- coding: utf-8 -*-
"""把白色背景的角色图抠成透明 PNG，输出到 src/ready/"""
import os, sys, json
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

SRC = os.path.join(os.path.dirname(__file__), "..", "src", "frames")
OUT = os.path.join(os.path.dirname(__file__), "..", "src", "ready")
os.makedirs(OUT, exist_ok=True)

CANVAS = (1312, 1797)  # 统一画布，保证各帧对齐


def largest_component(mask, down=6):
    """粗网格上取最大连通块，用来去掉水印/杂点"""
    mask = np.asarray(mask).astype(np.uint8)
    h, w = mask.shape
    sh, sw = max(1, h // down), max(1, w // down)
    m = mask[: sh * down, : sw * down].reshape(sh, down, sw, down).max(axis=(1, 3))
    small = m.astype(np.uint8)
    lab = np.zeros_like(small, dtype=np.int32)
    cur = 0
    best, best_size = 0, 0
    for y in range(sh):
        for x in range(sw):
            if small[y, x] and lab[y, x] == 0:
                cur += 1
                q = deque([(y, x)])
                lab[y, x] = cur
                size = 0
                while q:
                    cy, cx = q.popleft()
                    size += 1
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = cur
                            q.append((ny, nx))
                if size > best_size:
                    best, best_size = cur, size
    keep_small = (lab == best).astype(np.uint8) * 255
    keep_img = Image.fromarray(keep_small).resize((w, h), Image.BILINEAR)
    return np.asarray(keep_img).astype(np.float32) / 255.0


def border_bg(mask, down=4):
    """从四边连通的白底区域（保证只去外部背景，不吃掉身体内部）"""
    mask = np.asarray(mask).astype(np.uint8)
    h, w = mask.shape
    sh, sw = max(1, h // down), max(1, w // down)
    small = mask[: sh * down, : sw * down].reshape(sh, down, sw, down).max(axis=(1, 3)).astype(np.uint8)
    vis = np.zeros_like(small, dtype=np.uint8)
    q = deque()
    for x in range(sw):
        for y in (0, sh - 1):
            if small[y, x] and not vis[y, x]:
                vis[y, x] = 1
                q.append((y, x))
    for y in range(sh):
        for x in (0, sw - 1):
            if small[y, x] and not vis[y, x]:
                vis[y, x] = 1
                q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and not vis[ny, nx]:
                vis[ny, nx] = 1
                q.append((ny, nx))
    vis_img = Image.fromarray(vis * 255).resize((w, h), Image.BILINEAR)
    return np.asarray(vis_img).astype(np.float32) / 255.0 > 0.5


def process(name):
    p = os.path.join(SRC, name)
    im = Image.open(p).convert("RGB")
    if im.size != CANVAS:
        im = im.resize(CANVAS, Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    mn = a.min(axis=2)
    mx = a.max(axis=2)
    sat = mx - mn
    whiteish = (mn > 190) & (sat < 16)        # 白底 + 浅灰投影都算外部
    outside = border_bg(whiteish)          # 外部连通的白色
    keep = ~outside                          # 保留 = 非外部背景（内部高光自动补实）
    keep = keep * largest_component(keep)    # 只留主体，去掉水印碎块
    soft = np.clip((238.0 - mn) / 24.0, 0.0, 1.0)   # 靠白越透，边缘自然
    alpha = (keep.astype(np.float32) * soft) * 255.0
    # 脚底地面投影：底部带状区域内浅灰像素直接清掉（腿脚是深棕，不会被误删）
    band = int(CANVAS[1] * 0.84)
    yy = np.arange(CANVAS[1])[:, None] >= band
    shadow = yy & (mn > 150) & (sat < 55)
    alpha[shadow] = 0.0

    aimg = Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.MinFilter(3))
    aimg = aimg.filter(ImageFilter.GaussianBlur(0.9))
    rgba = im.convert("RGBA")
    rgba.putalpha(aimg)

    # 去除边缘残留白边：把接近透明的像素颜色往体内扩散一下
    arr = np.asarray(rgba).astype(np.float32)
    al = arr[..., 3:4] / 255.0
    arr[..., :3] = np.where(al > 0.02, arr[..., :3], 0)
    rgba = Image.fromarray(arr.astype(np.uint8), "RGBA")

    bbox = rgba.getbbox()
    out = os.path.join(OUT, os.path.splitext(name)[0].replace("_raw", "") + ".png")
    rgba.save(out)
    return out, bbox


if __name__ == "__main__":
    files = ["0_original.jpg", "laugh_raw.png", "point_raw.png", "mouth_raw.png",
             "chew_raw.png", "full_raw.png", "walk1_raw.png", "walk2_raw.png"]
    meta = {}
    for f in files:
        try:
            o, b = process(f)
            meta[f] = b
            print("OK", o, b)
        except Exception as e:
            print("FAIL", f, e)
    print(json.dumps(meta, ensure_ascii=False, indent=1))


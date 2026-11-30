# -*- coding: utf-8 -*-
"""更精细的抠图：全分辨率泛洪 + 最大连通域 + 超采样软边 + 白色去污染
   输出 src/ready/*.png（1312x1797 统一画布）"""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = os.path.join(os.path.dirname(__file__), "..", "src", "frames")
OUT = os.path.join(os.path.dirname(__file__), "..", "src", "ready")
os.makedirs(OUT, exist_ok=True)
CANVAS = (1312, 1797)


def bg_mask(im):
    a = np.asarray(im).astype(np.int16)
    mn = a.min(axis=2)
    mx = a.max(axis=2)
    sat = mx - mn
    return ((mn >= 196) & (sat <= 15)).astype(np.uint8) * 255


def flood_from_border(mask_img):
    """全分辨率泛洪：把与画面四边连通的白色区域标成 128"""
    img = mask_img.copy()
    W, H = img.size
    seeds = [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1),
             (W // 2, 0), (W // 2, H - 1), (0, H // 2), (W - 1, H // 2),
             (W // 4, 0), (W // 4, H - 1), (3 * W // 4, 0), (3 * W // 4, H - 1)]
    for s in seeds:
        if img.getpixel(s) == 255:
            ImageDraw.floodfill(img, s, 128, thresh=0)
    return img


def keep_fill(keep_img, seed):
    """从 seed 泛洪，只保留主体那一个连通域"""
    img = keep_img.copy()
    ImageDraw.floodfill(img, seed, 200, thresh=0)
    return img


def pick_seed(keep):
    ys, xs = np.where(keep)
    cy, cx = int(np.mean(ys)), int(np.mean(xs))
    # 从重心往下找一个真的在身上的点
    for r in range(0, 400, 6):
        for dy in (0, r, -r):
            y = min(max(cy + dy, 0), keep.shape[0] - 1)
            row = np.where(keep[y])[0]
            if len(row):
                return (int(np.median(row)), y)
    return (int(np.median(xs)), cy)


def process(name):
    p = os.path.join(SRC, name)
    im = Image.open(p).convert("RGB")
    if im.size != CANVAS:
        im = im.resize(CANVAS, Image.LANCZOS)
    W, H = im.size

    bgi = Image.fromarray(bg_mask(im), "L")
    bgi = flood_from_border(bgi)
    outside = np.asarray(bgi) == 128
    keep = (~outside)
    keep_img = Image.fromarray(keep.astype(np.uint8) * 255, "L")
    keep_img = keep_fill(keep_img, pick_seed(keep))
    body = np.asarray(keep_img) == 200
    keep = body

    # 保底：万一泛洪把身体吃掉一大块，用原始 keep 的最大块兜底
    if body.mean() < 0.02:
        keep = ~outside
        keep_img = Image.fromarray(keep.astype(np.uint8) * 255, "L")
        keep_img = keep_fill(keep_img, pick_seed(keep))
        keep = np.asarray(keep_img) == 200

    a0 = Image.fromarray(keep.astype(np.uint8) * 255, "L")
    # 超采样平滑边缘（不腐蚀形体）
    small = a0.resize((W // 3, H // 3), Image.LANCZOS)
    soft = small.resize((W, H), Image.LANCZOS)
    soft = soft.filter(ImageFilter.GaussianBlur(0.7))
    alpha = np.asarray(soft).astype(np.float32)
    # 体内一定是实心：只让边缘向外羽化，绝不向内侵蚀（腿脚手指不会变半透明）
    alpha = np.maximum(alpha, keep.astype(np.float32) * 255.0)

    # 腿脚之间被包住的白灰地面投影：下部区域的白灰像素清成透明
    a2 = np.asarray(im).astype(np.int16)
    mn2 = a2.min(axis=2)
    sat2 = a2.max(axis=2) - mn2
    yy = np.arange(H)[:, None] >= int(H * 0.68)
    ground = yy & (mn2 >= 190) & (sat2 <= 22)
    alpha[ground] = 0.0

    arr = np.asarray(im).astype(np.float32)
    al = (alpha / 255.0)[..., None]
    # 白色去污染：半透明边缘按白底反解，避免白边光晕
    with np.errstate(divide="ignore", invalid="ignore"):
        core = arr - 255.0 * (1.0 - al)
        fixed = np.where(al > 0.25, core / np.maximum(al, 1e-3), arr)
    fixed = np.clip(fixed, 0, 255)
    # 实体区域用原色，只在边缘用反解色
    solid = al[..., 0] > 0.92
    out_rgb = np.where(solid[..., None], arr, fixed)

    rgba = np.dstack([out_rgb, alpha]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    bbox = img.getbbox()
    o = os.path.join(OUT, os.path.splitext(name)[0].replace("_raw", "") + ".png")
    img.save(o)
    return o, bbox


if __name__ == "__main__":
    files = ["0_original.jpg", "laugh_raw.png", "point_raw.png", "mouth_raw.png",
             "chew_raw.png", "full_raw.png", "walk1_raw.png", "walk2_raw.png",
             "walkL1_raw.png", "walkL2_raw.png", "start_raw.png", "point2_raw.png", "poop_raw.png", "run1_raw.png", "run2_raw.png", "walkW1_raw.png", "walkW2_raw.png", "lick_raw.png", "walkX1_raw.png", "walkX2_raw.png", "run3_raw.png",
                 "walk3a_raw.png", "walk3b_raw.png", "ball1_raw.png", "ball2_raw.png", "walk4a_raw.png", "walk4b_raw.png", "walk5a_raw.png", "walk5b_raw.png"]
    meta = {}
    for f in files:
        try:
            o, b = process(f)
            meta[f] = b
            print("OK", os.path.basename(o), b)
        except Exception as e:
            print("FAIL", f, repr(e))
    print(json.dumps(meta, ensure_ascii=False))


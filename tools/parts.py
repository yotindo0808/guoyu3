"""把老師的彩色生字依顏色切成部件圖。
老師的配色固定照寫字順序：粉紅 → 藍 → 綠 → 黃 → 橘（之後若有紫、紅再接在後面），
所以切出來的部件依這個顏色順序排，就是部件的書寫先後。
回傳每個部件的圖（PNG／WebP 用）和它在整個字裡的位置（0～1 的比例）。"""
import colorsys
import numpy as np
from PIL import Image

ORDER = [345, 205, 165, 55, 30, 280, 0]  # 粉紅、藍、綠、黃、橘、紫、紅（色相角度）

def _hue_dist(a, b):
    d = abs(a - b) % 360
    return np.minimum(d, 360 - d)

def split(path, n_expect=None):
    im = Image.open(path).convert("RGBA"); a = np.asarray(im).astype(np.float32)
    rgb = a[..., :3] / 255; al = a[..., 3] / 255
    mx = rgb.max(-1); mn = rgb.min(-1); sat = (mx - mn) / (mx + 1e-6)
    H, W = mx.shape
    ink = (al > .15) & (sat > .22) & (mx > .2)
    ys, xs = np.nonzero(ink)
    if not len(ys): return []
    hv = np.array([colorsys.rgb_to_hsv(*rgb[y, x])[0] * 360 for y, x in zip(ys, xs)])
    strong = sat[ys, xs] > .45
    bins = np.histogram(hv[strong], bins=36, range=(0, 360))[0]; tot = max(1, strong.sum())
    peaks = [i * 10 + 5 for i in range(36) if bins[i] > tot * .025 and bins[i] >= bins[(i - 1) % 36] and bins[i] >= bins[(i + 1) % 36]]
    # 相鄰兩格都是高峰時只留一個
    peaks = [p for k, p in enumerate(peaks) if not (k and p - peaks[k - 1] <= 10 and bins[(p - 5) // 10] <= bins[(peaks[k - 1] - 5) // 10])]
    peaks.sort(key=lambda p: min(range(len(ORDER)), key=lambda k: _hue_dist(p, ORDER[k])))
    lab = np.argmin(np.stack([_hue_dist(hv, p) for p in peaks]), 0)
    out = []
    for k, p in enumerate(peaks):
        sel = lab == k
        if sel.sum() < 30: continue
        py, px = ys[sel], xs[sel]
        y0, y1, x0, x1 = py.min(), py.max() + 1, px.min(), px.max() + 1
        part = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        part[py - y0, px - x0] = a[py, px].astype(np.uint8)
        out.append({"img": Image.fromarray(part, "RGBA"), "x": x0 / W, "y": y0 / H, "w": (x1 - x0) / W, "h": (y1 - y0) / H, "hue": p})
    return out

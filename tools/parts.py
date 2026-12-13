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

def _stroke(m):
    """估筆畫粗細：每一列連續筆畫長度的中位數"""
    runs = []
    for row in list(m) + list(m.T):
        d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
        st, en = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
        runs += list(en - st)
    return float(np.median(runs)) if runs else 4

def _between(m, D):
    """m 在某個方向的兩側都有點，而且兩側之間的空隙不超過 D 像素（筆畫被別的筆畫壓斷的地方）"""
    out = np.zeros_like(m); BIG = 10 ** 6
    for dy, dx in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        fa = np.full(m.shape, BIG); fb = np.full(m.shape, BIG)
        for t in range(D, 0, -1):
            fa = np.where(_shift(m, dy * t, dx * t), t, fa); fb = np.where(_shift(m, -dy * t, -dx * t), t, fb)
        out |= (fa + fb - 1 <= D)
    return out

def _shift(m, dy, dx):
    H, W = m.shape; r = np.zeros_like(m)
    ys, ye = max(dy, 0), H + min(dy, 0); xs, xe = max(dx, 0), W + min(dx, 0)
    r[ys:ye, xs:xe] = m[ys - dy:ye - dy, xs - dx:xe - dx]
    return r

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
    full = np.zeros((H, W), bool); full[ys, xs] = True
    D = max(3, round(_stroke(full) * 1.4))
    for k, p in enumerate(peaks):
        sel = lab == k
        if sel.sum() < 30: continue
        m = np.zeros((H, W), bool); m[ys[sel], xs[sel]] = True
        # 被後面部件蓋住的地方補回來：別的顏色的筆畫上，這個部件在兩側（左右、上下或斜向）都有筆畫，就是被壓住的部分
        gap = (full & ~m & _between(m, D)) | (~full & _between(m, 2))   # 後面那個：顏色交界的白縫
        col = np.median(a[ys[sel], xs[sel]], 0)
        from scipy import ndimage
        from scipy import ndimage
        # 去掉零星的雜點（顏色交界的反鋸齒像素被分到這個部件）
        lb, n = ndimage.label(m | gap, np.ones((3, 3)))
        if n > 1:
            sz = ndimage.sum(np.ones_like(lb), lb, range(1, n + 1)); keep = np.zeros(n + 1, bool); keep[1:] = sz >= max(12, D * D * .6)
            gap &= keep[lb]; m &= keep[lb]
        py, px = np.nonzero(m | gap)
        y0, y1, x0, x1 = py.min(), py.max() + 1, px.min(), px.max() + 1
        part = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        part[py - y0, px - x0] = a[py, px].astype(np.uint8)
        inner = ndimage.binary_erosion(m | gap, np.ones((3, 3)))   # 筆畫內部一律塗成部件顏色，蓋掉原圖筆畫接縫的淺色細線
        gap = gap | inner
        gy, gx = np.nonzero(gap)
        if len(gy): part[gy - y0, gx - x0] = np.concatenate([col[:3], [255]]).astype(np.uint8)
        out.append({"img": Image.fromarray(part, "RGBA"), "x": x0 / W, "y": y0 / H, "w": (x1 - x0) / W, "h": (y1 - y0) / H, "hue": p})
    return out


def merge(path, ps, groups):
    """把幾個部件合成一個：groups 是部件編號的分組，例如 [[0], [1, 2]]；組內後面的部件疊在上面"""
    W, H = Image.open(path).size; out = []
    for g in groups:
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for k in g:
            p = ps[k]; cv.alpha_composite(p["img"], (round(p["x"] * W), round(p["y"] * H)))
        x0, y0, x1, y1 = cv.getbbox()
        out.append({"img": cv.crop((x0, y0, x1, y1)), "x": x0 / W, "y": y0 / H, "w": (x1 - x0) / W, "h": (y1 - y0) / H, "hue": ps[g[0]]["hue"]})
    return out

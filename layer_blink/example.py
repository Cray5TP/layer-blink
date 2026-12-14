"""A fictional flat-vector character drawn in code (no external art) for the demo and the tests.

Layers: background, hair_back, skin (face + neck + shirt), eye_white, iris, lower_lid, upper_lid, brow, hair_front.
"""
import cv2
import numpy as np

from .core import write_png

Q = 4   # sub-pixel bits for anti-aliased shapes


def _rgb(r, g, b):
    return np.array([b, g, r], np.float32)


def _pts(p):
    return np.round(np.asarray(p, np.float64) * (1 << Q)).astype(np.int32)


class Canvas:
    """One RGBA layer; shapes are drawn as anti-aliased masks and painted with straight alpha."""

    def __init__(self, s):
        self.s = s
        self.img = np.zeros((s, s, 4), np.float32)

    def _m(self):
        return np.zeros((self.s, self.s), np.uint8)

    def paint(self, m, color, alpha=1.0):
        a = (m.astype(np.float32) / 255 * alpha)[..., None]
        la = self.img[..., 3:4] / 255
        na = a + la * (1 - a)
        self.img[..., :3] = (np.asarray(color) * a + self.img[..., :3] * la * (1 - a)) / np.maximum(na, 1e-6)
        self.img[..., 3:4] = na * 255

    def poly(self, pts, color, alpha=1.0):
        m = self._m(); cv2.fillPoly(m, [_pts(pts)], 255, cv2.LINE_AA, Q); self.paint(m, color, alpha)

    def ellipse(self, c, ax, color, alpha=1.0, angle=0):
        m = self._m(); cv2.ellipse(m, tuple(_pts(c)), tuple(_pts(ax)), angle, 0, 360, 255, -1, cv2.LINE_AA, Q); self.paint(m, color, alpha)

    def line(self, pts, color, width, alpha=1.0):
        m = self._m(); cv2.polylines(m, [_pts(pts)], False, 255, max(1, round(width)), cv2.LINE_AA, Q); self.paint(m, color, alpha)

    def mask_of(self, fn):
        m = self._m(); fn(m); return m

    def out(self):
        return np.clip(self.img, 0, 255).round().astype(np.uint8)


def eye_curves(s, side, n=80):
    """Top and bottom outline of one almond eye. side=-1: screen-left eye, +1: its mirror."""
    cx, cy, w, h = 0.365 * s, 0.53 * s, 0.185 * s, 0.115 * s
    t = np.linspace(0, 1, n)
    sn = np.sin(np.pi * t)
    x = cx + (t - 0.5) * w
    tilt = 0.12 * h * (t - 0.5)                       # outer corner (t = 0) sits a little higher
    top = cy - 0.60 * h * sn ** 0.85 + tilt
    bot = cy + 0.40 * h * sn ** 1.2 + tilt
    if side > 0:
        x = s - x
    return x, top, bot, (cx if side < 0 else s - cx), cy, w, h


def build(s=1024):
    k = s / 1024
    HAIR, HAIR_D, HAIR_L = _rgb(38, 96, 112), _rgb(28, 70, 88), _rgb(78, 146, 158)
    SKIN, SKIN_D = _rgb(246, 205, 176), _rgb(232, 178, 150)
    L = {n: Canvas(s) for n in ("background", "hair_back", "skin", "eye_white", "iris", "lower_lid", "upper_lid", "brow", "hair_front")}

    bg = L["background"]
    bg.poly([(0, 0), (s, 0), (s, s), (0, s)], _rgb(228, 232, 250))
    bg.ellipse((0.5 * s, 0.5 * s), (0.46 * s, 0.46 * s), _rgb(206, 214, 244))

    hb = L["hair_back"]
    hb.ellipse((0.5 * s, 0.44 * s), (0.37 * s, 0.40 * s), HAIR_D)
    for sx in (-1, 1):
        x = 0.5 * s + sx * 0.30 * s
        hb.poly([(x - 0.08 * s, 0.50 * s), (x + 0.08 * s, 0.50 * s), (x + 0.05 * s, 0.92 * s), (x - 0.05 * s, 0.92 * s)], HAIR_D)

    sk = L["skin"]
    sk.poly([(0.10 * s, s), (0.17 * s, 0.86 * s), (0.34 * s, 0.80 * s), (0.66 * s, 0.80 * s), (0.83 * s, 0.86 * s), (0.90 * s, s)], _rgb(236, 112, 96))
    sk.poly([(0.43 * s, 0.70 * s), (0.57 * s, 0.70 * s), (0.58 * s, 0.82 * s), (0.42 * s, 0.82 * s)], SKIN)
    sk.poly([(0.43 * s, 0.76 * s), (0.57 * s, 0.76 * s), (0.58 * s, 0.82 * s), (0.42 * s, 0.82 * s)], SKIN_D)
    sk.poly([(0.38 * s, 0.80 * s), (0.62 * s, 0.80 * s), (0.5 * s, 0.90 * s)], _rgb(250, 238, 232))
    for sx in (-1, 1):
        sk.ellipse((0.5 * s + sx * 0.295 * s, 0.52 * s), (0.032 * s, 0.05 * s), SKIN_D)
    sk.ellipse((0.5 * s, 0.47 * s), (0.29 * s, 0.35 * s), SKIN)
    sk.ellipse((0.5 * s, 0.54 * s), (0.25 * s, 0.30 * s), SKIN)
    for sx in (-1, 1):
        sk.ellipse((0.5 * s + sx * 0.17 * s, 0.62 * s), (0.05 * s, 0.028 * s), _rgb(244, 140, 140), 0.45)
    sk.line([(0.485 * s, 0.585 * s), (0.5 * s, 0.597 * s), (0.515 * s, 0.585 * s)], SKIN_D * 0.9, 4 * k)
    sk.line(np.c_[0.5 * s + np.linspace(-0.05, 0.05, 20) * s, 0.69 * s + 0.018 * s * np.sin(np.linspace(0, np.pi, 20))], _rgb(190, 84, 92), 5 * k)

    top_l = bot_l = None
    for side in (-1, 1):
        x, top, bot, cx, cy, w, h = eye_curves(s, side)
        eye = lambda m, x=x, top=top, bot=bot: cv2.fillPoly(m, [_pts(np.r_[np.c_[x, top], np.c_[x, bot][::-1]])], 255, cv2.LINE_AA, Q)
        white = L["eye_white"].mask_of(eye)
        L["eye_white"].paint(white, _rgb(252, 250, 250))
        ic = (cx + 0.01 * w * -side, cy - 0.04 * h)                       # iris, slightly toward the nose
        r = 0.50 * h
        iris = L["iris"]
        for rr, col in ((r, _rgb(20, 64, 84)), (r * 0.86, _rgb(40, 126, 150)), (r * 0.62, _rgb(70, 170, 184))):
            m = iris.mask_of(lambda m, rr=rr: cv2.ellipse(m, tuple(_pts(ic)), tuple(_pts((rr * 0.86, rr))), 0, 0, 360, 255, -1, cv2.LINE_AA, Q))
            iris.paint(cv2.bitwise_and(m, white), col)
        iris.paint(cv2.bitwise_and(iris.mask_of(lambda m: cv2.ellipse(m, tuple(_pts(ic)), tuple(_pts((r * 0.26, r * 0.38))), 0, 0, 360, 255, -1, cv2.LINE_AA, Q)), white), _rgb(14, 18, 34))
        iris.ellipse((ic[0] - 0.30 * r, ic[1] - 0.30 * r), (0.2 * r, 0.2 * r), _rgb(255, 255, 255))
        iris.ellipse((ic[0] + 0.28 * r, ic[1] + 0.34 * r), (0.1 * r, 0.1 * r), _rgb(255, 255, 255), 0.9)

        LASH = _rgb(44, 30, 52)
        ul = L["upper_lid"]
        ul.line(np.c_[x, top - 0.006 * s], LASH, 0.013 * s)
        o = 0                                                         # index 0 is the outer corner for both eyes
        ox, oy = x[o], top[o]
        out = -1 if side < 0 else 1
        ul.poly([(ox, oy - 0.008 * s), (ox + out * 0.05 * s, oy - 0.028 * s), (ox + out * 0.01 * s, oy + 0.012 * s)], LASH)
        ul.line(np.c_[x + 0.0, top - 0.030 * s], _rgb(214, 150, 134), 3.5 * k, 0.9)      # lid crease
        L["lower_lid"].line(np.c_[x[8:-8], bot[8:-8] + 0.002 * s], _rgb(176, 112, 112), 3 * k)
        bx = np.linspace(x.min() - 0.005 * s, x.max() + 0.01 * s, 40)
        L["brow"].line(np.c_[bx, 0.395 * s - 0.022 * s * np.sin(np.linspace(0, np.pi, 40)) + 0.012 * s * (bx - cx) / w * (-side) * -1], HAIR_D, 0.014 * s)

    hf = L["hair_front"]
    hf.ellipse((0.5 * s, 0.25 * s), (0.34 * s, 0.17 * s), HAIR)
    bangs = [(0.17 * s, 0.26 * s), (0.83 * s, 0.26 * s), (0.79 * s, 0.38 * s)]
    zig = np.linspace(0.78, 0.22, 9) * s
    for i, xx in enumerate(zig):
        bangs.append((xx, (0.36 if i % 2 else 0.30) * s))
    bangs.append((0.21 * s, 0.38 * s))
    hf.poly(bangs, HAIR)
    for sx in (-1, 1):
        x = 0.5 * s + sx * 0.335 * s
        hf.poly([(x - sx * 0.04 * s, 0.30 * s), (x + sx * 0.05 * s, 0.34 * s), (x + sx * 0.03 * s, 0.68 * s), (x - sx * 0.05 * s, 0.62 * s), (x - sx * 0.06 * s, 0.45 * s)], HAIR)
    hf.line(np.c_[np.linspace(0.30, 0.46, 12) * s, 0.16 * s + 0.05 * s * np.sin(np.linspace(0, 1.5, 12))], HAIR_L, 0.012 * s, 0.8)
    hf.line(np.c_[np.linspace(0.54, 0.70, 12) * s, 0.16 * s + 0.05 * s * np.sin(np.linspace(0, 1.5, 12))], HAIR_L, 0.012 * s, 0.8)
    return {k_: v.out() for k_, v in L.items()}


def write_example(folder, size=1024):
    from pathlib import Path
    Path(folder).mkdir(parents=True, exist_ok=True)
    for name, img in build(size).items():
        write_png(Path(folder) / f"{name}.png", img)

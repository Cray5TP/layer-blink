"""Eye-blink stages from a character split into layers.

Closing a lid = (1) the eye white and iris are hidden from the top down, only inside the eye
mask; (2) the upper-lid layer (lash line) slides down to the lower lid line and flattens;
(3) everything else (lower lid, brow, hair) stays put. Eye pixels are never moved or redrawn.
"""
import json
from pathlib import Path

import cv2
import numpy as np

# Painting order, bottom to top. The first four are required.
ORDER = ("background", "hair_back", "skin", "eye_white", "iris", "lower_lid", "upper_lid", "brow", "hair_front")
REQUIRED = ("skin", "eye_white", "iris", "upper_lid")
FLATTEN = 0.5   # at full closure the upper lid layer is this much thinner


def read_rgba(path):
    img = cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"cannot decode {path}")
    if img.ndim == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    return img if img.shape[2] == 4 else np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])


def write_png(path, img):
    cv2.imencode(".png", img)[1].tofile(str(path))


def load_layers(folder, mapping=None):
    """Read layer PNGs. Default names are `<key>.png`; `mapping` (dict or path to JSON, default
    `<folder>/layers.json` if present) maps a key to another file name."""
    folder = Path(folder)
    if mapping is None and (folder / "layers.json").exists():
        mapping = folder / "layers.json"
    if mapping is not None and not isinstance(mapping, dict):
        mapping = json.loads(Path(mapping).read_text(encoding="utf-8"))
    mapping = mapping or {}
    layers = {}
    for key in ORDER:
        p = folder / mapping.get(key, f"{key}.png")
        if p.exists():
            layers[key] = read_rgba(p)
        elif key in REQUIRED:
            raise FileNotFoundError(f"required layer '{key}' not found: {p}")
    sizes = {v.shape[:2] for v in layers.values()}
    if len(sizes) != 1:
        raise ValueError(f"all layers must have the same size, got {sorted(sizes)}")
    return layers


def over(dst, src, mask=None):
    """Paint BGRA `src` onto float BGR `dst` in place; `mask` (0..1) scales src alpha."""
    a = src[..., 3:4].astype(np.float32) / 255
    if mask is not None:
        a = a * mask[..., None]
    dst[:] = dst * (1 - a) + src[..., :3].astype(np.float32) * a


def smooth(v, k=7):
    k = max(1, min(k, len(v) // 2 * 2 - 1))
    return np.convolve(np.pad(v, k // 2, mode="edge"), np.ones(k) / k, mode="valid")


class Eye:
    """Geometry of one eye: per-column top/bottom of the eye white and bottom edge of the lid line."""

    def __init__(self, x0, x1, top, bot, lid_alpha):
        self.x0, self.x1, self.top, self.bot = x0, x1, top, bot
        self.eh = float(np.max(bot - top))
        pad = int((x1 - x0) * 0.35)                       # the lid line extends past the eye corners (wing)
        self.cols = np.arange(max(0, x0 - pad), min(lid_alpha.shape[1], x1 + pad + 1))
        self.k = np.clip(self.cols - x0, 0, len(top) - 1)
        self.inside = (self.cols >= x0) & (self.cols <= x1)
        d = np.minimum(np.abs(self.cols - x0), np.abs(self.cols - x1))
        self.fade = np.where(self.inside, 1.0, np.clip(1 - d / max(1, pad), 0, 1))
        # lowest lid-line pixel per column, searched near the top edge of the eye white
        rows = np.arange(lid_alpha.shape[0])[:, None]
        ok = (lid_alpha[:, self.cols] > 60) & (rows < (top[self.k] + 0.35 * self.eh)[None, :])
        edge = np.where(ok.any(0), lid_alpha.shape[0] - 1 - np.argmax(ok[::-1], 0), np.nan).astype(np.float32)
        good = ~np.isnan(edge)
        if good.sum() >= 3:
            edge = smooth(np.interp(self.cols, self.cols[good], edge[good]).astype(np.float32))
        else:
            edge = top[self.k].astype(np.float32)
        self.edge = edge
        self.target = bot[self.k]                          # closed lid line sits on the lower lid line


def find_eyes(white, min_area=30):
    """Eye-white layer -> one Eye per connected blob, left to right."""
    a = (white[..., 3] > 128).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    out = []
    for i in sorted(range(1, n), key=lambda i: st[i, 0]):
        if st[i, cv2.CC_STAT_AREA] < min_area:
            continue
        x0, x1 = st[i, 0], st[i, 0] + st[i, 2] - 1
        cols = [np.flatnonzero(lab[:, x] == i) for x in range(x0, x1 + 1)]
        top = np.array([c[0] if c.size else np.nan for c in cols], np.float32)
        bot = np.array([c[-1] if c.size else np.nan for c in cols], np.float32)
        ok = ~np.isnan(top)
        xs = np.arange(len(top))
        out.append((x0, x1, smooth(np.interp(xs, xs[ok], top[ok])), smooth(np.interp(xs, xs[ok], bot[ok]))))
    return out


class Rig:
    def __init__(self, layers, bg=(255, 255, 255)):
        self.L, self.bg = layers, bg
        self.h, self.w = layers["skin"].shape[:2]
        self.eyes = [Eye(*e, layers["upper_lid"][..., 3]) for e in find_eyes(layers["eye_white"])]
        if not self.eyes:
            raise ValueError("no eye found in the eye_white layer (alpha > 128)")
        self.eye_mask = layers["eye_white"][..., 3] > 0   # lid coverage may only touch these pixels
        eh = max(e.eh for e in self.eyes)
        x0 = min(int(e.cols[0]) for e in self.eyes)
        x1 = max(int(e.cols[-1]) for e in self.eyes) + 1
        y0 = int(min(float(e.top.min()) for e in self.eyes) - eh * 1.1)
        y1 = int(max(float(e.bot.max()) for e in self.eyes) + eh * 0.5) + 1
        self.box = (max(0, y0), min(self.h, y1), max(0, x0), min(self.w, x1))   # only this box is ever repainted
        self.open = self._compose((0, self.h, 0, self.w), None, None)

    def _compose(self, box, visible, lid):
        y0, y1, x0, x1 = box
        sl = np.s_[y0:y1, x0:x1]
        dst = np.empty((y1 - y0, x1 - x0, 3), np.float32)
        dst[:] = self.bg
        for key in ORDER:
            layer = self.L.get(key)
            if layer is None:
                continue
            if key in ("eye_white", "iris") and visible is not None:
                over(dst, layer[sl], visible)
            elif key == "upper_lid" and lid is not None:
                over(dst, lid)
            else:
                over(dst, layer[sl])
        return np.clip(dst, 0, 255).round().astype(np.uint8)

    def _state(self, c):
        """(map_y, visible) inside self.box for closure c in 0..1."""
        y0, y1, x0, x1 = self.box
        ys = np.arange(y0, y1, dtype=np.float32)[:, None]
        map_y = np.broadcast_to(ys, (y1 - y0, x1 - x0)).copy()
        visible = np.ones_like(map_y)
        f = 1 - FLATTEN * c
        for e in self.eyes:
            sel = (e.cols >= x0) & (e.cols < x1)
            cols, k = e.cols[sel], e.k[sel]
            edge, fade = e.edge[sel], e.fade[sel]
            shift = c * (e.target[sel] - edge) * fade
            ci = cols - x0
            # sample the lid layer so its lower edge moves from `edge` to `edge + shift`, squashed by f
            map_y[:, ci] = edge[None, :] - (edge[None, :] + shift[None, :] - ys) / f
            cover_edge = edge + shift - 1.5 * (1 - c) + 2 * c   # closed: hide the last rows of the white too
            inside = e.inside[sel]
            visible[:, ci[inside]] = np.clip(ys - cover_edge[inside][None, :], 0, 1)
        return map_y, visible

    def frame(self, c):
        """BGR uint8 image with the eyes `c` closed (0 = original layers, 1 = closed)."""
        if c <= 0:
            return self.open.copy()
        y0, y1, x0, x1 = self.box
        map_y, visible = self._state(c)
        mask = self.eye_mask[y0:y1, x0:x1]
        visible = 1 - (1 - visible) * mask               # lids only hide pixels inside the eye mask
        map_x = np.broadcast_to(np.arange(x0, x1, dtype=np.float32)[None, :], map_y.shape).copy()
        lid = cv2.remap(self.L["upper_lid"], map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        out = self.open.copy()
        out[y0:y1, x0:x1] = self._compose(self.box, visible, lid)
        return out

    def coverage(self, c):
        """Boolean image: eye pixels hidden by the lid at closure c."""
        out = np.zeros((self.h, self.w), bool)
        if c > 0:
            y0, y1, x0, x1 = self.box
            out[y0:y1, x0:x1] = (self._state(c)[1] < 0.5) & self.eye_mask[y0:y1, x0:x1]
        return out

    def stages(self, n):
        """n frames with closure 0, 1/(n-1), ..., 1."""
        return [self.frame(i / (n - 1)) for i in range(n)]

    def eye_crop(self, margin=0.6):
        """Slice of the image around both eyes (for sheets and close-up animations)."""
        x0 = min(e.x0 for e in self.eyes); x1 = max(e.x1 for e in self.eyes)
        y0 = min(float(e.top.min()) for e in self.eyes); y1 = max(float(e.bot.max()) for e in self.eyes)
        m = int((x1 - x0) * margin * 0.5)
        return np.s_[max(0, int(y0) - m):min(self.h, int(y1) + m), max(0, x0 - m):min(self.w, x1 + m)]

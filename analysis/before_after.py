"""Builds assets/before-after.png on the synthetic example character: the flat picture vs. the six closing stages.
Run: python analysis/before_after.py"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from layer_blink import Rig, example

def compose(before, after, cap_b, cap_a, out, W=1600, pad=30):
    """Two labelled panels (Before / After) with a wrapped caption under each, dark background."""
    pw = (W - 3 * pad) // 2
    f = lambda s: ImageFont.load_default(s)
    def wrap(t, font):
        lines, cur = [], ""
        for w in t.split():
            if font.getlength((cur + " " + w).strip()) > pw: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        return "\n".join(lines + [cur])
    ims = []
    for im in (before, after):
        im = im.convert("RGB"); ims.append(im.resize((pw, round(im.height * pw / im.width)), Image.Resampling.LANCZOS))
    ph = max(i.height for i in ims)
    caps = [wrap(c, f(22)) for c in (cap_b, cap_a)]
    ch = max(c.count("\n") + 1 for c in caps) * 30
    can = Image.new("RGB", (W, pad + 56 + ph + 18 + ch + pad), (28, 30, 34)); d = ImageDraw.Draw(can)
    for i, (im, label, cap) in enumerate(zip(ims, ("Before", "After"), caps)):
        x = pad + i * (pw + pad)
        d.text((x, pad), label, font=f(34), fill=(240, 240, 240))
        can.paste(im, (x, pad + 56))
        d.multiline_text((x, pad + 56 + ph + 18), cap, font=f(22), fill=(175, 180, 190), spacing=6)
    can.save(out)


rig = Rig(example.build(1024))
sl = rig.eye_crop()
stages = [s[sl] for s in rig.stages(6)]
h, w = stages[0].shape[:2]
sheet = np.vstack([np.hstack(stages[:3]), np.hstack(stages[3:])])
compose(Image.fromarray(stages[0]), Image.fromarray(sheet),
        "The flat character picture, eyes open: the only frame you have before splitting it into layers.",
        "The same eyes after layer_blink: six closing stages (open to closed, 0 to 100 percent) from the layered example, ready to play as a blink.",
        ROOT / "assets" / "before-after.png")

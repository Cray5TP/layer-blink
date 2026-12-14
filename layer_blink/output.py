"""Writers: stage PNGs, contact sheet, GIF / MP4 / PNG sequence of a blink track."""
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from .core import write_png


def contact_sheet(rig, stages, scale=1.0, label=True):
    """One row of eye close-ups, one cell per stage, with the closure value written on each."""
    sl = rig.eye_crop()
    cells = []
    for i, im in enumerate(stages):
        cell = cv2.resize(im[sl], None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LANCZOS4)
        if label:
            cv2.putText(cell, f"{i / (len(stages) - 1):.2f}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (40, 40, 40), 2, cv2.LINE_AA)
        cells.append(cell)
    return np.hstack(cells)


def to_stage_indices(track, n_stages):
    return np.rint(np.asarray(track) * (n_stages - 1)).astype(int)


def _frames(stages, track, crop):
    idx = to_stage_indices(track, len(stages))
    return [stages[i][crop] if crop is not None else stages[i] for i in idx]


def write_gif(path, stages, track, fps, crop=None, width=None):
    frames = _frames(stages, track, crop)
    imgs = []
    for f in frames:
        if width and f.shape[1] > width:
            f = cv2.resize(f, (width, round(f.shape[0] * width / f.shape[1])), interpolation=cv2.INTER_AREA)
        imgs.append(Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))
    # GIF delays are in 1/100 s, so use an fps that divides 100 (25 -> 40 ms)
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=round(1000 / fps), loop=0, optimize=True)


def write_mp4(path, stages, track, fps, crop=None):
    ff = shutil.which("ffmpeg")
    if not ff:
        return False
    frames = _frames(stages, track, crop)
    h, w = frames[0].shape[:2]
    h, w = h // 2 * 2, w // 2 * 2                      # yuv420p needs even sizes
    p = subprocess.Popen([ff, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.ascontiguousarray(f[:h, :w]).tobytes())
    p.stdin.close()
    return p.wait() == 0


def write_sequence(folder, stages, track, crop=None):
    Path(folder).mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(_frames(stages, track, crop)):
        write_png(Path(folder) / f"frame_{i:05d}.png", f)

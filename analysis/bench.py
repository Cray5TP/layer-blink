"""Measure stage time, lid leakage and timing on the synthetic example. Writes analysis/results.json.

    python analysis/bench.py [size]
"""
import json
import platform
import statistics as st
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from layer_blink import Rig, blink_curve, closure_track, example, output  # noqa: E402

SIZE = int(sys.argv[1]) if len(sys.argv) > 1 else 1024
N, FPS, SECONDS, SEED = 6, 25, 8, 3


def med(fn, n):
    ts = []
    for _ in range(n):
        t = time.perf_counter(); fn(); ts.append(time.perf_counter() - t)
    return st.median(ts) * 1000


def main():
    layers = example.build(SIZE)
    res = {"size": SIZE, "stages": N, "python": platform.python_version(), "numpy": np.__version__, "opencv": cv2.__version__,
           "machine": platform.processor() or platform.machine(), "os": platform.platform()}
    res["rig_build_ms"] = round(med(lambda: Rig(layers), 5), 1)
    rig = Rig(layers)
    res["eye_box_px"] = [rig.box[3] - rig.box[2], rig.box[1] - rig.box[0]]
    rig.frame(0.5)  # warm-up
    res["stage_ms_per_frame"] = {f"{i / (N - 1):.1f}": round(med(lambda c=i / (N - 1): rig.frame(c), 30), 2) for i in range(1, N)}
    res["stage_ms_median"] = round(st.median(res["stage_ms_per_frame"].values()), 2)
    res["all_stages_ms"] = round(med(lambda: rig.stages(N), 10), 1)

    # lid leakage: pixels that differ from the open frame outside (eye mask + lid line footprint, grown by 2% of the width)
    allowed = rig.eye_mask | (layers["upper_lid"][..., 3] > 0)
    r = max(3, SIZE // 50)
    allowed = cv2.dilate(allowed.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0
    leak, cover_out, cover = [], [], []
    for i in range(N):
        c = i / (N - 1)
        changed = (rig.frame(c).astype(int) != rig.open.astype(int)).any(2)
        leak.append(int((changed & ~allowed).sum()))
        cov = rig.coverage(c)
        cover_out.append(int((cov & ~rig.eye_mask).sum()))
        cover.append(int(cov.sum()))
    res.update(changed_pixels_outside_region=leak, covered_pixels_outside_eye_mask=cover_out, covered_pixels=cover,
               eye_mask_pixels=int(rig.eye_mask.sum()), allowed_region_pixels=int(allowed.sum()))

    curve = blink_curve(FPS)
    track, starts = closure_track(FPS * SECONDS, FPS, SEED)
    res["timing"] = {"close_ms": 70, "hold_ms": 30, "open_ms": 150, "fps": FPS, "blink_frames": len(curve),
                     "blink_ms_after_frame_rounding": round(len(curve) * 1000 / FPS), "curve": [round(float(v), 3) for v in curve],
                     "seed": SEED, "blink_starts_frames": starts, "clip_seconds": SECONDS}
    stages = rig.stages(N)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "b.gif"
        t = time.perf_counter()
        output.write_gif(p, stages, track, FPS, rig.eye_crop(), 480)
        res["gif"] = {"encode_ms": round((time.perf_counter() - t) * 1000), "kb": p.stat().st_size // 1024, "frames": len(track), "width": 480}
    # whole CLI run (python start-up, load, 6 stages, sheet, 8 s GIF), as a user would run it
    with tempfile.TemporaryDirectory() as d:
        root = Path(__file__).resolve().parents[1]
        example.write_example(Path(d) / "layers", SIZE)
        t = time.perf_counter()
        subprocess.run([sys.executable, "-m", "layer_blink", "blink", str(Path(d) / "layers"), str(Path(d) / "out"), "--crop", "eyes"],
                       cwd=root, check=True, capture_output=True)
        res["cli_wall_s"] = round(time.perf_counter() - t, 2)
    out = Path(__file__).with_name("results.json")
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "timing"}, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()

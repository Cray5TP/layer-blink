"""Command line: `python -m layer_blink example DIR` and `python -m layer_blink blink LAYERS OUT`."""
import argparse
import sys
import time
from pathlib import Path

from . import example, output
from .core import Rig, load_layers, write_png
from .timing import closure_track


def main(argv=None):
    ap = argparse.ArgumentParser(prog="layer-blink", description="Eye-blink stages and a blink animation from layer PNGs.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    ex = sub.add_parser("example", help="write the synthetic example character as layer PNGs")
    ex.add_argument("folder")
    ex.add_argument("--size", type=int, default=1024)
    bl = sub.add_parser("blink", help="make stages, contact sheet and blink animation")
    bl.add_argument("layers", help="folder with layer PNGs (see README for names)")
    bl.add_argument("out")
    bl.add_argument("--map", help="JSON file mapping layer keys to file names (default: LAYERS/layers.json if present)")
    bl.add_argument("--stages", type=int, default=6, help="number of closing stages incl. open and closed (default 6)")
    bl.add_argument("--fps", type=int, default=25)
    bl.add_argument("--duration", type=float, default=8.0, help="animation length in seconds")
    bl.add_argument("--seed", type=int, default=3)
    bl.add_argument("--gap-min", type=float, default=2.5, help="shortest pause between blinks, seconds")
    bl.add_argument("--gap-max", type=float, default=5.0, help="longest pause between blinks, seconds")
    bl.add_argument("--close-ms", type=float, default=70)
    bl.add_argument("--hold-ms", type=float, default=30)
    bl.add_argument("--open-ms", type=float, default=150)
    bl.add_argument("--crop", choices=("full", "eyes"), default="full", help="crop the animation to the eyes")
    bl.add_argument("--gif-width", type=int, default=480)
    bl.add_argument("--mp4", action="store_true", help="also write blink.mp4 (needs ffmpeg on PATH)")
    bl.add_argument("--frames", action="store_true", help="also write a PNG sequence to OUT/frames")
    a = ap.parse_args(argv)

    if a.cmd == "example":
        example.write_example(a.folder, a.size)
        print(f"wrote example layers to {a.folder}")
        return 0
    if a.stages < 2:
        ap.error("--stages must be >= 2")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    rig = Rig(load_layers(a.layers, a.map))
    print(f"{len(rig.eyes)} eye(s) found in {rig.w}x{rig.h} layers")
    stages = rig.stages(a.stages)
    for i, im in enumerate(stages):
        write_png(out / f"stage_{i:02d}.png", im)
    write_png(out / "contact_sheet.png", output.contact_sheet(rig, stages))
    n = round(a.duration * a.fps)
    track, starts = closure_track(n, a.fps, a.seed, gap_s=(a.gap_min, a.gap_max), close_ms=a.close_ms, hold_ms=a.hold_ms, open_ms=a.open_ms)
    crop = rig.eye_crop() if a.crop == "eyes" else None
    output.write_gif(out / "blink.gif", stages, track, a.fps, crop, a.gif_width)
    if a.mp4 and not output.write_mp4(out / "blink.mp4", stages, track, a.fps, crop):
        print("mp4 skipped (ffmpeg not found or failed)")
    if a.frames:
        output.write_sequence(out / "frames", stages, track, crop)
    print(f"{a.stages} stages, {len(starts)} blinks in {n} frames ({a.duration:g} s at {a.fps} fps, seed {a.seed}) -> {out}  [{time.perf_counter() - t0:.2f} s]")
    return 0


if __name__ == "__main__":
    sys.exit(main())

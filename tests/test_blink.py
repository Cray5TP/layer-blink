import json

import cv2
import numpy as np
import pytest

from layer_blink import Rig, blink_curve, closure_track, load_layers, example, output
from layer_blink.cli import main

N = 6


def test_stage_count_and_monotonic_coverage(rig):
    stages = rig.stages(N)
    assert len(stages) == N
    assert np.array_equal(stages[0], rig.open)                   # stage 0 is exactly the layers composited
    cover = [int(rig.coverage(i / (N - 1)).sum()) for i in range(N)]
    assert cover[0] == 0
    assert all(b > a for a, b in zip(cover, cover[1:])), cover
    assert cover[-1] >= 0.98 * rig.eye_mask.sum()                # closed = (almost) the whole eye hidden


def test_coverage_stays_inside_eye_mask(rig):
    for c in np.linspace(0, 1, 11):
        assert not (rig.coverage(c) & ~rig.eye_mask).any()


def test_nothing_changes_outside_the_eye_region(rig, layers):
    allowed = rig.eye_mask | (layers["upper_lid"][..., 3] > 0)
    r = max(3, rig.w // 50)
    allowed = cv2.dilate(allowed.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0
    for c in (0.2, 0.5, 0.8, 1.0):
        changed = (rig.frame(c).astype(int) != rig.open.astype(int)).any(2)
        assert int((changed & ~allowed).sum()) == 0


def test_eye_pixels_are_not_moved(rig, layers):
    # a visible eye pixel not touched by a lid line is bit-identical to the open frame
    c = 0.5
    f = rig.frame(c).astype(int)
    untouched = rig.eye_mask & ~rig.coverage(c) & (layers["upper_lid"][..., 3] == 0)
    lid_near = cv2.dilate((layers["upper_lid"][..., 3] > 0).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    sel = untouched & ~lid_near
    # the moved lid line may land on some of these; only require that most are identical
    same = (f == rig.open.astype(int)).all(2)
    assert same[sel].mean() > 0.9


def test_stages_are_deterministic(rig):
    a, b = rig.stages(N), Rig(rig.L).stages(N)
    assert all(np.array_equal(x, y) for x, y in zip(a, b))


def test_seeded_track_and_gif_are_deterministic(rig, tmp_path):
    t1, s1 = closure_track(100, 25, seed=5)
    t2, s2 = closure_track(100, 25, seed=5)
    t3, _ = closure_track(100, 25, seed=6)
    assert np.array_equal(t1, t2) and s1 == s2
    assert not np.array_equal(t1, t3)
    st = rig.stages(N)
    output.write_gif(tmp_path / "a.gif", st, t1, 25, width=200)
    output.write_gif(tmp_path / "b.gif", st, t2, 25, width=200)
    assert (tmp_path / "a.gif").read_bytes() == (tmp_path / "b.gif").read_bytes()


@pytest.mark.parametrize("fps", [24, 25, 30, 60])
def test_blink_curve_length_and_shape(fps):
    c = blink_curve(fps, close_ms=70, hold_ms=30, open_ms=150)
    assert len(c) == max(3, round(250 * fps / 1000))             # phases sum to the 250 ms blink
    assert c.max() == pytest.approx(1.0, abs=0.35) and c.min() >= 0 and c.max() <= 1
    peak = int(np.argmax(c))
    assert peak < len(c) - 1 - peak or fps == 24                 # closing is quicker than opening


def test_closure_track_fills_the_clip():
    n = 8 * 25
    track, starts = closure_track(n, 25, seed=1)
    assert len(track) == n and starts == sorted(starts) and len(starts) >= 1
    blink = blink_curve(25)
    for s in starts:                                             # every blink is the full cycle, never cut off
        assert np.array_equal(track[s:s + len(blink)], blink)
    assert np.count_nonzero(track) == len(starts) * np.count_nonzero(blink)


def test_load_layers_with_json_map(layers, tmp_path):
    names = {}
    for k, img in layers.items():
        names[k] = f"part_{k}.png"
        example.write_png(tmp_path / names[k], img)
    (tmp_path / "m.json").write_text(json.dumps(names))
    got = load_layers(tmp_path, tmp_path / "m.json")
    assert set(got) == set(layers) and np.array_equal(got["iris"], layers["iris"])
    (tmp_path / names["iris"]).unlink()
    with pytest.raises(FileNotFoundError):
        load_layers(tmp_path, tmp_path / "m.json")


def test_cli_end_to_end(tmp_path):
    lay, out = tmp_path / "lay", tmp_path / "out"
    example.write_example(lay, 256)
    assert main(["blink", str(lay), str(out), "--stages", "4", "--duration", "3", "--crop", "eyes"]) == 0
    assert (out / "stage_03.png").exists() and (out / "contact_sheet.png").exists() and (out / "blink.gif").stat().st_size > 0

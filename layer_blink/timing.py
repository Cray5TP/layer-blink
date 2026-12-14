"""Blink timing: one blink curve (quick close, short hold, slower open) and a seeded schedule of blinks."""
import numpy as np


def smoothstep(p):
    p = np.clip(p, 0.0, 1.0)
    return p * p * (3 - 2 * p)


def blink_curve(fps=25, close_ms=70, hold_ms=30, open_ms=150):
    """Closure per frame for ONE blink (0 = open, 1 = closed).

    The blink is `round(total_ms * fps / 1000)` frames long (at least 3); the curve is sampled at the
    centre of each frame, so the phase lengths are rescaled to that frame count.
    """
    total = close_ms + hold_ms + open_ms
    n = max(3, round(total * fps / 1000))
    t = (np.arange(n) + 0.5) / n * total
    closing = smoothstep(t / close_ms)
    opening = 1 - smoothstep((t - close_ms - hold_ms) / open_ms)
    return np.where(t < close_ms + hold_ms, closing, opening)


def closure_track(n_frames, fps=25, seed=0, first_s=(0.8, 1.6), gap_s=(2.5, 5.0), double_p=0.15, **curve_kw):
    """Closure value for every frame of a clip, with random gaps between blinks (same seed = same clip).

    Returns (track, starts): `starts` are the first frames of each blink. A double blink is two
    blinks two frames apart; it happens with probability `double_p`.
    """
    rng = np.random.default_rng(seed)
    blink = blink_curve(fps, **curve_kw)
    track = np.zeros(n_frames)
    starts = []
    t = int(fps * rng.uniform(*first_s))
    while t + len(blink) <= n_frames:
        starts.append(t)
        track[t:t + len(blink)] = blink
        end = t + len(blink)
        if rng.random() < double_p and end + 2 + len(blink) <= n_frames:
            starts.append(end + 2)
            track[end + 2:end + 2 + len(blink)] = blink
            end += 2 + len(blink)
        t = end + int(fps * rng.uniform(*gap_s))
    return track, starts

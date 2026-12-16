<p align="center"><img src="assets/hero.png" alt="Natural blinks from layer PNGs. 77 ms per closing stage at 1024x1024, measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-13_passing-00a888?style=flat-square" alt="13 tests passing">
  <img src="https://img.shields.io/badge/measured-77_ms_per_stage-e76624?style=flat-square" alt="77 ms per stage">
</p>

<h1 align="center">👁️ 6 blink stages in 0.36 s,<br>0 pixels changed outside the eye region.</h1>

<h3 align="center">Give it a character split into layer PNGs; get closing stages, a seeded blink animation and a contact sheet.<br>Measured on a synthetic 1024×1024 character, not estimated.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⚡ 77 ms</h2><b>per closing stage</b><br><sub>median of 30 renders, 1024×1024, 5 stages 68 to 79 ms</sub></td>
<td align="center" width="33%"><h2>🎯 0 px</h2><b>changed outside the eye region</b><br><sub>6 stages, region = eye mask + lid line, grown 2%</sub></td>
<td align="center" width="33%"><h2>⏱️ 6 frames</h2><b>one blink at 25 fps</b><br><sub>close 70 ms, hold 30 ms, open 150 ms (my parameters)</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Six closing stages of the example character, with hidden eye pixels per stage" width="100%"></p>

<p align="center"><img src="assets/blink.gif" alt="Eye close-up blinking with random gaps" width="62%"></p>

## 🙋 New here?

When a character blinks in a game, a chat avatar or a video, someone has to draw the eyes at every stage between open and closed. `layer-blink` does that for you: you give it the character as separate image layers (skin, eye white, iris, upper lid), and it draws the eye closing step by step. It is for people who make avatars, visual novels, VTuber-style characters or short animations and want a natural blink without redrawing by hand. The headline number "0 pixels changed outside the eye region" means the rest of the face stays exactly as you drew it, like a sticker that is only peeled off over the eyes. "77 ms per stage" means one closing picture takes about a twelfth of a second to make.

### 📖 Words used here

- **Layer PNG**: a picture file where one part of the character (for example only the iris) sits on its own, so parts can be moved or hidden separately.
- **RGBA / alpha**: the colour of each pixel plus how see-through it is. Here the alpha of the eye-white layer tells the tool where the eye is.
- **Mask**: a shape that says "only work inside here". The eye mask is the eye-shaped area.
- **Closing stage / closure**: one picture of the eye partly closed. Closure 0 is fully open, 1 is fully closed.
- **Contact sheet**: one overview image that puts all the stages side by side so you can check them at a glance.
- **Seed**: a number that fixes the "random" choices. The same seed gives the same blink timing every time.
- **fps (frames per second)**: how many pictures are shown each second in an animation.
- **ms (millisecond)**: one thousandth of a second.
- **Median**: the middle value when you sort all measurements; it is not thrown off by one slow run.
- **GIF / MP4 / PNG sequence**: three ways to save an animation: a looping picture, a video file, or a folder of numbered pictures.
- **ffmpeg**: a free program that makes video files; only needed for MP4 output.
- **Live2D-style swap / sprite sheet**: two common ways games show animation by switching between pre-made pictures.
- **Smoothstep**: a curve that starts and ends gently, so the lid does not move in a robotic straight line.
- **Test (pytest)**: a small automatic check that the code still behaves as promised.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the flat example character with eyes open, the only frame you have before splitting into layers. Right: the same eyes as the six closing stages `layer-blink` renders from the layers. Made with `python analysis/before_after.py`.

## 🤔 Why

Sliding or squashing a flat drawing of a face to close the eyes distorts it. With the character split into layers, the rule is simple: the **lower lid stays put, the upper lid line comes down, and the eye white and iris are only hidden, never moved**. `layer-blink` does exactly that and writes the stages you need for a Live2D-style swap or a sprite sheet. The demo character is drawn in code, so everything here is reproducible without any art files.

| You get | File | How |
|---|---|---|
| N closing stages (open → closed) | `stage_00.png` … | `--stages 6` |
| Contact sheet of eye close-ups with the closure value | `contact_sheet.png` | always |
| Blink animation: quick close, short hold, slower open, random gaps from a seed | `blink.gif` | `--seed 3 --fps 25 --duration 8` |
| Same animation as video / PNG sequence | `blink.mp4`, `frames/` | `--mp4` (needs ffmpeg), `--frames` |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="python -m layer_blink example, blink, ls and pytest with real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/layer-blink
cd layer-blink
pip install -r requirements.txt          # numpy, opencv-python-headless, Pillow
python -m layer_blink example layers     # the synthetic demo character as layer PNGs
python -m layer_blink blink layers out   # stages, contact sheet, blink.gif in ./out
```

### Your own layers

All layers are RGBA PNGs of the **same size**. Default file names (or map them with `layers.json` next to the PNGs, or `--map file.json`):

| Key | Needed | What it is |
|---|:-:|---|
| `skin` | yes | face with skin **filled in under the eyes** (this is what shows when the lid closes) |
| `eye_white` | yes | one blob per eye; its alpha is the eye mask |
| `iris` | yes | iris, pupil, highlights; should be clipped to the eye white |
| `upper_lid` | yes | lash line / lid crease; the layer that moves down |
| `lower_lid` | no | lower lash line, stays fixed |
| `brow`, `hair_front` | no | drawn on top, never touched |
| `hair_back`, `background` | no | drawn below the skin |

```json
{ "skin": "face.png", "eye_white": "sclera.png", "iris": "pupil.png", "upper_lid": "lashes_top.png" }
```

```python
from layer_blink import Rig, load_layers, closure_track
rig = Rig(load_layers("layers"))
stages = rig.stages(6)            # list of BGR uint8 images, closure 0, 0.2, ... 1.0
track, starts = closure_track(200, fps=25, seed=3)   # closure per frame
```

## 📊 Results

Everything below was run on one PC (AMD Ryzen 9 7950X3D, Python 3.12.8, numpy 2.4.6, OpenCV 5.1.0, Windows 11) with `python analysis/bench.py` on 2026-12-14; raw numbers are in [`analysis/results.json`](analysis/results.json). The character is synthetic and 1024×1024.

<table><tr>
<td width="50%"><img src="assets/fig1.png" alt="Fig. 1 render time per stage"><br><sub><b>Fig. 1</b> Time per stage: 68 to 79 ms, median 77 ms. Only the eye box (599×308 px) is repainted.</sub></td>
<td width="50%"><img src="assets/fig2.png" alt="Fig. 2 lid coverage"><br><sub><b>Fig. 2</b> The lid hides 0 → 29,811 of 29,815 eye-mask pixels, 0 outside the mask.</sub></td>
</tr><tr>
<td><img src="assets/fig3.png" alt="Fig. 3 one blink"><br><sub><b>Fig. 3</b> One blink at 25 fps is 6 frames: 2 closing, 1 closed, 3 opening.</sub></td>
<td><img src="assets/fig4.png" alt="Fig. 4 seeded clip"><br><sub><b>Fig. 4</b> Seed 3 gives blinks at 0.84 s and 5.56 s; the same seed repeats exactly.</sub></td>
</tr></table>

Other numbers from the same run: building the rig takes 394 ms; all 6 stages together 355 ms (a first run gave 546 ms, so expect noise); the whole CLI run (start-up, 6 stages, sheet, 8 s eye-crop GIF at 480 px) took 6.2 s wall time, of which the GIF encode was 2.5 s. The blink timing (70/30/150 ms) is a choice, not a measurement of people.

**How to read the numbers.** Time per stage: lower is better; under about 100 ms means it feels instant, and the run-to-run noise here is about ±10 ms, so differences of a few ms mean nothing. Pixels changed outside the eye region: the good value is exactly 0; any larger number would mean the face is being smeared. Hidden eye-mask pixels (Fig. 2): should rise smoothly from 0 to nearly all of them (29,811 of 29,815); a jump or a value that stays low would mean the eye does not fully close.

## ⚙️ How it works

1. **Find the eyes.** Connected blobs in the `eye_white` alpha; per column, the top and bottom edge of each blob, smoothed.
2. **Hide, don't move.** For closure `c`, the eye white and iris are hidden above a line that goes from the lash line down to the lower lid line, only where the eye mask is. Skin shows through.
3. **Lower the lid.** The `upper_lid` layer is resampled per column so its lower edge slides to the lower lid line, and it flattens to half thickness. The wing past the eye corners fades out.
4. **Repaint only a box** around the eyes; everything else is the untouched composite.
5. **Timing.** `blink_curve` samples smoothstep close (70 ms), hold (30 ms) and open (150 ms) at the frame centres. `closure_track` places blinks with random gaps (seeded, 15% double blinks). Each frame uses the nearest of the N pre-rendered stages.

## 🛠️ Options

`python -m layer_blink blink LAYERS OUT --help`: `--stages`, `--fps` (use a value that divides 100 for exact GIF timing), `--duration`, `--seed`, `--close-ms --hold-ms --open-ms`, `--gap-min --gap-max`, `--crop eyes`, `--gif-width`, `--mp4`, `--frames`, `--map`.

```sh
python -m pytest -q           # 13 tests, offline, ~5 s
python analysis/bench.py      # regenerate analysis/results.json
python assets/src/make_assets.py && python assets/src/render.py && python assets/src/gif.py   # README images (needs playwright)
```

## ⚠️ Limits

- **Only tested on the synthetic character.** I did not try art from a real layer-separation tool, so expect to fix layers (skin must be filled under the eyes, iris clipped to the eye white).
- The lid moves straight down per column. Strongly tilted or heavily curved eyes will look stiffer than hand-drawn frames; the lash wing shows small kinks at stage 0.6 to 0.8 in the demo.
- Stages are discrete: the animation snaps to the nearest of N stages (no in-between blending). More stages cost more render time, not quality loss.
- "0 px outside the region" is true by construction (only a box is repainted) and checked by a test; the region itself is generous (2% of width around the eye mask and lid line).
- Speed is plain NumPy/OpenCV on one CPU; one machine, one run set, noise is about ±10 ms per stage.
- Blink timing values are my own defaults. I do not cite a study for them.

## ⭐ If this helped

A star helps others find it. Issues with your layer setups are welcome.

## 📄 License

[MIT](LICENSE) © Cray5TP. The example character is drawn by the code in `layer_blink/example.py`; there is no third-party art in the repo. The README images load Inter and JetBrains Mono from Google Fonts at render time only.

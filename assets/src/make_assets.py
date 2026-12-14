"""Writes the stage crops (img/) and data.js (from analysis/results.json) that the HTML figures read. Run before render.py."""
import json
import sys
from pathlib import Path

import cv2

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from layer_blink import Rig, example  # noqa: E402

res = json.loads((ROOT / "analysis" / "results.json").read_text())
rig = Rig(example.build(res["size"]))
st = rig.stages(res["stages"])
(HERE / "img").mkdir(exist_ok=True)
s = res["size"]
face = np_slice = (slice(int(.13 * s), int(.87 * s)), slice(int(.13 * s), int(.87 * s)))
for i, im in enumerate(st):
    cv2.imwrite(str(HERE / "img" / f"eye{i}.png"), im[rig.eye_crop()])
cv2.imwrite(str(HERE / "img" / "face_open.png"), cv2.resize(st[0][face], (520, 520), interpolation=cv2.INTER_AREA))
cv2.imwrite(str(HERE / "img" / "face_closed.png"), cv2.resize(st[-1][face], (520, 520), interpolation=cv2.INTER_AREA))
(HERE / "data.js").write_text("window.DATA=" + json.dumps(res) + ";", encoding="utf-8")
print("ok", len(st), "stages")

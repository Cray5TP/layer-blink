<p align="center"><img src="assets/hero.ko.png" alt="레이어 PNG로 만드는 자연스러운 눈 깜박임. 1024x1024에서 단계당 77 ms, 실측." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-13_passing-00a888?style=flat-square" alt="테스트 13개 통과">
  <img src="https://img.shields.io/badge/measured-77_ms_per_stage-e76624?style=flat-square" alt="단계당 77 ms">
</p>

<h1 align="center">👁️ 눈 감김 6단계가 0.36초,<br>눈 영역 밖에서 바뀐 픽셀은 0개.</h1>

<h3 align="center">레이어 PNG로 나눈 캐릭터를 넣으면 눈 감김 단계, 시드로 고정되는 깜박임 애니메이션, 확인용 모음 그림이 나와요.<br>가상 캐릭터(1024×1024)로 실제로 재서 나온 숫자예요. 추정이 아니에요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⚡ 77 ms</h2><b>감김 한 단계</b><br><sub>30번 렌더의 중앙값, 1024×1024, 5단계 68~79 ms</sub></td>
<td align="center" width="33%"><h2>🎯 0 px</h2><b>눈 영역 밖에서 바뀐 픽셀</b><br><sub>6단계, 영역 = 눈 마스크 + 눈꺼풀 선, 폭의 2%만큼 넓힘</sub></td>
<td align="center" width="33%"><h2>⏱️ 6프레임</h2><b>25fps에서 한 번 깜박임</b><br><sub>감기 70 ms, 유지 30 ms, 뜨기 150 ms (제가 정한 값)</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="예시 캐릭터의 눈 감김 6단계와 단계별로 가려진 눈 픽셀 수" width="100%"></p>

<p align="center"><img src="assets/blink.gif" alt="랜덤 간격으로 깜박이는 눈 클로즈업" width="62%"></p>

## 🙋 처음이라면

게임, 채팅 아바타, 영상에서 캐릭터가 눈을 깜박이려면 눈을 뜬 모습과 감은 모습 사이의 그림을 단계마다 그려야 해요. `layer-blink`가 그 일을 대신해요. 캐릭터를 피부, 흰자, 눈동자, 위 눈꺼풀처럼 따로 나뉜 이미지 레이어로 넣으면, 눈이 감기는 과정을 한 단계씩 그려 줘요. 아바타, 비주얼 노벨, 버튜버 같은 캐릭터, 짧은 애니메이션을 만들면서 손으로 다시 그리지 않고 자연스러운 깜박임을 얻고 싶은 사람에게 맞아요. 대표 숫자 "눈 영역 밖에서 바뀐 픽셀 0개"는 눈 말고는 얼굴이 그린 그대로라는 뜻이에요. 눈 위에서만 스티커를 떼었다 붙이는 것과 비슷해요. "단계당 77 ms"는 감긴 그림 한 장을 만드는 데 약 12분의 1초가 걸린다는 뜻이에요.

### 📖 용어 풀이

- **레이어 PNG**: 캐릭터의 한 부분(예: 눈동자만)이 따로 들어 있는 그림 파일이에요. 부분마다 따로 움직이거나 가릴 수 있어요.
- **RGBA / 알파**: 픽셀마다 색과 투명한 정도를 함께 담은 거예요. 여기서는 흰자 레이어의 알파가 눈의 위치를 알려 줘요.
- **마스크**: "여기 안에서만 작업해요"라고 정해 주는 모양이에요. 눈 마스크는 눈 모양의 영역이에요.
- **감김 단계 / 감김 값**: 눈이 반쯤 감긴 그림 한 장이에요. 감김 값 0은 완전히 뜬 눈, 1은 완전히 감은 눈이에요.
- **모음 그림(contact sheet)**: 모든 단계를 한 장에 나란히 놓아서 한눈에 확인하는 그림이에요.
- **시드(seed)**: "무작위" 선택을 고정하는 숫자예요. 시드가 같으면 깜박이는 타이밍도 매번 똑같아요.
- **fps(초당 프레임 수)**: 애니메이션에서 1초에 보여 주는 그림 수예요.
- **ms(밀리초)**: 1000분의 1초예요.
- **중앙값**: 측정값을 크기순으로 세웠을 때 가운데 값이에요. 한 번 느렸던 실행에 흔들리지 않아요.
- **GIF / MP4 / PNG 시퀀스**: 애니메이션을 저장하는 세 가지 방법이에요. 반복 재생되는 그림, 영상 파일, 번호 붙은 그림 폴더예요.
- **ffmpeg**: 영상 파일을 만들어 주는 무료 프로그램이에요. MP4로 저장할 때만 필요해요.
- **Live2D 방식 교체 / 스프라이트 시트**: 미리 만든 그림을 번갈아 보여 주어 움직임을 만드는, 게임에서 흔한 두 방법이에요.
- **스무스스텝(smoothstep)**: 천천히 시작하고 천천히 끝나는 곡선이에요. 눈꺼풀이 로봇처럼 일직선으로 움직이지 않게 해 줘요.
- **테스트(pytest)**: 코드가 약속대로 동작하는지 자동으로 확인하는 작은 검사예요.

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="Before and after" width="100%"></p>

왼쪽은 레이어로 나누기 전의 평면 예제 캐릭터, 눈을 뜬 한 장뿐이에요. 오른쪽은 같은 눈을 `layer-blink`가 레이어로 그려 낸 6단계 감기 과정이에요. `python analysis/before_after.py`로 만들었어요.

## 🤔 왜 만들었나요

한 장짜리 얼굴 그림을 밀거나 눌러서 눈을 감기면 그림이 일그러져요. 캐릭터를 레이어로 나눠 두면 규칙은 간단해요. **아래 눈꺼풀은 그대로 두고, 위 눈꺼풀 선만 내려오고, 흰자와 눈동자는 옮기지 않고 가리기만** 해요. `layer-blink`는 이 규칙대로 눈 감김 단계를 만들어 줘서 Live2D 방식의 그림 교체나 스프라이트 시트에 바로 쓸 수 있어요. 데모 캐릭터는 코드로 그려서, 그림 파일 없이도 똑같이 재현돼요.

| 나오는 것 | 파일 | 방법 |
|---|---|---|
| 눈 감김 N단계 (뜸 → 감음) | `stage_00.png` … | `--stages 6` |
| 눈 클로즈업 모음 그림(감김 값 표시) | `contact_sheet.png` | 항상 |
| 깜박임 애니메이션: 빨리 감고, 잠깐 유지하고, 천천히 뜨고, 간격은 시드로 랜덤 | `blink.gif` | `--seed 3 --fps 25 --duration 8` |
| 같은 애니메이션의 영상/PNG 시퀀스 | `blink.mp4`, `frames/` | `--mp4`(ffmpeg 필요), `--frames` |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="python -m layer_blink example, blink, ls, pytest 실제 출력" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/layer-blink
cd layer-blink
pip install -r requirements.txt          # numpy, opencv-python-headless, Pillow
python -m layer_blink example layers     # 가상 데모 캐릭터를 레이어 PNG로 저장
python -m layer_blink blink layers out   # ./out에 단계 그림, 모음 그림, blink.gif
```

### 내 레이어 쓰기

레이어는 모두 **같은 크기**의 RGBA PNG예요. 기본 파일 이름을 쓰거나, PNG 옆의 `layers.json`(또는 `--map 파일.json`)으로 이름을 연결해요.

| 키 | 필수 | 내용 |
|---|:-:|---|
| `skin` | 예 | 눈 자리까지 **피부로 채워진** 얼굴 (눈을 감으면 이게 보여요) |
| `eye_white` | 예 | 눈마다 덩어리 하나, 알파가 눈 마스크 |
| `iris` | 예 | 눈동자·동공·하이라이트, 흰자 안으로 잘려 있어야 해요 |
| `upper_lid` | 예 | 속눈썹 선·쌍꺼풀 선, 내려오는 층 |
| `lower_lid` | 아니오 | 아래 속눈썹, 고정 |
| `brow`, `hair_front` | 아니오 | 맨 위에 그려지고 건드리지 않아요 |
| `hair_back`, `background` | 아니오 | 피부 아래에 그려져요 |

```json
{ "skin": "face.png", "eye_white": "sclera.png", "iris": "pupil.png", "upper_lid": "lashes_top.png" }
```

```python
from layer_blink import Rig, load_layers, closure_track
rig = Rig(load_layers("layers"))
stages = rig.stages(6)            # BGR uint8 이미지 목록, 감김 0, 0.2, ... 1.0
track, starts = closure_track(200, fps=25, seed=3)   # 프레임별 감김 값
```

## 📊 결과

아래는 모두 한 PC(AMD Ryzen 9 7950X3D, Python 3.12.8, numpy 2.4.6, OpenCV 5.1.0, Windows 11)에서 2026-12-14에 `python analysis/bench.py`로 잰 값이에요. 원본 숫자는 [`analysis/results.json`](analysis/results.json)에 있어요. 캐릭터는 가상이고 크기는 1024×1024예요.

<table><tr>
<td width="50%"><img src="assets/fig1.ko.png" alt="그림 1 단계별 렌더 시간"><br><sub><b>그림 1</b> 단계당 68~79 ms, 중앙값 77 ms. 눈 상자(599×308 px)만 다시 그려요.</sub></td>
<td width="50%"><img src="assets/fig2.ko.png" alt="그림 2 눈꺼풀이 가린 픽셀"><br><sub><b>그림 2</b> 눈 마스크 29,815픽셀 중 0 → 29,811픽셀을 가리고, 마스크 밖은 0이에요.</sub></td>
</tr><tr>
<td><img src="assets/fig3.ko.png" alt="그림 3 한 번 깜박임"><br><sub><b>그림 3</b> 25fps에서 한 번 깜박임은 6프레임: 감기 2, 감은 상태 1, 뜨기 3.</sub></td>
<td><img src="assets/fig4.ko.png" alt="그림 4 시드로 만든 클립"><br><sub><b>그림 4</b> 시드 3은 0.84초와 5.56초에 깜박이고, 같은 시드는 똑같이 반복돼요.</sub></td>
</tr></table>

같은 실행의 다른 숫자예요. 리그 만들기 394 ms, 6단계 전체 355 ms(첫 실행은 546 ms였으니 흔들림이 있어요), CLI 전체(시작, 6단계, 모음 그림, 8초 눈 클로즈업 GIF 480 px)는 벽시계로 6.2초이고 그중 GIF 인코딩이 2.5초예요. 깜박임 타이밍(70/30/150 ms)은 사람을 잰 값이 아니라 제가 고른 값이에요.

**숫자 읽는 법.** 단계당 시간은 낮을수록 좋아요. 약 100 ms 아래면 거의 바로 만들어진다고 느끼고, 이 측정의 실행마다 흔들림은 약 ±10 ms라서 몇 ms 차이는 의미가 없어요. 눈 영역 밖에서 바뀐 픽셀은 정확히 0이 좋은 값이에요. 이보다 크면 얼굴이 번졌다는 뜻이에요. 가려진 눈 마스크 픽셀(그림 2)은 0에서 거의 전부(29,811 / 29,815)까지 부드럽게 늘어나야 해요. 갑자기 뛰거나 낮게 머물면 눈이 다 안 감긴다는 뜻이에요.

## ⚙️ 동작 방식

1. **눈 찾기.** `eye_white` 알파의 연결된 덩어리를 찾고, 열마다 위·아래 끝을 구해 매끈하게 만들어요.
2. **옮기지 않고 가리기.** 감김 `c`에서 흰자와 눈동자는 눈 마스크 안에서만, 속눈썹 선에서 아래 눈꺼풀 선까지 내려오는 줄 위쪽이 가려져요. 그 자리에는 피부가 보여요.
3. **눈꺼풀 내리기.** `upper_lid` 층을 열마다 다시 샘플링해서 아래 끝이 아래 눈꺼풀 선으로 내려오고 두께가 절반으로 납작해져요. 눈꼬리 밖은 서서히 사라져요.
4. **눈 둘레 상자만 다시 그려요.** 나머지는 원본 합성 그대로예요.
5. **타이밍.** `blink_curve`가 감기(70 ms)·유지(30 ms)·뜨기(150 ms)를 프레임 가운데 시각에서 smoothstep으로 뽑고, `closure_track`이 시드로 랜덤 간격(두 번 깜박임 15%)에 배치해요. 프레임마다 미리 만든 N단계 중 가장 가까운 것을 써요.

## 🛠️ 옵션

`python -m layer_blink blink LAYERS OUT --help`: `--stages`, `--fps`(GIF 시간이 정확하려면 100의 약수), `--duration`, `--seed`, `--close-ms --hold-ms --open-ms`, `--gap-min --gap-max`, `--crop eyes`, `--gif-width`, `--mp4`, `--frames`, `--map`.

```sh
python -m pytest -q           # 테스트 13개, 오프라인, 약 5초
python analysis/bench.py      # analysis/results.json 다시 만들기
python assets/src/make_assets.py && python assets/src/render.py && python assets/src/gif.py   # README 이미지 (playwright 필요)
```

## ⚠️ 한계

- **가상 캐릭터로만 시험했어요.** 실제 레이어 분리 도구가 만든 그림은 써 보지 않았어요. 눈 아래가 피부로 채워져 있는지, 눈동자가 흰자 안으로 잘려 있는지 직접 손봐야 할 수 있어요.
- 눈꺼풀은 열마다 곧게 내려와요. 많이 기울거나 휜 눈은 손으로 그린 프레임보다 뻣뻣해 보이고, 데모에서도 0.6~0.8 단계에서 속눈썹 꼬리가 조금 꺾여요.
- 단계는 끊어져 있어요. 애니메이션은 가장 가까운 단계로 바뀌고 중간 섞기는 없어요. 단계를 늘리면 렌더 시간만 늘고 품질은 그대로예요.
- "영역 밖 0픽셀"은 구조상(상자 안만 다시 그림) 그렇고 테스트로 확인했어요. 영역 자체는 눈 마스크와 눈꺼풀 선 둘레로 넉넉해요(폭의 2%).
- 속도는 CPU 한 개의 NumPy/OpenCV 값이에요. PC 한 대, 한 번의 측정 묶음이고 단계당 약 ±10 ms 흔들려요.
- 깜박임 타이밍은 제 기본값이에요. 근거 연구를 인용하지 않았어요.

## ⭐ 도움이 됐다면

별을 눌러 주시면 다른 분이 찾기 쉬워져요. 내 레이어 구성으로 써 본 이슈도 환영해요.

## 📄 라이선스

[MIT](LICENSE) © Cray5TP. 예시 캐릭터는 `layer_blink/example.py` 코드가 그려요. 저장소에 외부 그림은 없어요. README 이미지는 렌더할 때만 Google Fonts에서 Inter와 JetBrains Mono를 불러와요.

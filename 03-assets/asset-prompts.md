# 3단계 에셋: 장면별 실사 키프레임 (무료, Draw Things)

영상은 Veo(Google Flow)가 **첫 프레임 이미지(키프레임)**를 받아 움직인다. 그래서 에셋은 "사람 없는 배경"이 아니라
장면마다 영상의 첫 프레임이 될 실사 이미지 한 장이다. 장면과 에셋의 연결은 `01-story/shots.json`의 `assets`가 기준.

## 도구와 설정
- **Draw Things** (무료 Mac 앱, 로컬 실행, 횟수 제한 없음). 이 Mac: M5, RAM 16GB.
- **모델**: 앱 안에서 내려받는다. 실사용으로 `FLUX.1 [schnell]` 또는 SDXL 계열 실사 모델.
  - 나중에 상업적으로 쓸 수 있으니 모델 라이선스를 확인한다 (FLUX.1 [schnell]은 Apache 2.0, FLUX.1 [dev]는 비상업용).
- **크기**: 16:9, 1280×720 (SDXL이면 1344×768로 만들고 나중에 맞춘다).
- **구도 맞추기**: `backgrounds/ref/sNN_layout.png`(프리비즈 스틸)를 **image-to-image** 입력으로 넣고 강도(strength)를 0.65~0.8로 둔다.
  낮으면 박스 질감이 남고, 높으면 구도가 흐트러진다. SDXL이면 ControlNet Depth에 같은 스틸을 넣는 방법도 있다.
- 장면당 4~8장 뽑아 가장 나은 한 장을 `backgrounds/key_sNN.png`로 저장한다. 로컬이라 여기서는 마음껏 뽑아도 된다.
  **크레딧이 드는 곳은 다음 단계(Veo)뿐이니, 키프레임을 여기서 충분히 골라 두는 것이 무료 방식의 핵심이다.**

## 에셋 목록

| id | 내용 | 쓰는 장면 | 저장 위치 |
|---|---|---|---|
| `char_protagonist` | 주인공 묘사 블록 (아래). 모든 3인칭 프롬프트에 그대로 붙인다 | s01, s03, s05 | 이 문서 |
| `key_s01` ~ `key_s08` | 장면별 첫 프레임 실사 이미지 | 각 장면 | `backgrounds/key_sNN.png` |
| `prop_polaroid` | s07 폴라로이드 속 사진 = s03 영상 클립의 한 프레임 (생성하지 않음) | s07 | Claude가 합성 |

- 크리처 없음 (`story.md`: 괴물은 끝까지 보여주지 않는다).
- **s07 순서 주의**: s03 영상을 먼저 만든다 → 그 클립에서 한 프레임을 골라 → Claude가 s07 키프레임의 빈 폴라로이드 자리에 합성한다.

## 공통 블록 (모든 프롬프트 뒤에 붙인다)

```
photorealistic cinematic film still, 35mm film, abandoned Korean public elementary school closed 20 years ago, built in the 1980s,
night, cold blue moonlight, deep shadows, dust in the air, peeling paint, grime, terrazzo floor,
slow-burn horror mood, muted desaturated colors, subtle film grain, no text, no letters, no signage, no numbers
```

SDXL이면 negative prompt:
```
text, letters, watermark, logo, signage, cartoon, illustration, 3d render, cgi, oversaturated, bright daylight, monster, ghost, face close-up
```

## char_protagonist (주인공, 남성 확정)
얼굴은 영상에 거의 나오지 않는다(1인칭 대부분, 3인칭은 멀리·뒷모습·옆모습). 무료 도구는 같은 인물을 여러 장에 똑같이 유지하기 어려우므로,
**같은 문장을 매번 그대로 붙여** 옷과 실루엣을 고정한다. 뒷모습이 가장 중요하다 (s03, 폴라로이드).

```
a Korean man in his mid 30s seen from behind or far away, dark navy padded jacket with hood down, dark grey trousers,
worn black sneakers, short black hair, holding a small flashlight in his right hand, no logos or patterns on the jacket
```

## 장면별 키프레임 프롬프트

각 장면: `ref/sNN_layout.png`를 image-to-image로 넣고, 아래 프롬프트 + 공통 블록.

### key_s01 — 3인칭, 교문과 운동장 (2층 교실 창 안에서 엿봄, 50mm)
```
view from inside a pitch-dark second-floor classroom, looking down through a window at a school playground at night,
dark window frame and wall edges framing the shot, a vertical window mullion, 50mm telephoto,
far away a lone man has just squeezed through the gap of a rusty closed iron school gate, tiny flashlight beam on the dirt ground,
low fence, a few bare trees, small concrete assembly stand, voyeuristic peeking composition,
[char_protagonist]
```

### key_s02 — 1인칭, 1층 현관 (문을 밀고 들어가는 순간, 28mm)
```
first-person eye-level view at the double glass front door of an old school entrance at night, one door half pushed open inward,
through it a dark entrance hall with rows of wooden shoe lockers on the left, a warm flashlight beam falling on the door and floor,
moonlight patches through the front windows, 28mm wide, no hands visible
```

### key_s03 — 3인칭, 1층 긴 복도 (복도 끝 벽 모서리 뒤, 높이 1.2m, 35mm)
```
long straight ground-floor school corridor at night seen from one end at low height, very deep perspective,
windows along the left wall casting stripes of moonlight across the terrazzo floor, wooden sliding classroom doors on the right,
a dark wall corner occluding the right 40 percent of the frame in the foreground, as if someone is hiding behind it,
a man walking away down the corridor, back to camera, about 3 meters away, flashlight pointed ahead, 35mm,
[char_protagonist]
```

### key_s04 — 1인칭, 계단 (발밑 계단에서 시작, 28mm)
```
first-person view looking down at worn concrete school stairs at night, warm flashlight beam on the steps,
non-slip strips on the step edges, above them a landing with a large cross-framed window letting in cold moonlight,
U-shaped stairwell, 28mm, no hands or feet visible
```

### key_s05 — 3인칭, 2층 복도 (맞은편 교실 문 유리창 너머, 28mm)
```
view through the small glass window of a closed classroom door, the near door frame forming black borders on both sides,
across a dark second-floor school corridor, the wooden sliding front door of the classroom opposite with its own small glass window,
a man walking along the corridor in side profile, flashlight beam ahead of him, layered frames, 28mm,
[char_protagonist]
```

### key_s06 — 1인칭, 교실 앞 (들어서며 칠판을 스침, 28mm)
```
first-person view just inside the front door of an abandoned elementary school classroom at night,
a blank dark green chalkboard with no writing, small wooden desks and chairs with metal frames, several knocked over,
tall windows on the left letting in moonlight, a warm flashlight beam crossing the chalkboard, 28mm, no hands visible
```

### key_s07 — 1인칭, 사물함 앞 (상자를 내려다봄, 28mm)
```
first-person top-down view, crouching, at an old rusty tin box on a dusty classroom floor in front of open small metal lockers,
lid closed, lit only by a warm flashlight beam in darkness, 28mm, no hands visible
```
- 뚜껑이 열린 버전도 한 장 만든다 (폴라로이드 합성용):
```
same tin box with the lid open, inside: a folded yellowed letter, a small red toy car, a few blue marbles,
and on top a single blank white polaroid photo frame with an empty pale grey picture area, top-down, warm flashlight beam
```

### key_s08 — 1인칭, 뒷문 (문이 화면 가운데, 아직 열려 있음, 28mm)
```
first-person view from inside a dark classroom toward the rear sliding door on the corridor side,
the door is open and the doorway is pitch black with nothing visible beyond, a warm flashlight beam on the door frame and wooden door,
viewed slightly from the side, the doorway in the center of the frame, 28mm, no hands visible
```

## 확인할 것 (키프레임을 고를 때)
- 글자처럼 보이는 것(칠판 낙서, 팻말, 숫자)이 없는지. 있으면 다시 뽑는다.
- 3인칭 세 장(s01, s03, s05)에서 주인공 옷 색과 실루엣이 같은지. 특히 s03 뒷모습.
- 구도가 `ref` 스틸과 맞는지: 카메라 높이, 가림 프레임(s01 창틀, s03 모서리, s05 문틀) 위치.

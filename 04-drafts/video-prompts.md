# 4단계 영상: 장면별 Veo 프롬프트 (무료, Google Flow 하루 크레딧)

방식: Flow에서 **이미지 → 영상**. 시작 이미지 = `03-assets/backgrounds/key_sNN.png`, 비율 16:9, 소리 켬.
Veo 클립은 8초 단위라 6~7초 장면은 길게 만들고 5단계에서 자른다 (자르기는 Claude가 ffmpeg로).
저장: `04-drafts/sNN_take1.mp4`, 다시 뽑으면 `take2`. 쓸 테이크를 고르면 `shots.json`의 `draft.status`를 `done`으로 바꾼다.

## 하루 크레딧 쓰는 순서
1. **s03 먼저**: 폴라로이드 사진이 이 클립의 한 프레임이다. 고르면 Claude가 s07 키프레임에 합성한다.
2. 3인칭 s01, s05 (주인공 옷·실루엣이 s03과 같아야 한다)
3. 1인칭 s02, s04, s06
4. s07 (합성된 키프레임으로), s08
- 한 장면이 마음에 안 들면, 다시 뽑기 전에 **키프레임부터 다시 고른다** (로컬이라 무료). 프롬프트만 바꿔 크레딧을 쓰는 건 마지막 수단.
- 무료 한도와 정책은 자주 바뀐다. 시작 전에 Flow의 현재 무료 조건을 확인한다.

## 모든 프롬프트 끝에 붙일 문장
```
photorealistic, natural film grain, cold blue moonlight and a single warm flashlight as the only light sources,
quiet slow-burn horror, ambient sound effects only, no music, no dialogue, no voice, no text on screen, no monster, no ghost
```

## 장면별 프롬프트

### s01 — 6초 (8초 생성 → 앞 6초), 3인칭
```
Locked-off telephoto shot from inside a dark second-floor classroom window, barely moving slow push-in toward the glass.
Far below, a lone man in a dark navy padded jacket walks diagonally across the empty school playground toward the building,
his small flashlight beam bobbing on the dirt. Near the end he lifts the flashlight and sweeps it across the building's facade,
stopping just beside this window. He never looks directly at the camera.
Sound: wind, a dog barking far away, gravel footsteps.
```

### s02 — 7초 (8초 → 7초), 1인칭
```
First-person handheld point of view at eye level with subtle natural shake. The glass front door creaks open and the camera steps inside a dark school entrance hall.
The warm flashlight beam slowly sweeps from straight ahead, left across rows of dusty wooden shoe lockers, then right toward a long corridor that fades into darkness, and holds there.
Sound: a door hinge creak, echoing footsteps, dusty silence.
```

### s03 — 8초, 3인칭 (가장 먼저)
```
Static camera at low height hidden behind a dark wall corner that covers the right side of the frame.
A man in a dark navy padded jacket walks away down a long moonlit school corridor, back to the camera, flashlight pointed ahead,
getting smaller with each step. Stripes of moonlight cross the floor from the windows on the left. The camera never moves.
Sound: footsteps fading down the corridor, and once, very quietly, a single camera shutter click near the camera.
```
- 폴라로이드용 프레임: 주인공 뒷모습이 화면 가운데(모서리 왼쪽 틈)에 오는 순간, 대략 4초 지점. 고르면 Claude가 추출한다.

### s04 — 7초 (8초 → 7초), 1인칭
```
First-person point of view climbing old concrete school stairs with a gentle up-and-down step rhythm, flashlight on the steps.
The view rises to a landing window with cold moonlight pouring in. Suddenly from upstairs, the scrape of a chair dragged across the floor:
the camera freezes completely still, then slowly turns around and tilts up toward the dark railing of the upper floor, and holds, barely breathing.
Sound: footsteps on stairs, a chair scraping upstairs, then total silence.
```

### s05 — 8초, 3인칭
```
Very slow push-in, looking through the small glass window of a closed classroom door, the door frame forming black borders on both sides.
Across the dark corridor a man in a dark navy padded jacket walks past in side profile, stops at the classroom door opposite,
slides it open and steps inside. After he disappears, only his flashlight beam moves around inside that classroom, seen through the open doorway.
Sound: a sliding wooden door rumbling open, footsteps moving away.
```

### s06 — 8초, 1인칭
```
First-person handheld point of view entering a dark abandoned classroom. The flashlight briefly grazes a blank green chalkboard,
then slowly sweeps once over knocked-over desks while walking along the aisle to the lockers at the back.
The camera stops in front of the lockers for a moment, then crouches; a small metal locker door is pulled open and an old tin box is drawn out.
Sound: desks scraping, a metal locker door creaking.
```
- 손이 크게 나오면 다시 뽑는다 (스토리: 손은 화면 아래쪽에만 잠깐).

### s07 — 8초, 1인칭 (합성 키프레임 사용)
시작 이미지는 Claude가 만든 `key_s07_composite.png` (열린 상자 + 폴라로이드에 s03 프레임).
```
First-person top-down view of an open tin box on the floor, lit by a flashlight. The camera holds still for a moment,
then very slowly moves closer to the polaroid photo lying on top until the photo fills half of the frame, and stops.
The photo shows a man walking away down a dark corridor, seen from behind. The photo itself does not change.
Sound: a faint metallic creak, then silence and a very low rumbling bass tone.
```
- 확인: 사진 속 이미지가 영상 중에 바뀌거나 흐려지면 다시 뽑는다. 바뀌면 반전이 무너진다.

### s08 — 8초, 1인칭
```
First-person point of view slowly rising from a crouch and turning around toward the rear sliding door of a dark classroom.
The flashlight lands on the open door; the doorway beyond is pitch black, nothing visible. The camera holds perfectly still.
The sliding door slowly closes by itself. The moment it shuts, the flashlight clicks off and the screen goes completely black.
Sound: shallow breathing, a sliding door closing, a flashlight switch click, then complete silence.
```
- 마지막 1초 남짓은 완전한 검은 화면이어야 한다. 부족하면 5단계에서 검은 화면을 이어 붙인다.

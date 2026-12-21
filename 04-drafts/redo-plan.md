# 재촬영 계획 (2026-12-21 작성, 다음 크레딧으로 실행)

1차 합본의 문제: 장면마다 공간·소품·동작이 따로 생성돼 이어지지 않았다 (12→13초 다른 복도, 27→28초 엉뚱한 공간,
s05 문만 열고 들어가지 않음, 앞문 너머로 책상 정면, s06 서양식 사물함과 다른 상자, s07 뚜껑이 열려 있다가 날아감, s08 천천히 닫힘).
고치는 원칙:
- 모든 영상은 Flow에서 **첫 프레임 + 마지막 프레임**을 지정해 만든다. 장면의 시작과 끝을 이미지로 못 박아 앞뒤 장면과 이어지게 한다.
- 공간·소품은 `01-story/story.md`의 "공간과 소품 기준"을 따르고, 참고 이미지는 아래 고른 키프레임과 `03-assets/reference/ref_lockers.png`.
- 장면 하나를 만들 때마다 앞뒤 장면과 붙여 0.5초 간격으로 확인하고 다음으로 넘어간다.
- 크레딧: Veo 3.1 Lite 8초 = 10. 아래 5개 = 50 (계정 하나의 하루치).

| 장면 | 길이 | 첫 프레임 | 마지막 프레임 | 편집에서 할 일 |
|---|---|---|---|---|
| s02 | 6초 | `key_s02_a.png` (신발장) | `key_s02_end_a.png` (s03과 같은 1층 복도 정면) | 마지막 프레임이 s03 첫 컷과 같은 복도인지 확인 |
| s05 | 7초 | `key_s05_b.png` (복도의 남자) | `key_s05_end_b.png` (열린 앞문 너머 교탁·칠판 쪽, 복도 비어 있음) | — |
| s06 | 8초 | `key_s06_a.png` (앞문 안쪽, 칠판) | `key_s06_end_a.png` (뒤쪽 사각 칸 사물함 앞 바닥의 닫힌 상자) | — |
| s07 | 9초 | `key_s07_start_a.png` (닫힌 상자, 위에서) | `key_s07_composite.png` (열린 상자와 폴라로이드) | 앞 7초 영상 + 끝 2초 `05-final/inserts/s07_photo_closeup.mp4` (뒷모습이 또렷한 사진, 아주 느린 줌인) |
| s08 | 9초 | `key_s08_a.png` (열린 뒷문, 문 너머 어둠) | `key_s08_closed_a.png` (같은 구도, 닫힌 문) | 정적 3~4초 → 문이 0.3초 안에 쾅 → 카메라 움찔 → 손전등 깜빡이다 꺼짐 → 2초 이상 완전한 검정. 생성 영상이 느리게 닫으면 편집에서 닫히는 구간을 잘라 쾅 타이밍을 만든다 |

## Veo 프롬프트 (모든 프롬프트 앞: "Use the model Veo 3.1 - Lite, 720p, 16:9, 8 seconds, 1 output. Use the first attached image as the exact first frame and the second attached image as the exact last frame.")

**공통 끝 문장**: Photorealistic, natural film grain, cold blue moonlight and a single warm flashlight as the only light sources, quiet slow-burn horror, ambient sound effects only, no music, no dialogue, no voice, no hands except where stated, no flashlight body visible, no text, no signs, no monster, no ghost.

- **s02**: First-person, slow natural handheld at eye level just inside the entrance hall. The flashlight light grazes the wooden shoe lockers on the left, then the view turns right and settles looking straight down the long ground-floor corridor (windows on the left, wooden sliding classroom doors on the right), and holds still. Sound: door hinge creak behind, echoing footsteps, dusty silence.
- **s05**: Static camera with an extremely slow push-in, looking through the small glass window of a closed classroom door; black door-frame borders stay on both sides and the camera never passes through. The man in the dark navy padded jacket walks to the wooden sliding front door of the classroom opposite, slides it open sideways, steps over the threshold into the classroom and is gone. The corridor is left empty; only his warm flashlight glow moves inside near the teacher's desk. Sound: a heavy wooden sliding door rumbling open, footsteps moving away inside.
- **s06**: First-person, slow natural handheld. From just inside the front door, the flashlight light briefly grazes the blank chalkboard, then the view walks slowly along the aisle past knocked-over desks to the low wall of small square cubby lockers at the back. It crouches; a hand briefly opens one small lower cubby door, pulls out the closed rusty tin box and sets it on the floor in front of the lockers; the hand leaves the frame. Sound: desks scraping, a small metal locker door creaking, the tin box set down on the floor.
- **s07**: First-person top-down, very still. A hand enters from the bottom, lifts the hinged lid of the closed tin box and tips it back so it stays attached and open (the lid never detaches or flies away); the hand leaves. The view holds, then slowly moves closer to the polaroid lying on top. The polaroid image never changes. Sound: a creaking metal lid, then silence and a very low bass tone.
- **s08**: First-person, crouched, completely still, barely breathing, flashlight on the open rear sliding door; beyond it pitch black. After a long silence the wooden sliding door suddenly SLAMS shut in a fraction of a second, the view jolts, the flashlight flickers and goes out, total darkness. Nothing and no one appears. Sound: shallow breathing, silence, a sudden loud wooden door slam, flashlight click, then dead silence.

## 그대로 쓰는 장면
s01 (`s01_take2`, 2초부터), s03 (`s03_take1`), s04 (`s04_take1`, 1초부터). 후보정은 밝기를 올려 다시 건다 (1차는 너무 어두웠다).

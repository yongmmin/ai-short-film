# 타임캡슐 — 1분 AI 공포 단편

[English](README.md) | **한국어**

Blender로 장면 구도와 카메라를 먼저 잡고(프리비즈), 그 구도를 따라 AI로 실사 영상을 만든 1분짜리 공포 단편입니다. 전 과정을 무료 도구로 만들었습니다.

> 폐교된 초등학교에 들어간 남자가 어릴 때 묻은 타임캡슐을 찾는다. 상자 안에는 오늘 밤 복도를 걷던 자신의 뒷모습이 찍힌 폴라로이드가 들어 있다.

## 결과물

![미리보기](05-final/preview.gif)

- 경량본 (480p, 1.8MB): [`05-final/final_light.mp4`](05-final/final_light.mp4)
- 공유용 (720p, 23MB): [`05-final/final_share.mp4`](05-final/final_share.mp4)
- 프리비즈 (Blender): [`02-previz/renders/previz_full_sub.mp4`](02-previz/renders/previz_full_sub.mp4)

미리보기 GIF는 소리 없이 화질을 낮춘 버전입니다. 소리는 mp4 파일로 확인하세요.

## 만든 과정

1. **스토리** — 줄거리와 공간·소품 기준을 정하고 8개 장면(60초)으로 나눴습니다. 장면 정보의 기준은 `01-story/shots.json`입니다.
2. **프리비즈 (Blender)** — 인물을 박스로 두고 카메라 위치·이동·화각, 동선, 시선, 장면 길이를 맞췄습니다. 장면마다 Python 스크립트가 원본이고 headless로 렌더합니다.
3. **키프레임 (AI 이미지)** — 프리비즈 스틸을 구도 참고로 장면별 실사 키프레임을 만들었습니다. `03-assets/asset-prompts.md`
4. **영상 (AI 영상)** — Google Flow(Veo)로 키프레임에서 장면별 클립을 만들고, 장면 사이가 이어지도록 시작·끝 프레임을 지정해 다시 뽑았습니다. `04-drafts/video-prompts.md`, `04-drafts/redo-plan.md`
5. **후보정·합본 (ffmpeg)** — 모든 클립에 같은 필름 톤 후보정을 입히고, 구간 편집·사진 인서트·암전을 넣어 합쳤습니다.

## 다시 만들기

```bash
# 프리비즈 장면 하나 렌더 (Blender 5.2)
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python 02-previz/scenes/s01.py
```

```bash
# 프리비즈 합본 (자막 버전은 ffmpeg-full 필요)
python3 02-previz/build_full.py
```

```bash
# 생성 영상 후보정 (sNN_take*.mp4 → sNN_take*_graded.mp4)
cd 04-drafts && ./grade.sh
```

```bash
# 최종 합본 (final.mp4, final_review_sub.mp4, final_share.mp4)
python3 05-final/build_final.py
```

후보정 영상과 100MB가 넘는 합본은 저장소에 넣지 않았습니다. 위 명령으로 다시 만들 수 있습니다.

## 도구

| 단계 | 도구 | 비용 |
|---|---|---|
| 프리비즈 | Blender 5.2 (EEVEE, headless Python) | 무료 |
| 키프레임 | Google Flow (Nano Banana 3) | 무료 |
| 영상 | Google Flow (Veo 3.1 Lite, Omni 1.2 Flash) | 무료 크레딧 |
| 후보정·합본·자막 | ffmpeg, ffmpeg-full | 무료 |

무료 플랜으로 만들어 영상에 Flow 워터마크가 있습니다.

## 폴더 구조

| 경로 | 용도 |
|---|---|
| `01-story/` | 스토리, 장면 목록(`shots.json`이 기준) |
| `02-previz/scenes/` | 장면별 Blender 스크립트 |
| `02-previz/renders/` | 프리비즈 렌더 영상 |
| `03-assets/backgrounds/` | 장면별 실사 키프레임, `ref/` 구도 참고 스틸 |
| `04-drafts/` | 장면별 생성 영상, 후보정 스크립트 |
| `05-final/` | 합본 스크립트, 사진 인서트, 결과물 |

## 기록

| 날짜 | 단계 | 도구 | 크레딧 | 메모 |
|---|---|---|---|---|
| 2026-12-21 | 프리비즈 | Blender 5.2 EEVEE | 0 | 8장면 60초 렌더, 합본 2종 |
| 2026-12-21 | 프리비즈 수정 | Blender 5.2 EEVEE + ffmpeg-full | 0 | 자막, s08 결말 구도, s06 리듬, s03 숨은 시선, 손전등 빛 번짐, 1인칭 멈춤 |
| 2026-12-21 | 키프레임·영상·합본 | Google Flow + ffmpeg | Flow 무료 크레딧 138 | 키프레임 14장, 영상 11테이크, 60초 1차 합본 |
| 2026-12-21 | 재촬영 (연결 수정) | Google Flow (첫·끝 프레임 지정) + ffmpeg | Flow 무료 크레딧 70 | s02·s05·s06·s07·s08 재생성, s07 사진 클로즈업, s08 쾅 닫힘과 암전 |

## 라이선스

- 코드(`*.py`, `*.sh`): [MIT](LICENSE)
- 영상, 이미지, 스토리, 프롬프트: [CC BY 4.0](LICENSE-MEDIA.md) — "Time Capsule by yongmmin"과 이 저장소 링크를 표기하면 자유롭게 쓸 수 있습니다.

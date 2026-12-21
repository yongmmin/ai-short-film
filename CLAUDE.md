# 작업 규칙

## 현재 단계
- 프로젝트 전체를 무료로 만든다 (2026-12-21 결정). Higgsfield 등 결제나 유료 크레딧이 드는 도구는 쓰지 않는다.
  - 실사 이미지: Draw Things(무료 Mac 앱, 로컬 Flux/SDXL). 영상: Google Flow(Veo) 하루 무료 크레딧, 예비로 다른 서비스의 무료 크레딧. 사운드: CC0 효과음.
  - 이미지·영상 생성은 사용자가 앱·웹에서 직접 한다. Claude는 프롬프트(`03-assets/asset-prompts.md`, `04-drafts/video-prompts.md`), 구도 참고 스틸, 편집·합본(ffmpeg)을 맡는다.
  - 생성 영상은 CG 티를 줄이는 같은 후보정을 모든 장면에 입힌다: `04-drafts/grade.sh` (sNN_take*.mp4 → sNN_take*_graded.mp4). 합본에는 graded 버전을 쓴다.
  - 최종 합본은 `python3 05-final/build_final.py`. 장면마다 `shots.json`의 `draft.take`(graded 버전)에서 `draft.in`초부터 `durationSec`만큼 쓴다.
  - 화면 비율은 가로 16:9로 확정 (세로 쇼츠 아님). 키프레임, 영상, 합본 모두 16:9.
  - 무료 한도가 하루 단위라 장면을 여러 번 다시 뽑기 어렵다. 구도는 프리비즈에서 확정하고, 생성은 장면당 한두 번에 끝내는 것을 전제로 프롬프트를 쓴다.

## 실행 환경 (macOS, Claude Code)
- 프리비즈는 Blender MCP 없이 headless로 렌더한다. 장면 스크립트가 원본이고, 다시 돌리면 같은 결과가 나와야 한다.
  - Blender 실행 파일: `/Applications/Blender.app/Contents/MacOS/Blender` (없으면 사용자에게 설치를 요청하고 멈춘다)
  - 렌더: `"$BLENDER" -b --factory-startup --python 02-previz/scenes/sNN.py`
  - 스크립트는 씬을 처음부터 만들고, 출력 경로를 스크립트 안에서 지정한다.
- 합본과 자막은 ffmpeg로 만든다. 없으면 `brew install ffmpeg`를 제안한다.
- 장면 하나를 먼저 렌더해 사용자에게 확인받은 뒤 나머지를 진행한다.

## 기준 파일
- 장면 정보의 기준은 `01-story/shots.json`이다. 장면을 바꾸면 이 파일부터 고치고, 프리비즈와 이후 단계는 이 파일을 따른다.
- 장면 id는 `s01`, `s02` 형식을 쓰고, 파일명도 같은 id를 쓴다.

## 프리비즈 규칙
- 인물과 크리처는 박스나 단순 도형으로 두고 색으로만 구분한다. 얼굴, 손, 세부 동작은 만들지 않는다.
- 정확히 맞출 것: 카메라 위치·이동·화각, 인물 동선, 시선 방향, 장면 길이.
- 격렬한 동작(전투, 추격)은 위치 이동만 표현하고 동작 자체는 묘사하지 않는다.
- 장면의 `pov` 값을 따른다.
  - `first`(1인칭): 카메라를 눈높이 1.6m에 두고 작은 핸드헬드 흔들림을 준다. 손전등은 카메라에 붙인 스포트 라이트로 표현한다. 주인공 박스는 만들지 않고, 손도 모델링하지 않는다.
  - `third`(3인칭, 누군가의 시점): 카메라는 고정하거나 아주 느리게 움직인다. 주인공은 박스 하나로 표현하고, 손전등 방향을 작은 원뿔로 표시한다.
- 조명은 달빛(약한 푸른 방향광)과 손전등만 쓴다. 전체가 어두워도 박스의 위치는 읽히게 한다.
- 글자가 들어가는 오브젝트(팻말, 칠판 글씨)는 만들지 않는다.
- 렌더: 960x540, 24fps, Workbench 또는 EEVEE.
- 장면별 스크립트 `02-previz/scenes/sNN.py`, 렌더 `02-previz/renders/sNN.mp4`, 합본 `02-previz/renders/previz_full.mp4`.
  - 공용 도구(재질, 박스, 달빛, 1인칭 카메라, 3인칭 주인공, 렌더 설정)는 `scenes/common.py`, 여러 장면이 쓰는 세트(2층 교실, 양철 상자, 폴라로이드)는 `scenes/sets.py`에 둔다. 장면 스크립트에 복사하지 않는다.
  - s07·s08의 폴라로이드 사진은 `s03.mp4`의 한 프레임(`sets.POLAROID_FRAME`)이다. s03을 바꾸면 s07·s08도 다시 렌더한다.
- 합본은 자막 없는 버전과, 장면 번호·동작 설명 자막을 넣은 버전 두 가지를 만든다. `python3 02-previz/build_full.py`가 `shots.json` 기준으로 둘 다 만든다.
  - 자막은 화면에 입힌다. Homebrew 기본 `ffmpeg`에는 `subtitles` 필터가 없어서 자막 버전만 `ffmpeg-full`(keg-only, `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg`)로 만든다. 없으면 `brew install ffmpeg-full`을 제안한다.
- 렌더가 끝나면 `shots.json`의 해당 장면 `previz.status`를 `done`으로 바꾼다.

## 기록
- 단계가 끝날 때마다 `README.ko.md`의 기록 표에 한 줄 추가한다.

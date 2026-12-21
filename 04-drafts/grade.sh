#!/bin/zsh
# 생성 영상의 CG 같은 반들거림을 줄이는 실사 카메라 후보정. 모든 장면에 같은 값을 쓴다.
# 사용: 04-drafts/grade.sh            → 04-drafts/sNN_take*.mp4 전부를 sNN_take*_graded.mp4로
#       04-drafts/grade.sh s06_take1  → 하나만
# 순서: 움직임 블러 → 선명도 낮추기 → 하이라이트 번짐 → 필름 톤 → 색 → 색수차 → 비네팅 → 그레인
set -e
cd "$(dirname "$0")"
FF=/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg
[ -x "$FF" ] || FF=ffmpeg  # 이 필터들은 기본 ffmpeg에도 있다

# 톤 커브는 중간톤을 살린다: 1차(0.25→0.18)는 너무 어두워 인물이 안 보였다
GRADE="[0:v]tmix=frames=2:weights='1 1',
scale=960:-2:flags=bicubic,scale=1280:720:flags=bicubic,
gblur=sigma=0.6,
split[base][hl];
[hl]curves=all='0/0 0.55/0 1/1',gblur=sigma=14[glow];
[base][glow]blend=all_mode=screen:all_opacity=0.35,
curves=all='0/0.03 0.25/0.27 0.6/0.67 1/0.95',
colorbalance=rs=-0.05:gs=0.0:bs=0.06:rh=0.06:gh=0.02:bh=-0.05,
eq=saturation=0.85,
rgbashift=rh=-1:bh=1,
vignette=angle=PI/5.5,
noise=c0s=14:c0f=t+u:c1s=4:c1f=t+u:c2s=4:c2f=t+u,
format=yuv420p[v]"

if [ -n "$1" ]; then takes=("$1.mp4"); else takes=(s??_take?.mp4); fi
for f in $takes; do
  out="${f%.mp4}_graded.mp4"
  "$FF" -v error -y -i "$f" -filter_complex "$GRADE" -map "[v]" -map "0:a?" -c:v libx264 -crf 17 -c:a copy "$out"
  echo "graded $f -> $out"
done

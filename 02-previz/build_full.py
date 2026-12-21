"""프리비즈 합본 두 가지를 만든다. 장면 순서·길이·자막 문구는 shots.json이 기준.

  previz_full.mp4      자막 없음 (장면 렌더를 순서대로 이어 붙임, 재인코딩 없음)
  previz_full_sub.mp4  장면 번호·시점·동작 설명 자막을 화면에 입힌 버전
  previz_full.srt      같은 자막의 SRT

자막을 입히는 subtitles 필터는 Homebrew 기본 ffmpeg에 없어서 ffmpeg-full(keg-only)을 쓴다: brew install ffmpeg-full

실행: python3 02-previz/build_full.py
"""
import json
import os
import subprocess
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENDERS = os.path.join(ROOT, "02-previz", "renders")
POV = {"first": "1인칭", "third": "3인칭(누군가의 시선)"}
FFMPEG_FULL = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
# 어두운 화면에서도 읽히게 반투명 검은 띠 위에 흰 글씨, 한글은 macOS 기본 폰트
SUB_STYLE = "FontName=Apple SD Gothic Neo,FontSize=11,PrimaryColour=&H00FFFFFF,BorderStyle=3,BackColour=&H80000000,Outline=1,Shadow=0,MarginV=10"


def ts(sec):
    ms = round(sec * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        check=True, capture_output=True, text=True,
    )
    return float(out.stdout)


with open(os.path.join(ROOT, "01-story", "shots.json"), encoding="utf-8") as f:
    scenes = json.load(f)["scenes"]

renders = [os.path.join(RENDERS, f"{s['id']}.mp4") for s in scenes]
missing = [r for r in renders if not os.path.exists(r)]
assert not missing, f"렌더가 없는 장면: {missing}"

# 자막: 장면마다 한 블록, shots.json의 길이로 시간을 잡는다
srt_path = os.path.join(RENDERS, "previz_full.srt")
t = 0.0
with open(srt_path, "w", encoding="utf-8") as f:
    for i, s in enumerate(scenes, 1):
        f.write(f"{i}\n{ts(t)} --> {ts(t + s['durationSec'])}\n{s['id']} · {POV[s['pov']]}\n{s['action']}\n\n")
        t += s["durationSec"]
total = t

full = os.path.join(RENDERS, "previz_full.mp4")
with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
    lst.writelines(f"file '{r}'\n" for r in renders)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", full], check=True)
os.unlink(lst.name)

sub = os.path.join(RENDERS, "previz_full_sub.mp4")
assert os.path.exists(FFMPEG_FULL), "자막을 입히려면 brew install ffmpeg-full (자막 없는 합본과 SRT는 만들어졌다)"
subprocess.run([
    FFMPEG_FULL, "-v", "error", "-y", "-i", full,
    "-vf", f"subtitles={srt_path}:fontsdir=/System/Library/Fonts:force_style='{SUB_STYLE}'",
    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", sub,
], check=True)

for p in (full, sub):
    d = duration(p)
    assert abs(d - total) < 0.1, f"{p} 길이 {d:.2f}s, shots.json 합계 {total}s"
    print(f"{os.path.relpath(p, ROOT)}  {d:.2f}s")
print(f"{os.path.relpath(srt_path, ROOT)}  {len(scenes)} cues")

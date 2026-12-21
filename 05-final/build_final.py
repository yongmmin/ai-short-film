"""최종 합본. 장면 순서·길이·테이크·편집은 shots.json의 draft가 기준이다.

  final.mp4             자막 없는 최종본
  final_review_sub.mp4  검토용: 장면 번호와 동작 설명 자막을 화면에 입힘
  final_share.mp4       공유용 압축본 (30MB 안쪽)
  final_review.srt      같은 자막

장면 하나 = draft.take의 _graded 버전에서
  segments  [[시작, 끝], ...] 구간들을 순서대로 이어 붙이고 (같은 구도의 시간 건너뛰기 컷도 이걸로)
  append    덧붙일 클립(_graded 버전, 소리 없으면 무음)
  black     끝에 붙일 완전한 검정(초)
  flicker   장면 안 시각 [[시작, 끝], ...]에 화면을 검게 (손전등 깜빡임)
이 길이들의 합이 durationSec과 같아야 한다. 장면 사이는 하드 컷, 소리는 구간마다 아주 짧게 페이드.
실행: python3 05-final/build_final.py   (먼저 04-drafts/grade.sh로 후보정)
"""
import json
import os
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "05-final")
FFMPEG_FULL = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
POV = {"first": "1인칭", "third": "3인칭(누군가의 시선)"}
SUB_STYLE = "FontName=Apple SD Gothic Neo,FontSize=11,PrimaryColour=&H00FFFFFF,BorderStyle=3,BackColour=&H80000000,Outline=1,Shadow=0,MarginV=10"
AFMT = "aformat=sample_rates=48000:channel_layouts=stereo"


def ts(sec):
    ms = round(sec * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def probe(path, entries):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", entries, "-of", "csv=p=0", path],
                         check=True, capture_output=True, text=True)
    return out.stdout.strip()


def graded(rel):
    p = os.path.join(ROOT, rel.replace(".mp4", "_graded.mp4"))
    assert os.path.exists(p), f"{p} 없음: 먼저 04-drafts/grade.sh"
    return p


with open(os.path.join(ROOT, "01-story", "shots.json"), encoding="utf-8") as f:
    scenes = json.load(f)["scenes"]

inputs, graph, scene_labels = [], [], []


def add_input(path):
    inputs.extend(["-i", path])
    return len(inputs) // 2 - 1


for si, s in enumerate(scenes):
    dr = s["draft"]
    assert dr.get("take"), f"{s['id']}: draft.take가 없다"
    take = graded(dr["take"])
    take_len = float(probe(take, "format=duration"))
    parts = []  # (video label, audio label, 길이)
    ti = add_input(take)
    for k, (a, b) in enumerate(dr.get("segments", [[0.0, s["durationSec"]]])):
        assert 0 <= a < b <= take_len + 0.05, f"{s['id']}: 구간 {a}~{b}가 테이크({take_len:.2f}s) 밖"
        d = b - a
        v, au = f"s{si}v{k}", f"s{si}a{k}"
        graph.append(f"[{ti}:v]trim=start={a}:end={b},setpts=PTS-STARTPTS,fps=24,format=yuv420p[{v}]")
        graph.append(f"[{ti}:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,{AFMT},"
                     f"afade=t=in:d=0.04,afade=t=out:st={d - 0.06:.3f}:d=0.06[{au}]")
        parts.append((v, au, d))
    if dr.get("append"):
        ap = graded(dr["append"])
        d = float(probe(ap, "format=duration"))
        ai = add_input(ap)
        v, au = f"s{si}vapp", f"s{si}aapp"
        graph.append(f"[{ai}:v]setpts=PTS-STARTPTS,fps=24,format=yuv420p[{v}]")
        has_audio = probe(ap, "stream=codec_type").count("audio") > 0
        graph.append(f"[{ai}:a]{AFMT},asetpts=PTS-STARTPTS[{au}]" if has_audio
                     else f"anullsrc=r=48000:cl=stereo,atrim=duration={d}[{au}]")
        parts.append((v, au, d))
    if dr.get("black"):
        d = dr["black"]
        v, au = f"s{si}vblk", f"s{si}ablk"
        graph.append(f"color=c=black:s=1280x720:r=24:d={d},format=yuv420p[{v}]")
        graph.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={d}[{au}]")
        parts.append((v, au, d))
    total_d = sum(p[2] for p in parts)
    assert abs(total_d - s["durationSec"]) < 0.05, f"{s['id']}: 구간 합 {total_d}s ≠ durationSec {s['durationSec']}"
    graph.append("".join(f"[{v}][{au}]" for v, au, _ in parts) + f"concat=n={len(parts)}:v=1:a=1[s{si}vc][s{si}a]")
    flick = dr.get("flicker")
    if flick:
        en = "+".join(f"between(t,{a},{b})" for a, b in flick)
        graph.append(f"[s{si}vc]drawbox=x=0:y=0:w=iw:h=ih:c=black:t=fill:enable='{en}'[s{si}v]")
    else:
        graph.append(f"[s{si}vc]null[s{si}v]")
    scene_labels.append((f"s{si}v", f"s{si}a"))

total = sum(s["durationSec"] for s in scenes)
graph.append("".join(f"[{v}][{a}]" for v, a in scene_labels) +
             f"concat=n={len(scenes)}:v=1:a=1[cv][ca];[ca]loudnorm=I=-20:TP=-2:LRA=11[a]")

final = os.path.join(OUT, "final.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(graph),
                "-map", "[cv]", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", final], check=True)

# 검토용 자막본
srt = os.path.join(OUT, "final_review.srt")
t = 0.0
with open(srt, "w", encoding="utf-8") as f:
    for i, s in enumerate(scenes, 1):
        f.write(f"{i}\n{ts(t)} --> {ts(t + s['durationSec'])}\n{s['id']} · {POV[s['pov']]}\n{s['action']}\n\n")
        t += s["durationSec"]
review = os.path.join(OUT, "final_review_sub.mp4")
assert os.path.exists(FFMPEG_FULL), "자막을 입히려면 brew install ffmpeg-full (final.mp4는 만들어졌다)"
subprocess.run([FFMPEG_FULL, "-v", "error", "-y", "-i", final,
                "-vf", f"subtitles={srt}:fontsdir=/System/Library/Fonts:force_style='{SUB_STYLE}'",
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", review], check=True)

# 공유용: 그레인 때문에 원본이 200MB를 넘으므로 메신저·휴대폰용으로 30MB 안쪽으로 줄인 사본
share = os.path.join(OUT, "final_share.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", final, "-c:v", "libx264", "-preset", "slow", "-b:v", "3200k",
                "-maxrate", "3800k", "-bufsize", "7600k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart", share], check=True)

for p in (final, review, share):
    dur = float(probe(p, "format=duration"))
    assert abs(dur - total) < 0.15, f"{p} 길이 {dur:.2f}s, shots.json 합계 {total}s"
    print(f"{os.path.relpath(p, ROOT)}  {dur:.2f}s")

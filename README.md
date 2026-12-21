# Time Capsule — a 1-minute AI horror short, made for $0

**English** | [한국어](README.ko.md)

A 60-second, 16:9 horror short built with a **Blender previz → AI keyframes → AI video → ffmpeg film grade** pipeline, using only free tools.
Every camera move was blocked out in Blender first, so the AI video model was asked to *follow a plan* instead of inventing shots.

> A man walks into an abandoned elementary school at night and digs out the time capsule he buried as a kid.
> Inside is a polaroid of his own back — taken tonight, in the corridor he just walked down.

![Preview](05-final/preview.gif)

▶ Watch with sound: [480p, 1.8 MB](05-final/final_light.mp4) · [720p, 23 MB](05-final/final_share.mp4) · [Blender previz](02-previz/renders/previz_full_sub.mp4)

## Previz vs. final

![Blender previz next to the final AI shot](05-final/previz_vs_final.jpg)

## Pipeline

| Step | What | Tool | Cost |
|---|---|---|---|
| 1. Story | 8 shots, 60 s; one JSON file is the source of truth for every later step | [`01-story/shots.json`](01-story/shots.json) | free |
| 2. Previz | Boxes for people; exact camera position, lens, movement, blocking, eyelines and timing. One Python script per shot, rendered headless | Blender 5.2 (EEVEE) | free |
| 3. Keyframes | Photoreal stills composed on top of previz frames | Google Flow (Nano Banana 3) | free |
| 4. Video | Image-to-video per shot; continuity fixed by pinning **first and last frames** | Google Flow (Veo 3.1 Lite, Omni 1.2 Flash) | free daily credits |
| 5. Grade & edit | One "film look" for every clip (motion blur, soft bloom, tone curve, chroma shift, grain), then trims, an insert shot and a hard cut to black | ffmpeg | free |

## Reproduce

```bash
# Render one previz shot (Blender 5.2)
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python 02-previz/scenes/s01.py
```

```bash
# Previz cut, with and without burned-in captions (captions need ffmpeg-full)
python3 02-previz/build_full.py
```

```bash
# Apply the film grade to every generated take (sNN_take*.mp4 → sNN_take*_graded.mp4)
cd 04-drafts && ./grade.sh
```

```bash
# Final cut: trims, inserts and blackout are read from shots.json
python3 05-final/build_final.py
```

Graded takes and the full-quality masters are not committed (too large); the commands above rebuild them.

## What I learned

- **AI video drifts between shots.** Generating each shot from a single keyframe put the man in a different corridor every cut. Pinning both the first and the last frame, and writing a short "set bible" (which side the windows are on, what the lockers look like, what he wears), fixed most of it.
- **Some actions the model just won't do.** It never made him step *through* the doorway, so the edit uses a jump cut: door opens → empty doorway, flashlight already inside.
- **Previz pays off when credits are scarce.** With roughly 50 free credits a day, there is no room for trial and error; deciding every angle in Blender first meant one or two takes per shot.
- **The "video game" look is mostly the grade.** Raw clips looked like a game engine; a shared grade with motion blur, a slight downscale, highlight bloom and temporal grain made them feel shot on camera.
- **Still not perfect:** a hand-held flashlight slips into frame in two shots, and one stair-to-corridor cut has no establishing shot. Issues and PRs welcome.

## Repo layout

| Path | Contents |
|---|---|
| `01-story/` | Story (Korean), shot list `shots.json` |
| `02-previz/scenes/` | Blender scripts — `common.py` (camera, lights, materials), `sets.py` (classroom, tin box), `s01.py`–`s08.py` |
| `02-previz/renders/` | Previz renders |
| `03-assets/` | Keyframe prompts and stills, layout references |
| `04-drafts/` | Generated takes, video prompts, `grade.sh` |
| `05-final/` | `build_final.py`, insert shot, final cuts |

Made with free plans, so the clips carry the Flow watermark. Docs and prompts inside the folders are mostly in Korean.

## License

- Code (`*.py`, `*.sh`): [MIT](LICENSE)
- Videos, images, story and prompts: [CC BY 4.0](LICENSE-MEDIA.md) — credit "Time Capsule by yongmmin" with a link to this repo.

If this pipeline is useful to you, a ⭐ helps others find it.

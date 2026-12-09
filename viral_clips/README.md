# Viral Clips — Goa Ali En nam Plan? (Samsameer_insta)

Source video: <https://www.youtube.com/watch?v=bIMSGogGMgc>
Channel: Samsameer_insta (<https://www.youtube.com/@Samsameerinsta76>) · 27:32 · ~318k views · Kannada/English code-mixed vlog

## ⚠️ Status: clips NOT rendered yet — source file missing

The sandbox this bundle was built in **cannot reach YouTube's media servers** (yt-dlp downloads fail with TLS EOF errors; i.ytimg/googlevideo unreachable). The automatic transcript was available as text but **has no timecodes**, so:

- The **clip windows** in `clip_plan.json` are **proportional estimates**, not verified timecodes.
- The **MP4 clips**, burned captions, and "preview of clip 1" could not be produced.
- Everything else in the workflow is done: clip selection, hook titles, bilingual caption text, SRT sidecars, the deterministic reframing/captioning pipeline, and a style-mock preview.

**To finish (pick one):**
1. Upload the source MP4 in chat (any 720p+ resolution works), **or**
2. Turn on the **google_drive** connector in this conversation and tell me the file's location there, **or**
3. Run the pipeline yourself on any machine:

```bash
python3 -m venv .venv && .venv/bin/pip install imageio-ffmpeg pillow
.venv/bin/python build_clips.py /path/to/source.mp4 clip_plan.json clips_out/
```

Before posting, open the source at each `source_start_sec` in `clip_plan.json` — if a beat lands off, nudge `source_start_sec`/`source_end_sec` and re-run (cue timings are relative to the cut, so they don't change).

## The 3 clips (30 s each, 9:16 @ 720×1280, original audio)

| # | File | Hook title | Est. source window (verify!) | Why this moment |
|---|------|-----------|------------------------------|-----------------|
| 1 | `01_fan_scooter_720x1280.mp4` | **3 GIRLS, 1 SCOOTER… AND THEY KNEW HIM** | ~00:03:28–00:04:16 | Peak fan-recognition story, heavy laughter — most "share with friends" energy in the vlog |
| 2 | `02_27000_all_these_guns_720x1280.mp4` | **₹27,000 FOR ALL THESE GUNS — IN GOA?!** | ~00:11:45–00:12:35 | Number-anchor + visual spectacle (wall of firearms). Alt: cut the "₹16 LAKH for this revolver" beat instead (≈00:15:38) — see `alternate_beat` in `clip_plan.json` |
| 3 | `03_28000_airbnb_720x1280.mp4` | **₹28,000 GOA AIRBNB… AND IT WAS FILTHY** | ~00:20:18–00:20:56 | Travel-horror + outrage format; strong comment bait ("would you stay?") |

Each clip burns: hook title (top, first ~3.2 s) · bilingual caption panel (dark translucent rounded rect, low in frame): bold English translation in white with key word(s) in warm yellow, romanized Kannada line below in smaller white type · source credit, bottom centre, full duration: `Source: Samsameer_insta · youtu.be/bIMSGogGMgc`.

## Files

- `build_clips.py` — deterministic reframing + caption burn pipeline (ffmpeg via `imageio-ffmpeg`; Pillow layout; blurred-background reframing for landscape source so no one is cropped out)
- `style_preview.py` — regenerates `preview/style_preview_clip3.png` (mock frame, **not real footage**)
- `clip_plan.json` — clip selection, estimated windows, hook titles, per-cue caption text (EN + romanized Kannada, yellow emphasis keywords)
- `subs/01_fan_scooter.srt`, `subs/02_gun_range.srt`, `subs/03_airbnb.srt` — bilingual SRT sidecars matching the burned captions (timings relative to each cut clip; `[Source]` cue appended)
- `preview/style_preview_clip3.png` — style mock of the caption/credit/hook treatment

## Language & subtitle notes

- Source speech is Kannada with heavy English code-switching; the romanized line is a transliteration of what was actually said (English stays English).
- English line = natural translation for short-form readability, not literal.
- Caption style: English primary + romanized secondary is per the saved workflow; if you'd rather have Kannada-script instead of romanized, say so (needs a Kannada-capable UI font) and the pipeline can switch.

## Rights / usage

This is **someone else's video**. These clips are derivatives for review/practice. For public reposting, get the creator's permission (collab contact: collaboratewithsamsameer@gmail.com) or rely on platform rules that cover your jurisdiction; always keep the embedded source credit and link.

## What was NOT done (blocked)

- Downloading the video/audio (network) → no cuts, no burned captions, no first-clip preview
- Official timed captions → SRT/cue timings are estimates; verify after you supply the file
- Google Drive connector was connected but **left off** in this conversation; say the word and I'll pull the file from there instead

*Built 2026-12-09.*

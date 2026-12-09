#!/usr/bin/env python3
"""
Build the three 9:16 viral clips for the Goa vlog.

Usage:
    python3 build_clips.py <source.mp4> [clip_plan.json] [out_dir]

Requires: imageio-ffmpeg + Pillow (see requirements in the README).

What it does, per clip in clip_plan.json:
  1. Cuts the estimated source window (source_start_sec .. source_end_sec).
  2. Reframes 9:16 @ 720x1280: full source frame preserved over a softly
     blurred, darkened background (landscape sources are never cropped).
  3. Burns bilingual captions in the reference style:
       - bold English TRANSLATION line (white, key words in warm yellow)
       - smaller romanized original-language line underneath
       - dark translucent rounded panel, placed low with room below it
  4. Adds the hook title (first ~3.2 s, top) and a small source credit
     (bottom) for the whole clip.

TIMECODES: the source windows in clip_plan.json are proportional-map
ESTIMATES (sandbox could not fetch the official timed captions). Open the
source video at each source_start_sec, verify the beat, nudge the numbers
in clip_plan.json, and re-run. Cue timings are relative to the cut clip.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG = "ffmpeg"

from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
YELLOW = (255, 214, 10)          # warm yellow emphasis
WHITE = (255, 255, 255)
ROM_WHITE = (230, 230, 230)
PANEL = (14, 14, 14, 158)        # dark translucent rounded panel
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def load_font(path, size):
    return ImageFont.truetype(path, size)


def token_wrap(text, font, max_w):
    """Greedy wrap that returns (line_text, char_start, char_end) offsets into `text`."""
    tokens = [(m.group(), m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    lines, cur_words, cur_start = [], [], None
    for word, s, e in tokens:
        candidate = (" ".join([w for w, _, _ in cur_words] + [word])).strip()
        if font.getlength(candidate) <= max_w or not cur_words:
            cur_words.append((word, s, e))
            if cur_start is None:
                cur_start = s
        else:
            lines.append((" ".join(w for w, _, _ in cur_words), cur_start, cur_words[-1][2]))
            cur_words = [(word, s, e)]
            cur_start = s
    if cur_words:
        lines.append((" ".join(w for w, _, _ in cur_words), cur_start, cur_words[-1][2]))
    return lines


def draw_line_highlighted(draw, xy, text, font, hl_spans, fill, shadow=True):
    """Draw `text` at xy, recolouring chars inside hl_spans (list of (a,b)) warm yellow."""
    x, y = xy
    chars = list(text)
    color = [fill] * len(chars)
    for a, b in hl_spans:
        for i in range(max(0, a), min(len(chars), b)):
            color[i] = YELLOW
    i = 0
    while i < len(chars):
        j = i + 1
        while j < len(chars) and color[j] == color[i]:
            j += 1
        seg = "".join(chars[i:j])
        if shadow:
            draw.text((x + 2, y + 2), seg, font=font, fill=(0, 0, 0, 200))
        draw.text((x, y), seg, font=font, fill=color[i])
        x += font.getlength(seg)
        i = j


def wrap_text(text, font, max_w):
    return [ln for ln, _, _ in token_wrap(text, font, max_w)]


def find_spans(text, hl_list):
    spans = []
    low = text.lower()
    for hl in hl_list or []:
        i = low.find(hl.lower())
        if i >= 0:
            spans.append((i, i + len(hl)))
    return spans


def draw_caption_png(path, cue):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f_en = load_font(FONT_BOLD, 40)
    f_rom = load_font(FONT_REG, 27)
    pad_x, pad_y, gap, radius = 30, 20, 10, 26
    max_text_w = W - 2 * pad_x - 40

    en_lines = token_wrap(cue["en"], f_en, max_text_w)   # (text, start, end)
    rom_lines = wrap_text(cue["rom"], f_rom, max_text_w) # plain strings
    spans_all = find_spans(cue["en"], cue.get("hl"))

    panel_w = 0
    for ln, _, _ in en_lines:
        panel_w = max(panel_w, f_en.getlength(ln))
    for ln in rom_lines:
        panel_w = max(panel_w, f_rom.getlength(ln))
    panel_w = int(panel_w) + 2 * pad_x
    en_h = int(f_en.size * 1.25)
    rom_h = int(f_rom.size * 1.3)
    panel_h = pad_y * 2 + en_h * len(en_lines) + gap + rom_h * len(rom_lines)
    px = (W - panel_w) // 2
    py = H - 175 - panel_h  # low in frame, room below for the credit line

    d.rounded_rectangle([px, py, px + panel_w, py + panel_h], radius, fill=PANEL)

    y = py + pad_y
    for ln, ls, le in en_lines:
        # map global highlight spans onto this line's slice of the original text
        local = [(max(0, a - ls), min(len(ln), b - ls)) for a, b in spans_all]
        local = [(a, b) for a, b in local if b > 0 and a < len(ln)]
        lx = px + (panel_w - f_en.getlength(ln)) / 2
        draw_line_highlighted(d, (lx, y), ln, f_en, local, WHITE)
        y += en_h
    y += gap
    for ln in rom_lines:
        lx = px + (panel_w - f_rom.getlength(ln)) / 2
        d.text((lx + 1, y + 1), ln, font=f_rom, fill=(0, 0, 0, 180))
        d.text((lx, y), ln, font=f_rom, fill=ROM_WHITE)
        y += rom_h
    img.save(path)


def draw_hook_png(path, hook):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = load_font(FONT_BOLD, 52)
    lines = wrap_text(hook.upper(), f, W - 90)
    y = 130
    for ln in lines:
        lw = f.getlength(ln)
        x = (W - lw) / 2
        for dx, dy in [(3, 3), (-3, 3), (3, -3), (-3, -3), (0, 4)]:
            d.text((x + dx, y + dy), ln, font=f, fill=(0, 0, 0, 235))
        d.text((x, y), ln, font=f, fill=YELLOW)
        y += int(f.size * 1.18)
    img.save(path)


def draw_credit_png(path, credit):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = load_font(FONT_REG, 21)
    tw = f.getlength(credit)
    x = (W - tw) / 2
    d.text((x + 1, H - 46 + 1), credit, font=f, fill=(0, 0, 0, 220))
    d.text((x, H - 46), credit, font=f, fill=(255, 255, 255, 190))
    img.save(path)


def probe_dimensions(src):
    out = subprocess.run([FFMPEG, "-hide_banner", "-i", src], capture_output=True, text=True).stderr
    m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", out, re.S)
    if m:
        return int(m.group(1)), int(m.group(2))
    return 1920, 1080


def build_clip(src, clip, plan_dir, out_dir):
    cw, ch = probe_dimensions(src)
    print(f"[{clip['id']}] source {cw}x{ch}, window {clip['source_start_sec']}–{clip['source_end_sec']}s")
    tmp = Path(tempfile.mkdtemp(prefix=f"cap_{clip['id']}_"))
    cap_pngs = []
    for i, cue in enumerate(clip["caption_cues"]):
        p = tmp / f"cap_{i:02d}.png"
        draw_caption_png(p, cue)
        cap_pngs.append((p, cue["start"], cue["end"]))
    hook_png = tmp / "hook.png"
    draw_hook_png(hook_png, clip["hook_title"])
    credit_png = tmp / "credit.png"
    draw_credit_png(credit_png, "Source: Samsameer_insta · youtu.be/bIMSGogGMgc")

    inputs = ["-ss", str(clip["source_start_sec"]), "-t", str(clip["source_end_sec"] - clip["source_start_sec"]), "-i", src]
    cap_pngs_list = [p for p, _, _ in cap_pngs]
    for p in cap_pngs_list:
        inputs += ["-i", str(p)]
    inputs += ["-i", str(hook_png), "-i", str(credit_png)]
    hook_idx = len(cap_pngs) + 1
    credit_idx = len(cap_pngs) + 2

    fg_h = int(W * ch / cw)
    fc = [
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=22,eq=brightness=-0.28[bg]",
        f"[0:v]scale={W}:-1:flags=lanczos[fg]",
        f"[bg][fg]overlay=(W-w)/2:(H-h)*0.36[base]",
    ]
    prev = "base"
    for i, (_, s, e) in enumerate(cap_pngs):
        nxt = f"v{i}"
        fc.append(f"[{prev}][{i + 1}:v]overlay=0:0:enable='between(t,{s:.2f},{e:.2f})'[{nxt}]")
        prev = nxt
    fc.append(f"[{prev}][{hook_idx}:v]overlay=0:0:enable='lt(t,3.2)'[vh]")
    fc.append(f"[vh][{credit_idx}:v]overlay=0:0,format=yuv420p[vout]")

    out_path = out_dir / clip["file"]
    cmd = [FFMPEG, "-y", *inputs,
        "-filter_complex", ";".join(fc),
        "-map", "[vout]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
        "-c:a", "aac", "-b:a", "128k",
        "-r", "30", "-movflags", "+faststart",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)
    print(f"[{clip['id']}] wrote {out_path}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    src = sys.argv[1]
    plan_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "clip_plan.json"
    out_dir = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).parent / "clips_out"
    out_dir.mkdir(parents=True, exist_ok=True)
    plan = json.loads(plan_path.read_text())
    for clip in plan["clips"]:
        build_clip(src, clip, plan_path.parent, out_dir)
    print("Done. Verify timecodes — plan values are ESTIMATES until checked against the real file.")


if __name__ == "__main__":
    main()

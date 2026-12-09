#!/usr/bin/env python3
"""Render a style-preview MOCK frame (no real footage) showing the reference
caption style: hook title, bilingual caption panel, source credit."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_clips import (W, H, draw_caption_png, draw_hook_png, draw_credit_png,
                         YELLOW, WHITE, load_font, FONT_REG, FONT_BOLD)
import json
from PIL import Image, ImageDraw, ImageFilter


def scene():
    """Abstract dark Goa-beach-ish gradient with bokeh — placeholder art, not footage."""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top, bottom = (16, 46, 64), (6, 10, 18)
    for y in range(H):
        t = y / H
        col = tuple(int(top[i] + (bottom[i] - top[i]) * (t ** 1.3)) for i in range(3))
        d.line([(0, y), (W, y)], fill=col)
    # soft sun glow low on horizon
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W / 2 - 260, H * 0.42 - 90, W / 2 + 260, H * 0.42 + 260], fill=(120, 70, 30))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.blend(img, Image.eval(glow, lambda v: v), 0.55)
    # sea horizon line
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, H * 0.52, W, H * 0.53], fill=(200, 160, 120, 90))
    # bokeh dots
    import random
    random.seed(7)
    for _ in range(26):
        x, y = random.randrange(W), random.randrange(int(H * 0.62), H)
        r = random.randrange(6, 26)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 200, 120, random.randrange(20, 70)))
    img = img.filter(ImageFilter.GaussianBlur(2))
    return img


def main():
    plan = json.loads((Path(__file__).parent / "clip_plan.json").read_text())
    clip = plan["clips"][2]  # clip 3 example
    base = scene().convert("RGBA")

    tmp = Path(__file__).parent / "preview"
    hook = tmp / "_hook.png"; cap = tmp / "_cap.png"; cred = tmp / "_cred.png"
    draw_hook_png(hook, clip["hook_title"])
    draw_caption_png(cap, {**clip["caption_cues"][3]})  # bed/filth beat — strongest visual
    draw_credit_png(cred, "Source: Samsameer_insta · youtu.be/bIMSGogGMgc")

    base.alpha_composite(Image.open(hook).convert("RGBA"))
    base.alpha_composite(Image.open(cap).convert("RGBA"))
    base.alpha_composite(Image.open(cred).convert("RGBA"))

    # mock watermark chip so nobody mistakes this frame for real footage
    d = ImageDraw.Draw(base, "RGBA")
    f = load_font(FONT_BOLD, 17)
    chip = "STYLE MOCK — NOT REAL FOOTAGE"
    tw = f.getlength(chip) + 22
    d.rounded_rectangle([16, 16, 16 + tw, 16 + 30], 15, fill=(200, 40, 40, 215))
    d.text((27, 22), chip, font=f, fill=WHITE)

    out = tmp / "style_preview_clip3.png"
    base.convert("RGB").save(out, quality=92)
    for p in (hook, cap, cred):
        p.unlink(missing_ok=True)
    print("wrote", out)


if __name__ == "__main__":
    main()

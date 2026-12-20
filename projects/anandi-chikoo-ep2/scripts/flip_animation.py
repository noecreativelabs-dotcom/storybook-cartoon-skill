#!/usr/bin/env python3
"""Procedural (zero-cost) 'flip the staircase' animation for scene_v11.

Leo & Maya's trick, retold by Anandi:
  green staircase (row r has r saplings) + the same staircase flipped (row r gets 13 - r)
  -> every row is 13 -> 12 rows x 13 = 156 -> half is 78.

Timeline (synced to the single Anandi line in timings.json):
  lead pad   : green rows grow in, then the orange flipped copy slides in from the right
  0.00-0.33 S: "Twelve and one make thirteen"   -> row 1 glows, label "1 + 12 = 13"
  0.33-0.62 S: "Eleven and two make thirteen"   -> row 2 glows, label "2 + 11 = 13"
  0.62-0.92 S: "Now every row is thirteen!"     -> "13" cascades down every row
  tail       : caption "12 rows of 13"
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Iterator

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
SS = 2  # supersampling for smooth dots

ROWS, COLS = 12, 13
CELL = 37
GREEN = (86, 148, 70)
GREEN_RIM = (52, 102, 44)
ORANGE = (230, 138, 48)
ORANGE_RIM = (170, 92, 26)
INK = (74, 48, 26)
PANEL = (250, 245, 235)  # #FAF5EB house warm paper
GLOW = (255, 214, 120)

PANEL_RECT = (186, 16, 1094, 596)
GRID_W = COLS * CELL
GRID_H = ROWS * CELL
GRID_X0 = (W - GRID_W) // 2 - 46
GRID_Y0 = 78


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def _ease(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def _build_background(bg_path: Path) -> Image.Image:
    """Dimmed, blurred story scene with a warm paper panel on top (computed once)."""
    if bg_path.exists():
        im = Image.open(bg_path).convert("RGB")
        scale = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * scale + 0.5), int(im.height * scale + 0.5)), Image.Resampling.LANCZOS)
        l = (im.width - W) // 2
        t = (im.height - H) // 2
        im = im.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(9))
        im = Image.blend(im, Image.new("RGB", (W, H), (40, 26, 14)), 0.42)
    else:
        im = Image.new("RGB", (W, H), (120, 92, 60))
    base = im.convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = PANEL_RECT
    d.rounded_rectangle([x0 + 5, y0 + 7, x1 + 5, y1 + 7], radius=26, fill=(15, 8, 3, 110))
    d.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=PANEL + (250,), outline=(196, 150, 92, 255), width=4)
    base = Image.alpha_composite(base, layer)
    d = ImageDraw.Draw(base)
    hdr = "Leo and Maya's trick"
    f = _font(26)
    bb = d.textbbox((0, 0), hdr, font=f)
    d.text(((x0 + x1 - (bb[2] - bb[0])) // 2, y0 + 16), hdr, font=f, fill=INK)
    return base


def _cell_center(r: int, c: int) -> tuple[float, float]:
    return GRID_X0 + c * CELL + CELL / 2, GRID_Y0 + r * CELL + CELL / 2


def _draw_dot(d: ImageDraw.ImageDraw, cx: float, cy: float, fill, rim, alpha: int = 255, scale: float = 1.0):
    rad = (CELL * 0.38) * scale * SS
    cx, cy = cx * SS, cy * SS
    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=fill + (alpha,), outline=rim + (alpha,), width=2 * SS)
    # tiny leaf highlight so it reads as a sapling-dot, not a button
    hr = rad * 0.32
    d.ellipse([cx - rad * 0.45 - hr, cy - rad * 0.45 - hr, cx - rad * 0.45 + hr, cy - rad * 0.45 + hr], fill=(255, 255, 240, int(alpha * 0.45)))


def iter_frames(dur: float, lines: list[dict], bg_path: Path, fps: int = 24) -> Iterator[Image.Image]:
    total = max(24, int(round(dur * fps)))
    L0 = float(lines[0]["start"]) if lines else 1.9
    L1 = float(lines[-1]["end"]) if lines else dur - 1.0
    S = max(1.0, L1 - L0)

    g0, g1 = 0.10, max(0.5, L0 * 0.48)          # green rows grow
    o0, o1 = g1 + 0.05, max(g1 + 0.5, L0 - 0.05)  # orange slides in
    r1_0, r1_1 = L0, L0 + 0.33 * S
    r2_0, r2_1 = r1_1, L0 + 0.62 * S
    cas0, cas1 = r2_1, L0 + 0.92 * S

    base = _build_background(bg_path)
    f_lbl = _font(22)
    f_eq = _font(24)
    f_cap = _font(30)

    for fi in range(total):
        t = fi / fps
        hi = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(hi)

        # Row glow highlights
        def glow_row(r: int, strength: float):
            if strength <= 0:
                return
            x0 = (GRID_X0 - 8) * SS
            x1 = (GRID_X0 + GRID_W + 8) * SS
            y0 = (GRID_Y0 + r * CELL + 2) * SS
            y1 = (GRID_Y0 + (r + 1) * CELL - 2) * SS
            d.rounded_rectangle([x0, y0, x1, y1], radius=14 * SS, fill=GLOW + (int(150 * strength),))

        def window(a: float, b: float, fade: float = 0.25) -> float:
            if t < a or t > b:
                return 0.0
            return min(1.0, (t - a) / fade, (b - t) / fade)

        glow_row(0, window(r1_0, r1_1))
        glow_row(1, window(r2_0, r2_1))
        if cas0 <= t:
            for r in range(ROWS):
                rt = cas0 + (cas1 - cas0) * r / ROWS
                glow_row(r, 0.45 * window(rt, rt + 0.55, 0.2))

        # Green staircase (row r has r+1 dots), rows grow top-down
        for r in range(ROWS):
            rt = g0 + (g1 - g0) * r / ROWS
            a = _ease((t - rt) / 0.22)
            if a <= 0:
                continue
            for c in range(r + 1):
                cx, cy = _cell_center(r, c)
                _draw_dot(d, cx, cy, GREEN, GREEN_RIM, int(255 * a), 0.7 + 0.3 * a)

        # Orange flipped staircase (row r has 12 - r dots at cols r+1..12), slides in from right
        if t >= o0:
            u = _ease((t - o0) / (o1 - o0))
            off = (1.0 - u) * 520
            alpha = int(255 * min(1.0, 0.25 + u * 1.5))
            for r in range(ROWS):
                for c in range(r + 1, COLS):
                    cx, cy = _cell_center(r, c)
                    _draw_dot(d, cx + off, cy, ORANGE, ORANGE_RIM, alpha)

        frame = Image.alpha_composite(base, hi.resize((W, H), Image.Resampling.LANCZOS))
        # Mask anything that slid beyond the paper panel during the slide-in
        fd = ImageDraw.Draw(frame)

        # Row labels at right
        lx = GRID_X0 + GRID_W + 22

        def row_label(r: int, text: str, alpha: float, color=INK):
            if alpha <= 0:
                return
            cy = GRID_Y0 + r * CELL + CELL / 2
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((lx, cy), text, font=f_lbl, fill=color + (int(255 * alpha),), anchor="lm")
            frame.alpha_composite(lay)

        if t >= r1_0:
            a = _ease((t - r1_0) / 0.3)
            row_label(0, "1 + 12 = 13" if t < cas0 else "13", a)
        if t >= r2_0:
            a = _ease((t - r2_0) / 0.3)
            row_label(1, "2 + 11 = 13" if t < cas0 else "13", a)
        if t >= cas0:
            for r in range(2, ROWS):
                rt = cas0 + (cas1 - cas0) * r / ROWS
                row_label(r, "13", _ease((t - rt) / 0.25))

        # Closing caption
        if t >= L1 - 0.2:
            a = _ease((t - (L1 - 0.2)) / 0.4)
            cap = "12 rows of 13"
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text(((PANEL_RECT[0] + PANEL_RECT[2]) // 2, GRID_Y0 + GRID_H + 28), cap,
                                     font=f_cap, fill=INK + (int(255 * a),), anchor="mm")
            frame.alpha_composite(lay)

        # Keep the panel edges clean: re-clip anything outside the paper panel to the background
        yield _clip_to_panel(frame, base).convert("RGB")


_PANEL_MASK: Image.Image | None = None


def _clip_to_panel(frame: Image.Image, base: Image.Image) -> Image.Image:
    global _PANEL_MASK
    if _PANEL_MASK is None:
        m = Image.new("L", (W, H), 0)
        x0, y0, x1, y1 = PANEL_RECT
        ImageDraw.Draw(m).rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=22, fill=255)
        _PANEL_MASK = m
    return Image.composite(frame, base, _PANEL_MASK)


if __name__ == "__main__":
    import sys

    proj = Path(__file__).resolve().parent.parent
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/flip_preview")
    out.mkdir(parents=True, exist_ok=True)
    demo_lines = [{"start": 1.9, "end": 8.4}]
    frames = list(iter_frames(9.6, demo_lines, proj / "assets" / "scenes" / "scene_v10.jpg"))
    for sec in (0.5, 1.2, 1.7, 2.6, 4.6, 6.6, 8.0, 9.4):
        frames[min(len(frames) - 1, int(sec * 24))].save(out / f"flip_{sec:04.1f}s.jpg", quality=90)
    print(f"Saved previews to {out}")

#!/usr/bin/env python3
"""Starter template for rendering silky-smooth sub-pixel 720p 24fps storybook cartoons
(parallelized across CPU cores) with:
  - Floating-point sub-pixel Pillow AFFINE camera drift (zero `ffmpeg zoompan` shake)
  - Optional multi-shot splits per scene (`subshots` in storyboard.json or SUBSHOT_PLANS)
  - Content-aware non-occluding caption & optional educational badge placement (`smart_layout.py`)
  - Sidechain-ducked instrumental BGM with vocal-clarity EQ (`-3.5 dB @ 2.2 kHz`)
  - True 2-pass VBR `< 20 MB` shareable MP4 encode (sharp from Frame 1) + HQ 720p master

Usage:
  python3 scripts/render_storybook.py --scenes all
  python3 scripts/render_storybook.py --scenes 1-4 --out output/preview.mp4
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
import os
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import smart_layout as sl

PROJECT_DIR = SCRIPT_DIR.parent
STORYBOARD_PATH = PROJECT_DIR / "storyboard.json"
TIMINGS_PATH = PROJECT_DIR / "assets" / "audio" / "timings.json"
BGM_PATH = PROJECT_DIR / "assets" / "audio" / "bgm.wav"
SCENES_DIR = PROJECT_DIR / "assets" / "scenes"
OUTPUT_DIR = PROJECT_DIR / "output"

W, H = 1280, 720
FPS = 24

# Optional multi-shot visual splits (fractions of scene duration timed to narration beats).
# You can either define `"subshots": [["scene_02a.jpg", "zoom_in_gentle", 0.45], ...]` inside
# each scene in `storyboard.json` OR add entries here.
SUBSHOT_PLANS: dict[str, list[tuple[str, str, float]]] = {
    # "scene_02": [
    #     ("scene_02a.jpg", "zoom_in_gentle", 0.48),
    #     ("scene_02b.jpg", "zoom_in_slow", 0.52),
    # ],
}

# Optional programmatic educational / concept overlay badges timed to fractions of a scene.
# You can either define `"overlay_cards": [["3 × 5 = 15", "Discovery", 0.30, 0.92]]` inside
# each scene in `storyboard.json` OR add entries here.
OVERLAY_CARDS: dict[str, list[tuple[str, str, float, float]]] = {
    # "scene_05": [("3 × 5 = 15", "Key Idea", 0.30, 0.92)],
}


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def make_overlay_badge_png(headline: str, label: str, out_png: Path, zone: str = "bottom_right"):
    """Draw a framed storybook chalkboard/callout badge placed in a non-occluding zone."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    eq_font = load_font(25, bold=True)
    lbl_font = load_font(17, bold=False)

    eb = draw.textbbox((0, 0), headline, font=eq_font)
    ew, eh = eb[2] - eb[0], eb[3] - eb[1]
    lb = draw.textbbox((0, 0), label, font=lbl_font)
    lw, lh = lb[2] - lb[0], lb[3] - lb[1]

    pad_x, pad_y = 20, 12
    inner_w = max(ew, lw) + pad_x * 2
    inner_h = lh + eh + 9 + pad_y * 2
    frame_t = 8
    total_w = inner_w + frame_t * 2
    total_h = inner_h + frame_t * 2

    xm, ym, _ = sl.BADGE_ZONES.get(zone, ("right", "bottom", 0.0))
    x0, y0, x1, y1 = sl.place_rect(total_w, total_h, xm, ym, margin_x=28, margin_y=18)

    draw.rounded_rectangle([x0 + 4, y0 + 5, x1 + 4, y1 + 5], radius=14, fill=(10, 6, 3, 120))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(158, 104, 54, 245), outline=(92, 54, 24, 255), width=3)
    ix0, iy0, ix1, iy1 = x0 + frame_t, y0 + frame_t, x1 - frame_t, y1 - frame_t
    draw.rounded_rectangle([ix0, iy0, ix1, iy1], radius=9, fill=(36, 42, 40, 242), outline=(210, 185, 140, 90), width=1)

    lx = ix0 + (inner_w - lw) // 2
    ly = iy0 + pad_y - 2
    draw.text((lx, ly), label, font=lbl_font, fill=(244, 208, 138, 245))

    ex = ix0 + (inner_w - ew) // 2
    ey = ly + lh + 8
    draw.text((ex + 1, ey + 1), headline, font=eq_font, fill=(15, 18, 17, 190))
    draw.text((ex, ey), headline, font=eq_font, fill=(252, 250, 242, 255))

    img.save(out_png)


def make_title_overlay(title: str, subtitle: str, out_png: Path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    title_font = load_font(52, bold=True)
    sub_font = load_font(28, bold=False)

    tb = draw.textbbox((0, 0), title, font=title_font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    sb = draw.textbbox((0, 0), subtitle, font=sub_font)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]

    pad_x, pad_y = 44, 24
    box_w = max(tw, sw) + pad_x * 2
    box_h = th + sh + 18 + pad_y * 2
    x0 = (W - box_w) // 2
    y0 = 48

    draw.rounded_rectangle(
        [x0, y0, x0 + box_w, y0 + box_h],
        radius=24,
        fill=(46, 28, 14, 178),
        outline=(244, 206, 134, 225),
        width=3,
    )
    tx = (W - tw) // 2
    ty = y0 + pad_y - 4
    draw.text((tx + 2, ty + 2), title, font=title_font, fill=(20, 12, 5, 200))
    draw.text((tx, ty), title, font=title_font, fill=(255, 245, 222, 255))

    sx = (W - sw) // 2
    sy = ty + th + 16
    draw.text((sx, sy), subtitle, font=sub_font, fill=(246, 214, 148, 255))
    img.save(out_png)


def make_subtitle_png(text: str, speaker: str, out_png: Path, zone: str = "top_center"):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wrap_chars, xm, ym, _ = sl.SUBTITLE_ZONES.get(zone, (68, "center", "top", 0.0))
    font = load_font(24 if wrap_chars >= 60 else 22, bold=False)
    prefix = "" if speaker == "Narrator" else f"{speaker}: "
    wrapped = textwrap.wrap(prefix + text, width=wrap_chars)
    max_lines = 3 if wrap_chars >= 60 else 4
    if len(wrapped) > max_lines:
        wrapped = textwrap.wrap(prefix + text, width=wrap_chars + 12)[:max_lines]

    line_heights = []
    max_w = 0
    for line in wrapped:
        bb = draw.textbbox((0, 0), line, font=font)
        max_w = max(max_w, bb[2] - bb[0])
        line_heights.append(bb[3] - bb[1])

    line_gap = 7
    total_h = sum(line_heights) + line_gap * max(0, len(wrapped) - 1)
    pad_x, pad_y = 24, 13
    max_box_w = (W - 72) if xm == "center" else 560
    box_w = min(max_box_w, max_w + pad_x * 2)
    box_h = total_h + pad_y * 2

    x0, y0, x1, y1 = sl.place_rect(box_w, box_h, xm, ym, margin_x=26, margin_y=16)

    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=16,
        fill=(32, 20, 10, 192),
        outline=(235, 198, 132, 165),
        width=2,
    )

    cur_y = y0 + pad_y - 2
    for idx, line in enumerate(wrapped):
        bb = draw.textbbox((0, 0), line, font=font)
        lw = bb[2] - bb[0]
        lx = x0 + (box_w - lw) // 2
        draw.text((lx + 2, cur_y + 2), line, font=font, fill=(12, 8, 4, 210))
        draw.text((lx, cur_y), line, font=font, fill=(255, 248, 232, 255))
        cur_y += line_heights[idx] + line_gap

    img.save(out_png)


def _sample_subpixel_frame(im: Image.Image, motion: str, f: int, frames: int) -> Image.Image:
    iw, ih = im.size
    base_scale = max(W / iw, H / ih)
    t = f / max(1, frames - 1)
    u = 0.5 - 0.5 * math.cos(math.pi * t)

    if motion == "zoom_out_warm":
        zoom = 1.055 - 0.055 * u
        cx, cy = 0.5, 0.5
    elif motion == "pan_left_to_right":
        zoom = 1.055
        cx, cy = 0.475 + 0.05 * u, 0.5
    elif motion == "pan_right":
        zoom = 1.055
        cx, cy = 0.525 - 0.05 * u, 0.5
    elif motion == "pan_down_reveal":
        zoom = 1.055
        cx, cy = 0.5, 0.475 + 0.05 * u
    else:
        zoom = 1.00 + 0.055 * u
        cx, cy = 0.5, 0.5

    scale = base_scale * zoom
    inv_s = 1.0 / scale
    tx = min(max(0.0, cx * iw - (W / 2.0) * inv_s), max(0.0, iw - W * inv_s))
    ty = min(max(0.0, cy * ih - (H / 2.0) * inv_s), max(0.0, ih - H * inv_s))

    return im.transform(
        (W, H),
        Image.Transform.AFFINE,
        (inv_s, 0.0, tx, 0.0, inv_s, ty),
        resample=Image.Resampling.BICUBIC,
    )


def get_subshot_schedule(scene: dict, dur: float) -> list[tuple[Path, str, float, float, int]]:
    """Return list of (img_path, motion, t_start, t_end, frame_count) covering [0, dur]."""
    sid = scene["id"]
    default_motion = scene.get("motion", "zoom_in_gentle")
    total_frames = max(24, int(round(dur * FPS)))

    plan = scene.get("subshots") or SUBSHOT_PLANS.get(sid)
    normalized_plan: list[tuple[str, str, float]] = []
    if plan:
        for item in plan:
            if isinstance(item, dict):
                normalized_plan.append((
                    item.get("image", f"{item['id']}.jpg"),
                    item.get("motion", default_motion),
                    float(item.get("fraction", 1.0 / len(plan))),
                ))
            else:
                normalized_plan.append((str(item[0]), str(item[1]), float(item[2])))

    if normalized_plan and all((SCENES_DIR / img_name).exists() for img_name, _, _ in normalized_plan):
        shots = []
        allocated = 0
        for idx, (img_name, mot, frac) in enumerate(normalized_plan):
            f_cnt = (total_frames - allocated) if idx == len(normalized_plan) - 1 else max(12, int(round(total_frames * frac)))
            t0 = allocated / FPS
            allocated += f_cnt
            t1 = dur if idx == len(normalized_plan) - 1 else (allocated / FPS)
            shots.append((SCENES_DIR / img_name, mot, t0, t1, f_cnt))
        return shots

    img_name = scene.get("image", f"{sid}.jpg")
    return [(SCENES_DIR / img_name, default_motion, 0.0, dur, total_frames)]


def render_visual_track(
    ffmpeg_bin: str,
    sid: str,
    shots: list[tuple[Path, str, float, float, int]],
    out_mp4: Path,
    dissolve_frames: int = 0,
):
    """Render single-shot or multi-subshot silky sub-pixel base video."""
    cmd = [
        ffmpeg_bin, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "22", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    loaded = [(Image.open(p).convert("RGB"), mot, f_cnt) for p, mot, _, _, f_cnt in shots]
    df = dissolve_frames if len(loaded) > 1 else 0

    for s_idx, (im, mot, f_cnt) in enumerate(loaded):
        for f in range(f_cnt):
            frame = _sample_subpixel_frame(im, mot, f, f_cnt)
            if df and s_idx < len(loaded) - 1 and f >= f_cnt - df:
                alpha = (f - (f_cnt - df) + 1) / (df + 1)
                next_im, next_mot, next_cnt = loaded[s_idx + 1]
                next_frame = _sample_subpixel_frame(next_im, next_mot, 0, next_cnt)
                frame = Image.blend(frame, next_frame, alpha)
            proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    err = proc.stderr.read() if proc.stderr else b""
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on {sid}: {err.decode(errors='ignore')[-400:]}")


def _split_interval_by_subshots(
    t0: float,
    t1: float,
    subshot_zones: list[tuple[float, float, str, str | None]],
    pick_badge: bool = False,
) -> list[tuple[float, float, str]]:
    """Split [t0, t1] across subshots and merge adjacent spans that share the exact same zone."""
    spans: list[tuple[float, float, str]] = []
    for st0, st1, sz, bz in subshot_zones:
        ov0 = max(t0, st0)
        ov1 = min(t1, st1)
        if ov1 - ov0 > 0.08:
            z = (bz or "bottom_right") if pick_badge else sz
            if spans and spans[-1][2] == z and abs(spans[-1][1] - ov0) < 0.05:
                spans[-1] = (spans[-1][0], ov1, z)
            else:
                spans.append((ov0, ov1, z))
    return spans


def render_scene_worker(args_tuple) -> tuple[str, Path, float]:
    ffmpeg_bin, scene, timing, tmp_dir_str, storyboard, is_first, is_last = args_tuple
    tmp_dir = Path(tmp_dir_str)
    sid = scene["id"]
    dur = float(timing["duration_sec"])

    audio_path = PROJECT_DIR / timing["wav"]
    out_mp4 = tmp_dir / f"{sid}_rendered.mp4"
    base_mp4 = tmp_dir / f"{sid}_base.mp4"

    shots = get_subshot_schedule(scene, dur)
    dissolve_frames = int(scene.get("subshot_dissolve_frames", 10 if is_last else 0))
    render_visual_track(ffmpeg_bin, sid, shots, base_mp4, dissolve_frames=dissolve_frames)

    # Resolve smart non-occluding (sub_zone, badge_zone) for each subshot in this scene
    cards = scene.get("overlay_cards") or OVERLAY_CARDS.get(sid, [])
    subshot_zones: list[tuple[float, float, str, str | None]] = []
    for img_path, _, st0, st1, _ in shots:
        has_badge = any(not (c[3] * dur <= st0 + 0.15 or c[2] * dur >= st1 - 0.15) for c in cards)
        has_title = is_first and st0 < 5.7 and bool(storyboard.get("title"))
        sz, bz = sl.get_zones_for_subshot(img_path, has_badge=has_badge, has_top_title=has_title)
        subshot_zones.append((st0, st1, sz, bz))

    overlay_inputs = ["-i", str(base_mp4), "-i", str(audio_path)]
    filters = []
    cur_v = "[0:v]"
    in_idx = 2

    if is_first and storyboard.get("title"):
        title_png = tmp_dir / "title_overlay.png"
        make_title_overlay(storyboard["title"], storyboard.get("subtitle", ""), title_png)
        overlay_inputs.extend(["-loop", "1", "-i", str(title_png)])
        filters.append(f"[{in_idx}:v]format=rgba,fade=t=in:st=0.3:d=0.8:alpha=1,fade=t=out:st=4.8:d=0.9:alpha=1[ttl]")
        filters.append(f"{cur_v}[ttl]overlay=0:0:shortest=1[v_ttl]")
        cur_v = "[v_ttl]"
        in_idx += 1

    for b_idx, (headline_txt, lbl_txt, f_start, f_end) in enumerate(cards):
        bt0 = round(dur * f_start, 2)
        bt1 = round(dur * f_end, 2)
        for sp_idx, (sp0, sp1, bzone) in enumerate(_split_interval_by_subshots(bt0, bt1, subshot_zones, pick_badge=True)):
            b_png = tmp_dir / f"{sid}_badge_{b_idx}_{sp_idx}.png"
            make_overlay_badge_png(headline_txt, lbl_txt, b_png, zone=bzone)
            fd = min(0.30, max(0.12, (sp1 - sp0) * 0.2))
            overlay_inputs.extend(["-loop", "1", "-i", str(b_png)])
            b_lbl = f"[bcard_{b_idx}_{sp_idx}]"
            next_v = f"[v_b_{b_idx}_{sp_idx}]"
            filters.append(
                f"[{in_idx}:v]format=rgba,fade=t=in:st={sp0:.2f}:d={fd:.2f}:alpha=1,"
                f"fade=t=out:st={max(sp0 + fd, sp1 - fd):.2f}:d={fd:.2f}:alpha=1{b_lbl}"
            )
            filters.append(f"{cur_v}{b_lbl}overlay=0:0:shortest=1{next_v}")
            cur_v = next_v
            in_idx += 1

    for l_idx, line in enumerate(timing.get("lines", [])):
        txt = line["text"]
        spk = line["speaker"]
        t_start = float(line["start"])
        t_end = float(line["end"])
        span = max(1.0, t_end - t_start)

        words = txt.split()
        chunks, buf = [], []
        for w in words:
            if sum(len(x) + 1 for x in buf) + len(w) > 115 and buf:
                chunks.append(" ".join(buf))
                buf = [w]
            else:
                buf.append(w)
        if buf:
            chunks.append(" ".join(buf))

        total_chars = max(1, sum(len(c) for c in chunks))
        c_cursor = t_start
        for c_idx, chunk in enumerate(chunks):
            c_dur = span * (len(chunk) / total_chars)
            c_end = min(dur - 0.15, c_cursor + c_dur)
            speaker_tag = spk if c_idx == 0 else "Narrator"
            for sp_idx, (sp0, sp1, szone) in enumerate(_split_interval_by_subshots(c_cursor, c_end, subshot_zones, pick_badge=False)):
                sub_png = tmp_dir / f"{sid}_sub_{l_idx}_{c_idx}_{sp_idx}.png"
                make_subtitle_png(chunk, speaker_tag, sub_png, zone=szone)
                overlay_inputs.extend(["-i", str(sub_png)])
                next_v = f"[v_s_{l_idx}_{c_idx}_{sp_idx}]"
                filters.append(f"{cur_v}[{in_idx}:v]overlay=0:0:enable='between(t,{sp0:.2f},{sp1:.2f})'{next_v}")
                cur_v = next_v
                in_idx += 1
            c_cursor = c_end

    fade_in = float(scene.get("fade_in", 0.25))
    fade_out = float(scene.get("fade_out", 1.40 if is_last else 0.25))
    fade_chain = f"fade=t=in:st=0:d={fade_in:.2f},fade=t=out:st={max(0.0, dur - fade_out):.2f}:d={fade_out:.2f},format=yuv420p"
    final_v = "[vout]"
    if filters:
        filters.append(f"{cur_v}{fade_chain}{final_v}")
        cmd2 = [
            ffmpeg_bin, "-y",
            *overlay_inputs,
            "-filter_complex", ";".join(filters),
            "-map", final_v, "-map", "1:a",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
            "-shortest",
            str(out_mp4),
        ]
    else:
        cmd2 = [
            ffmpeg_bin, "-y",
            "-i", str(base_mp4), "-i", str(audio_path),
            "-vf", fade_chain,
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
            "-shortest",
            str(out_mp4),
        ]
    subprocess.run(cmd2, check=True, capture_output=True)
    return sid, out_mp4, dur


def stitch_scenes(ffmpeg_bin: str, scene_mp4s: list[Path], durations: list[float], out_mp4: Path, slug: str):
    total_dur = sum(durations)
    concat_list = out_mp4.parent / "_concat_list.txt"
    concat_list.write_text("\n".join(f"file '{p.resolve()}'" for p in scene_mp4s) + "\n", encoding="utf-8")
    raw_concat = out_mp4.parent / "_raw_concat.mp4"
    hq_master = out_mp4.parent / f"{slug}_hq_master_720p.mp4"
    try:
        subprocess.run(
            [ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(raw_concat)],
            check=True,
            capture_output=True,
        )
        if BGM_PATH.exists():
            mix_fg = (
                "[0:a]volume=1.08,asplit=2[narr][narr_sc];"
                f"[1:a]atrim=0:{total_dur:.2f},afade=t=in:st=0:d=1.5,afade=t=out:st={max(0.0, total_dur - 2.4):.2f}:d=2.4,"
                "equalizer=f=2200:t=q:w=1.2:g=-3.5,volume=0.16[bgm_raw];"
                "[bgm_raw][narr_sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=450[bgm_ducked];"
                "[narr][bgm_ducked]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[afinal]"
            )
            subprocess.run(
                [
                    ffmpeg_bin, "-y",
                    "-i", str(raw_concat), "-i", str(BGM_PATH),
                    "-filter_complex", mix_fg,
                    "-map", "0:v", "-map", "[afinal]",
                    "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
                    "-movflags", "+faststart",
                    str(hq_master),
                ],
                check=True,
                capture_output=True,
            )
        else:
            subprocess.run(
                [ffmpeg_bin, "-y", "-i", str(raw_concat), "-c", "copy", "-movflags", "+faststart", str(hq_master)],
                check=True,
                capture_output=True,
            )
        print(f"Saved crisp HQ 720p master ({hq_master.stat().st_size / (1024*1024):.1f} MB) -> {hq_master}", flush=True)

        # True 2-pass VBR encode for <20 MB shareable copy (NO tight VBV buffer choke -> sharp from Frame 1!)
        a_kbps = 96
        target_total_kbps = int((18.4 * 8192) / max(60.0, total_dur))
        v_kbps = max(240, target_total_kbps - a_kbps)
        with tempfile.TemporaryDirectory() as ptd:
            passlog = str(Path(ptd) / "x264_2pass")
            print(f"Running 2-pass VBR ({v_kbps}k video + {a_kbps}k AAC) for crisp <20MB output...", flush=True)
            subprocess.run(
                [
                    ffmpeg_bin, "-y", "-i", str(hq_master),
                    "-c:v", "libx264", "-preset", "medium", "-tune", "animation",
                    "-b:v", f"{v_kbps}k", "-qcomp", "0.85", "-rc-lookahead", "60",
                    "-profile:v", "main", "-level", "3.1", "-pix_fmt", "yuv420p",
                    "-pass", "1", "-passlogfile", passlog,
                    "-an", "-f", "mp4", "/dev/null",
                ],
                check=True,
                capture_output=True,
            )
            subprocess.run(
                [
                    ffmpeg_bin, "-y", "-i", str(hq_master),
                    "-c:v", "libx264", "-preset", "medium", "-tune", "animation",
                    "-b:v", f"{v_kbps}k", "-qcomp", "0.85", "-rc-lookahead", "60",
                    "-profile:v", "main", "-level", "3.1", "-pix_fmt", "yuv420p",
                    "-pass", "2", "-passlogfile", passlog,
                    "-c:a", "aac", "-b:a", f"{a_kbps}k", "-ar", "44100",
                    "-movflags", "+faststart",
                    str(out_mp4),
                ],
                check=True,
                capture_output=True,
            )
    finally:
        for tmp in (concat_list, raw_concat):
            if tmp.exists():
                tmp.unlink()
    print(f"Rendered crisp <20MB video ({total_dur:.1f}s, {out_mp4.stat().st_size / (1024*1024):.2f} MB) -> {out_mp4}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenes", default="all", help="e.g. '1-5' or 'all'")
    parser.add_argument("--out", default="", help="Output MP4 path")
    parser.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 2))
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    storyboard = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    timings = json.loads(TIMINGS_PATH.read_text(encoding="utf-8"))
    all_scenes = storyboard["scenes"]
    slug = storyboard.get("slug", "storybook")

    if args.scenes == "all":
        selected = all_scenes
    else:
        lo, hi = [int(x) for x in args.scenes.split("-")]
        selected = all_scenes[lo - 1 : hi]

    first_id = all_scenes[0]["id"] if all_scenes else ""
    last_id = all_scenes[-1]["id"] if all_scenes else ""
    out_path = Path(args.out) if args.out else OUTPUT_DIR / f"{slug}_under20mb_720p.mp4"

    with tempfile.TemporaryDirectory() as td:
        jobs = [
            (ffmpeg_bin, s, timings[s["id"]], td, storyboard, s["id"] == first_id, s["id"] == last_id)
            for s in selected
        ]
        results = {}
        print(f"Rendering {len(jobs)} scenes across {args.workers} parallel workers...", flush=True)
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futs = {pool.submit(render_scene_worker, job): job[1]["id"] for job in jobs}
            for fut in as_completed(futs):
                sid, mp4, dur = fut.result()
                results[sid] = (mp4, dur)
                print(f"  [Done] {sid} ({dur:.1f}s)", flush=True)

        ordered_mp4s = [results[s["id"]][0] for s in selected]
        ordered_durs = [results[s["id"]][1] for s in selected]
        print(f"Stitching {len(ordered_mp4s)} scenes with sidechain-ducked BGM...", flush=True)
        stitch_scenes(ffmpeg_bin, ordered_mp4s, ordered_durs, out_path, slug)


if __name__ == "__main__":
    main()

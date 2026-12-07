#!/usr/bin/env python3
"""Render the silky-smooth sub-pixel 720p 24fps storybook cartoon (parallelized across CPU cores)
with dynamic multi-shot coverage (wide + close-ups + imagination cutaways), title card,
read-along subtitles, en-IN Gemini 3.8 Flash TTS, and sidechain-ducked Lyria 3.5 morning raga BGM."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
import os
import subprocess
import tempfile
import textwrap
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

PROJECT_DIR = Path(__file__).resolve().parent.parent
STORYBOARD_PATH = PROJECT_DIR / "storyboard.json"
TIMINGS_PATH = PROJECT_DIR / "assets" / "audio" / "timings.json"
BGM_PATH = PROJECT_DIR / "assets" / "audio" / "bgm_coastal.wav"
SCENES_DIR = PROJECT_DIR / "assets" / "scenes"
OUTPUT_DIR = PROJECT_DIR / "output"

W, H = 1280, 720
FPS = 24

# Dynamic multi-shot visual splits (fractions of scene duration timed to narration beats)
SUBSHOT_PLANS = {
    "scene_06": [("scene_06a.jpg", "zoom_in_gentle", 0.45), ("scene_06b.jpg", "zoom_in_gentle", 0.55)],
    "scene_07": [("scene_07a.jpg", "zoom_in_gentle", 0.48), ("scene_07b.jpg", "zoom_in_gentle", 0.52)],
    "scene_08": [
        ("scene_08a.jpg", "zoom_in_gentle", 0.44),
        ("scene_08b.jpg", "zoom_in_gentle", 0.56),
    ],
    "scene_12": [
        ("scene_12.jpg", "zoom_in_gentle", 0.32),
        ("scene_12b.jpg", "zoom_in_slow", 0.32),
        ("scene_12c.jpg", "zoom_in_gentle", 0.36),
    ],
    "scene_15": [
        ("scene_15.jpg", "zoom_in_gentle", 0.28),
        ("scene_15a.jpg", "zoom_in_slow", 0.36),
        ("scene_15b.jpg", "zoom_out_warm", 0.36),
    ],
    "scene_16": [
        ("scene_16.jpg", "zoom_in_gentle", 0.54),
        ("scene_16b.jpg", "zoom_in_slow", 0.46),
    ],
    "scene_17": [
        ("scene_17a.jpg", "pan_left_to_right", 0.48),
        ("scene_17.jpg", "zoom_in_gentle", 0.52),
    ],
}

# Crisp wooden-framed chalkboard slate math cards timed to the story's multiplication beats
MATH_SLATE_CARDS = {
    "scene_07": [("3 × 5 = ?", "Middle Class Sum", 0.30, 0.92)],
    "scene_08": [("3 × 5 = 15", "Bindi's Row", 0.52, 0.95)],
    "scene_15": [("5 rows × 6 trees = 30 trees", "West Chikoo Plot", 0.30, 0.96)],
    "scene_16": [("30 trees × 4 baskets = 120 baskets", "Harvest Count", 0.24, 0.96)],
    "scene_17": [
        ("8 workers × 15 baskets = 120 baskets", "One-Day Harvest", 0.08, 0.50),
        ("5 × 6 = 30   •   30 × 4 = 120   •   8 × 15 = 120", "Anandi's Orchard Math", 0.52, 0.96),
    ],
}


def make_math_slate_png(equation: str, label: str, out_png: Path):
    """Draw a charming wooden-framed black chalkboard slate (pati) badge in the upper-right corner."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    eq_font = load_font(30, bold=True)
    lbl_font = load_font(19, bold=False)

    eb = draw.textbbox((0, 0), equation, font=eq_font)
    ew, eh = eb[2] - eb[0], eb[3] - eb[1]
    lb = draw.textbbox((0, 0), label, font=lbl_font)
    lw, lh = lb[2] - lb[0], lb[3] - lb[1]

    pad_x, pad_y = 28, 18
    inner_w = max(ew, lw) + pad_x * 2
    inner_h = lh + eh + 12 + pad_y * 2
    frame_t = 10

    x1 = W - 36
    x0 = x1 - (inner_w + frame_t * 2)
    y0 = 32
    y1 = y0 + inner_h + frame_t * 2

    # Drop shadow
    draw.rounded_rectangle([x0 + 4, y0 + 5, x1 + 4, y1 + 5], radius=16, fill=(10, 6, 3, 120))
    # Warm teak wooden slate frame
    draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(158, 104, 54, 245), outline=(92, 54, 24, 255), width=3)
    # Dark charcoal chalkboard interior
    ix0, iy0, ix1, iy1 = x0 + frame_t, y0 + frame_t, x1 - frame_t, y1 - frame_t
    draw.rounded_rectangle([ix0, iy0, ix1, iy1], radius=10, fill=(36, 42, 40, 242), outline=(210, 185, 140, 90), width=1)

    # Small warm gold label + crisp chalk-white equation
    lx = ix0 + (inner_w - lw) // 2
    ly = iy0 + pad_y - 2
    draw.text((lx, ly), label, font=lbl_font, fill=(244, 208, 138, 245))

    ex = ix0 + (inner_w - ew) // 2
    ey = ly + lh + 10
    draw.text((ex + 1, ey + 1), equation, font=eq_font, fill=(15, 18, 17, 190))
    draw.text((ex, ey), equation, font=eq_font, fill=(252, 250, 242, 255))

    img.save(out_png)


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


def make_subtitle_png(text: str, speaker: str, out_png: Path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font = load_font(25, bold=False)
    prefix = "" if speaker == "Narrator" else f"{speaker}: "
    wrapped = textwrap.wrap(prefix + text, width=66)
    if len(wrapped) > 3:
        wrapped = textwrap.wrap(prefix + text, width=80)[:3]

    line_heights = []
    max_w = 0
    for line in wrapped:
        bb = draw.textbbox((0, 0), line, font=font)
        max_w = max(max_w, bb[2] - bb[0])
        line_heights.append(bb[3] - bb[1])

    line_gap = 8
    total_h = sum(line_heights) + line_gap * (len(wrapped) - 1)
    pad_x, pad_y = 28, 15
    box_w = min(W - 80, max_w + pad_x * 2)
    box_h = total_h + pad_y * 2
    x0 = (W - box_w) // 2
    y0 = H - box_h - 28

    draw.rounded_rectangle(
        [x0, y0, x0 + box_w, y0 + box_h],
        radius=18,
        fill=(32, 20, 10, 188),
        outline=(235, 198, 132, 160),
        width=2,
    )

    cur_y = y0 + pad_y - 2
    for idx, line in enumerate(wrapped):
        bb = draw.textbbox((0, 0), line, font=font)
        lw = bb[2] - bb[0]
        lx = (W - lw) // 2
        draw.text((lx + 2, cur_y + 2), line, font=font, fill=(12, 8, 4, 210))
        draw.text((lx, cur_y), line, font=font, fill=(255, 248, 232, 255))
        cur_y += line_heights[idx] + line_gap

    img.save(out_png)


def write_subpixel_frames(stdin, im: Image.Image, motion: str, frames: int):
    """Write silky-smooth floating-point sub-pixel BICUBIC frames for one shot."""
    iw, ih = im.size
    base_scale = max(W / iw, H / ih)

    for f in range(frames):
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
        else:  # gentle slow zoom-in
            zoom = 1.00 + 0.055 * u
            cx, cy = 0.5, 0.5

        scale = base_scale * zoom
        inv_s = 1.0 / scale
        tx = cx * iw - (W / 2.0) * inv_s
        ty = cy * ih - (H / 2.0) * inv_s
        tx = min(max(0.0, tx), max(0.0, iw - W * inv_s))
        ty = min(max(0.0, ty), max(0.0, ih - H * inv_s))

        frame = im.transform(
            (W, H),
            Image.Transform.AFFINE,
            (inv_s, 0.0, tx, 0.0, inv_s, ty),
            resample=Image.Resampling.BICUBIC,
        )
        stdin.write(frame.tobytes())


def render_visual_track(ffmpeg_bin: str, sid: str, default_motion: str, dur: float, out_mp4: Path):
    """Render single-shot or multi-subshot silky sub-pixel base video for a scene."""
    total_frames = max(24, int(round(dur * FPS)))

    plan = SUBSHOT_PLANS.get(sid)
    if plan and all((SCENES_DIR / img_name).exists() for img_name, _, _ in plan):
        shots = []
        allocated = 0
        for idx, (img_name, mot, frac) in enumerate(plan):
            f_cnt = (total_frames - allocated) if idx == len(plan) - 1 else max(12, int(round(total_frames * frac)))
            allocated += f_cnt
            shots.append((SCENES_DIR / img_name, mot, f_cnt))
    else:
        mot = "zoom_in_slow" if sid == "scene_01" else ("pan_left_to_right" if sid == "scene_02" else default_motion)
        shots = [(SCENES_DIR / f"{sid}.jpg", mot, total_frames)]

    cmd = [
        ffmpeg_bin, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    for img_path, mot, f_cnt in shots:
        im = Image.open(img_path).convert("RGB")
        write_subpixel_frames(proc.stdin, im, mot, f_cnt)

    proc.stdin.close()
    err = proc.stderr.read() if proc.stderr else b""
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on {sid}: {err.decode(errors='ignore')[-400:]}")


def render_scene_worker(args_tuple) -> tuple[str, Path, float]:
    ffmpeg_bin, scene, timing, tmp_dir_str, storyboard = args_tuple
    tmp_dir = Path(tmp_dir_str)
    sid = scene["id"]
    dur = float(timing["duration_sec"])

    audio_path = PROJECT_DIR / timing["wav"]
    out_mp4 = tmp_dir / f"{sid}_rendered.mp4"
    base_mp4 = tmp_dir / f"{sid}_base.mp4"

    render_visual_track(ffmpeg_bin, sid, scene.get("motion", "zoom_in_gentle"), dur, base_mp4)

    overlay_inputs = ["-i", str(base_mp4), "-i", str(audio_path)]
    filters = []
    cur_v = "[0:v]"
    in_idx = 2

    if sid == "scene_01":
        title_png = tmp_dir / "title_overlay.png"
        make_title_overlay(storyboard["title"], storyboard["subtitle"], title_png)
        overlay_inputs.extend(["-loop", "1", "-i", str(title_png)])
        filters.append(f"[{in_idx}:v]format=rgba,fade=t=in:st=0.3:d=0.8:alpha=1,fade=t=out:st=4.8:d=0.9:alpha=1[ttl]")
        filters.append(f"{cur_v}[ttl]overlay=0:0:shortest=1[v_ttl]")
        cur_v = "[v_ttl]"
        in_idx += 1

    if sid in MATH_SLATE_CARDS:
        for m_idx, (eq_txt, lbl_txt, f_start, f_end) in enumerate(MATH_SLATE_CARDS[sid]):
            m_png = tmp_dir / f"{sid}_math_{m_idx}.png"
            make_math_slate_png(eq_txt, lbl_txt, m_png)
            t0 = round(dur * f_start, 2)
            t1 = round(dur * f_end, 2)
            fd = 0.35
            overlay_inputs.extend(["-loop", "1", "-i", str(m_png)])
            m_lbl = f"[mcard_{m_idx}]"
            next_v = f"[v_m_{m_idx}]"
            filters.append(
                f"[{in_idx}:v]format=rgba,fade=t=in:st={t0}:d={fd}:alpha=1,fade=t=out:st={max(t0 + fd, t1 - fd):.2f}:d={fd}:alpha=1{m_lbl}"
            )
            filters.append(f"{cur_v}{m_lbl}overlay=0:0:shortest=1{next_v}")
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
            sub_png = tmp_dir / f"{sid}_sub_{l_idx}_{c_idx}.png"
            make_subtitle_png(chunk, spk if c_idx == 0 else "Narrator", sub_png)
            overlay_inputs.extend(["-i", str(sub_png)])
            next_v = f"[v_s_{l_idx}_{c_idx}]"
            filters.append(f"{cur_v}[{in_idx}:v]overlay=0:0:enable='between(t,{c_cursor:.2f},{c_end:.2f})'{next_v}")
            cur_v = next_v
            in_idx += 1
            c_cursor = c_end

    fade_chain = f"fade=t=in:st=0:d=0.30,fade=t=out:st={max(0.0, dur - 0.30):.2f}:d=0.30,format=yuv420p"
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


def stitch_scenes(ffmpeg_bin: str, scene_mp4s: list[Path], durations: list[float], out_mp4: Path):
    total_dur = sum(durations)
    concat_list = out_mp4.parent / "_concat_list.txt"
    concat_list.write_text("\n".join(f"file '{p.resolve()}'" for p in scene_mp4s) + "\n", encoding="utf-8")
    raw_concat = out_mp4.parent / "_raw_concat.mp4"
    hq_master = out_mp4.parent / "bordi_chikoo_storybook_hq_master_720p.mp4"
    try:
        subprocess.run(
            [ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(raw_concat)],
            check=True,
            capture_output=True,
        )
        mix_fg = (
            "[0:a]volume=1.08,asplit=2[narr][narr_sc];"
            f"[1:a]atrim=0:{total_dur:.2f},afade=t=in:st=0:d=1.5,afade=t=out:st={max(0.0, total_dur - 2.5):.2f}:d=2.5,"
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
        print(f"Saved crisp HQ 720p master ({hq_master.stat().st_size / (1024*1024):.1f} MB) -> {hq_master}", flush=True)

        # True 2-pass VBR encode for <20 MB shareable copy (NO tight VBV buffer choke -> sharp from Frame 1!)
        target_total_kbps = int((18.6 * 8192) / max(60.0, total_dur))
        v_kbps = max(240, target_total_kbps - 72)
        with tempfile.TemporaryDirectory() as ptd:
            passlog = str(Path(ptd) / "x264_2pass")
            print(f"Running 2-pass VBR ({v_kbps}k video + 72k AAC) for crisp <20MB output...", flush=True)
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
                    "-c:a", "aac", "-b:a", "72k", "-ar", "44100",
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

    if args.scenes == "all":
        selected = storyboard["scenes"]
    else:
        lo, hi = [int(x) for x in args.scenes.split("-")]
        selected = storyboard["scenes"][lo - 1 : hi]

    out_path = Path(args.out) if args.out else OUTPUT_DIR / "bordi_chikoo_storybook_final_share_720p.mp4"

    with tempfile.TemporaryDirectory() as td:
        jobs = [(ffmpeg_bin, s, timings[s["id"]], td, storyboard) for s in selected]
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
        print(f"Stitching {len(ordered_mp4s)} scenes with sidechain-ducked morning raga BGM...", flush=True)
        stitch_scenes(ffmpeg_bin, ordered_mp4s, ordered_durs, out_path)


if __name__ == "__main__":
    main()

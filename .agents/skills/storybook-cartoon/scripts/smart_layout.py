#!/usr/bin/env python3
"""Semantic + content-aware non-occluding layout solver for storybook captions and optional badges.

Supports:
  1. Cached semantic multimodal VLM zone selection (`assets/scenes/layout_zones.json`, generated via
     Gemini vision or audited during storyboard review) so faces, key props, diagrams, animals,
     thought bubbles, and dream clouds are never covered.
  2. Automatic computer-vision fallback (`get_zones_for_subshot`) when a shot is not yet cached.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

W, H = 1280, 720

SUBTITLE_ZONES = {
    # zone_name: (wrap_chars, x_mode, y_mode, aesthetic_bias)
    "top_center": (68, "center", "top", -0.16),
    "bottom_center": (68, "center", "bottom", 0.00),
    "top_left": (44, "left", "top", 0.08),
    "top_right": (44, "right", "top", 0.08),
    "bottom_left": (44, "left", "bottom", 0.14),
    "bottom_right": (44, "right", "bottom", 0.14),
}

BADGE_ZONES = {
    "bottom_right": ("right", "bottom", -0.22),
    "bottom_left": ("left", "bottom", -0.20),
    "bottom_center": ("center", "bottom", -0.20),
    "upper_left_sky": ("left", "below_top", -0.04),
    "upper_right_sky": ("right", "below_top", -0.04),
    "top_right": ("right", "top", 0.08),
    "top_left": ("left", "top", 0.08),
}
# Backwards-compatible alias for older scripts
MATH_ZONES = BADGE_ZONES


def place_rect(bw: int, bh: int, x_mode: str, y_mode: str, margin_x: int = 26, margin_y: int = 16) -> tuple[int, int, int, int]:
    if x_mode == "center":
        x0 = (W - bw) // 2
    elif x_mode == "left":
        x0 = margin_x
    else:
        x0 = W - bw - margin_x

    if y_mode == "top":
        y0 = margin_y
    elif y_mode == "below_top":
        y0 = 132
    else:
        y0 = H - bh - margin_y
    return (x0, y0, x0 + bw, y0 + bh)


def rects_overlap(a: tuple[int, int, int, int], b: tuple[int, int, int, int], pad: int = 14) -> bool:
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    return not (ax1 + pad <= bx0 or bx1 + pad <= ax0 or ay1 + pad <= by0 or by1 + pad <= ay0)


def _box_blur(arr: np.ndarray, radius: int) -> np.ndarray:
    im = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="L")
    im = im.filter(ImageFilter.BoxBlur(radius))
    return np.asarray(im, dtype=np.float32) / 255.0


def compute_importance_map(img_path: Path) -> np.ndarray:
    im = Image.open(img_path).convert("RGB")
    iw, ih = im.size
    scale = max(W / iw, H / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    im_crop = im.resize((nw, nh), Image.Resampling.BICUBIC).crop(((nw - W) // 2, (nh - H) // 2, (nw + W) // 2, (nh + H) // 2))
    rgb = np.asarray(im_crop, dtype=np.float32)
    gx = np.zeros((H, W), dtype=np.float32)
    gy = np.zeros((H, W), dtype=np.float32)
    gx[:, 1:-1] = np.mean(np.abs(rgb[:, 2:, :] - rgb[:, :-2, :]), axis=2)
    gy[1:-1, :] = np.mean(np.abs(rgb[2:, :, :] - rgb[:-2, :, :]), axis=2)
    grad = np.hypot(gx, gy)
    grad[:24, :] = 0
    grad[-24:, :] = 0
    grad[:, :24] = 0
    grad[:, -24:] = 0
    p90 = float(np.percentile(grad, 90)) + 1e-3
    return _box_blur(np.clip(grad / p90, 0.0, 2.0) / 2.0, 14)


def rect_cost(imp: np.ndarray, rect: tuple[int, int, int, int]) -> float:
    x0, y0, x1, y1 = max(0, rect[0]), max(0, rect[1]), min(W, rect[2]), min(H, rect[3])
    if x1 <= x0 or y1 <= y0:
        return 999.0
    patch = imp[y0:y1, x0:x1]
    return float(np.mean(patch)) + 0.65 * float(np.percentile(patch, 88))


def get_zones_for_subshot(
    img_path: Path,
    has_badge: bool = False,
    has_top_title: bool = False,
    cache_path: Path | None = None,
    has_math: bool | None = None,
) -> tuple[str, str | None]:
    """Return verified/VLM-cached (sub_zone, badge_zone) for img_path, or compute via CV fallback."""
    need_badge = has_badge if has_math is None else has_math
    cpath = cache_path or (img_path.parent / "layout_zones.json")
    if cpath.exists():
        data = json.loads(cpath.read_text(encoding="utf-8"))
        if img_path.name in data:
            entry = data[img_path.name]
            sz = entry.get("sub", "top_center")
            bz = (entry.get("badge") or entry.get("math")) if need_badge else None
            if has_top_title and sz.startswith("top"):
                sz = "bottom_center"
            if need_badge and not bz:
                bz = "bottom_right" if sz.startswith("top") else "top_right"
            return sz, bz

    # Offline CV fallback
    imp = compute_importance_map(img_path)
    tc_cost = 999.0 if has_top_title else (rect_cost(imp, place_rect(920, 88, "center", "top")) - 0.08)
    bc_cost = rect_cost(imp, place_rect(920, 88, "center", "bottom"))
    sz = "top_center" if tc_cost <= bc_cost else "bottom_center"
    if not need_badge:
        return sz, None
    srect = place_rect(920, 88, "center", "top" if sz == "top_center" else "bottom")
    best_b = "bottom_right" if sz == "top_center" else "top_right"
    best_bc = 1e9
    for bzname, (bxm, bym, bbias) in BADGE_ZONES.items():
        brect = place_rect(400, 96, bxm, bym)
        if rects_overlap(srect, brect, pad=14):
            continue
        bc = rect_cost(imp, brect) + bbias
        if bc < best_bc:
            best_bc = bc
            best_b = bzname
    return sz, best_b


def analyze_image_layout_vlm(client, img_path: Path, has_badge: bool = False) -> dict:
    """Use Gemini multimodal vision (`gemini-3.8-flash`) to pick non-occluding caption & badge zones."""
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    mime = "image/png" if img_path.suffix.lower() == ".png" else "image/jpeg"
    prompt = (
        "Analyze this 16:9 storybook illustration to place a subtitle bar (and optional educational badge) "
        "WITHOUT covering any character face/head, chalkboard/diagram, key story prop, animal, "
        "thought bubble, or dream cloud. Sky, upper foliage, dark ceilings, and bare floor "
        "strips are safe.\n"
        "Valid subtitle zones: top_center (preferred default if top strip is safe backdrop), bottom_center, "
        "top_left, top_right, bottom_left, bottom_right.\n"
        "Valid badge zones (must NOT overlap subtitle zone; prefer bottom_left/bottom_center/bottom_right "
        "or upper_left_sky/upper_right_sky when subtitle is at top): bottom_left, bottom_center, bottom_right, "
        "upper_left_sky, upper_right_sky, top_left, top_right.\n"
        f"Badge needed on this shot: {has_badge}.\n"
        'Return ONLY compact JSON: {"sub": "<zone>", "badge": "<zone_or_null>"}'
    )
    interaction = client.interactions.create(
        model="gemini-3.8-flash",
        input=[
            {"type": "image", "data": b64, "mime_type": mime},
            {"type": "text", "text": prompt},
        ],
    )
    txt = (interaction.output_text or "").strip().strip("`")
    if txt.startswith("json"):
        txt = txt[4:].strip()
    return json.loads(txt)

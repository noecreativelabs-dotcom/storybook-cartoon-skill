#!/usr/bin/env python3
"""Starter template for generating or revising 16:9 children's storybook illustrations
using Gemini Nano Banana 2.1 (`gemini-nano-banana-2.1`) via the google-genai Interactions API.

Key Tier 1 / Tier 2 practices baked in:
  - Multi-image reference chaining (`ref:<sheet>.jpg` and `scene:<master_shot>.jpg`)
  - Explicit scale, cast-count, eye-line, and prop-cleanliness prefix rules
  - Automatic resize + JPEG q88 optimization (< 1 MB) for instant remote IDE viewing

Usage:
  1. Adapt `STYLE_PREFIX` and `SCENE_SPECS` (or add `"refs"` and `"image_prompt"` fields to
     each scene in `storyboard.json` so this script reads them automatically).
  2. Run: `python3 scripts/generate_scenes_gemini.py [scene_01 scene_02a ...]`
"""

import base64
import json
import os
import sys
from io import BytesIO
from pathlib import Path

from google import genai
from PIL import Image

PROJECT_DIR = Path(__file__).resolve().parent.parent
STORYBOARD_PATH = PROJECT_DIR / "storyboard.json"
REF_DIR = PROJECT_DIR / "assets" / "references"
SCENES_DIR = PROJECT_DIR / "assets" / "scenes"
ENV_PATH = PROJECT_DIR / ".env"

# Adapt this global art-direction and continuity prefix for your story's world and style.
STYLE_PREFIX = (
    "16:9 children's picture-book watercolor-and-gouache illustration with warm expressive ink outlines. "
    "MANDATORY CONTINUITY GUIDELINES: "
    "1) REALISTIC SCALE: Enforce consistent real-world proportions in every frame (e.g., 7-foot doorways "
    "towering above children; consistent adult-to-child and sibling height ratios; realistic furniture and tree scale). "
    "2) NO DUPLICATE CHARACTERS OR PROPS: Never draw the same character or carried prop twice in one frame. "
    "3) CAST SEPARATION: Include ONLY the characters listed in the scene prompt. "
    "4) NATURAL POSES & EYE-LINES: Speaking characters face each other directly; seated characters rest "
    "comfortably on concrete furniture, mats, or stools. "
    "5) CONTINUITY: Strictly match character faces, hairstyles, outfits, palette, and camera scale from attached references. "
    "No text, no speech bubbles, no watermarks. "
)

# Optional inline scene specs (used if `storyboard.json` does not define `refs` / `image_prompt`).
# Prefix references with `ref:` (from assets/references/) or `scene:` (from assets/scenes/) for continuity chaining.
SCENE_SPECS: dict[str, dict] = {
    "scene_01": {
        "refs": ["ref:ref_children.jpg", "ref:ref_setting_main.jpg"],
        "prompt": (
            "Wide establishing shot introducing the main setting in warm morning light. "
            "Two children stand near the doorway at realistic child scale relative to the full-height door and room."
        ),
    },
    "scene_02a": {
        "refs": ["scene:scene_01.jpg", "ref:ref_children.jpg"],
        "prompt": (
            "CONTINUATION OF scene_01.jpg (KEEP EXACT SAME CAMERA DISTANCE, ROOM LAYOUT, AND CHARACTER SCALE). "
            "The older child turns LEFT toward the younger sibling with an excited grin, pointing at a storybook on the table."
        ),
    },
}


def load_api_key() -> str:
    for var in ("GEMINI_API_KEY", "GEMINI_API_KEY_BOOKMAKER", "GEMINI_BOOKMAKER_RAW_KEY"):
        if os.environ.get(var):
            return os.environ[var]
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("GEMINI_API_KEY not found in environment or .env")


def load_scene_specs() -> dict[str, dict]:
    """Load scene specs from storyboard.json when `image_prompt` is present, falling back to SCENE_SPECS."""
    specs = dict(SCENE_SPECS)
    if STORYBOARD_PATH.exists():
        sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
        for scene in sb.get("scenes", []):
            if scene.get("image_prompt"):
                specs[scene["id"]] = {
                    "refs": scene.get("refs", []),
                    "prompt": scene["image_prompt"],
                }
            for sub in scene.get("subshots", []):
                if isinstance(sub, dict) and sub.get("id") and sub.get("image_prompt"):
                    specs[sub["id"]] = {
                        "refs": sub.get("refs", []),
                        "prompt": sub["image_prompt"],
                    }
    return specs


def resolve_ref(ref_spec: str) -> Path:
    kind, name = ref_spec.split(":", 1)
    return (REF_DIR if kind == "ref" else SCENES_DIR) / name


def generate_one(client: genai.Client, sid: str, spec: dict, style_prefix: str):
    inputs = []
    for ref_spec in spec.get("refs", []):
        ref_path = resolve_ref(ref_spec)
        if not ref_path.exists():
            raise FileNotFoundError(f"Missing reference {ref_path} needed for {sid}")
        b64 = base64.b64encode(ref_path.read_bytes()).decode("ascii")
        mime = "image/png" if ref_path.suffix.lower() == ".png" else "image/jpeg"
        inputs.append({"type": "image", "data": b64, "mime_type": mime})
    inputs.append({"type": "text", "text": style_prefix + spec["prompt"]})

    print(f"[{sid}] Generating with {spec.get('refs', [])}...", flush=True)
    interaction = client.interactions.create(
        model="gemini-nano-banana-2.1",
        input=inputs,
        response_format={
            "type": "image",
            "aspect_ratio": "16:9",
            "image_size": "2K",
            "mime_type": "image/jpeg",
        },
    )
    if not interaction.output_image or not interaction.output_image.data:
        raise RuntimeError(f"[{sid}] No output_image returned!")

    out_path = SCENES_DIR / f"{sid}.jpg"
    raw_bytes = base64.b64decode(interaction.output_image.data)
    im = Image.open(BytesIO(raw_bytes)).convert("RGB")
    if im.width > 1920:
        im = im.resize((1920, int(round(im.height * 1920 / im.width))), Image.Resampling.LANCZOS)
    im.save(out_path, format="JPEG", quality=88, optimize=True)
    print(f"  -> Saved {out_path} ({im.width}x{im.height}, {out_path.stat().st_size // 1024} KB)", flush=True)


def main():
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    client = genai.Client(api_key=load_api_key())

    style_prefix = STYLE_PREFIX
    if STORYBOARD_PATH.exists():
        sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
        if sb.get("style_prefix"):
            style_prefix = sb["style_prefix"]

    specs = load_scene_specs()
    targets = sys.argv[1:] if len(sys.argv) > 1 else list(specs.keys())
    for sid in targets:
        if sid not in specs:
            print(f"Unknown scene id: {sid}", file=sys.stderr)
            continue
        generate_one(client, sid, specs[sid], style_prefix)


if __name__ == "__main__":
    main()

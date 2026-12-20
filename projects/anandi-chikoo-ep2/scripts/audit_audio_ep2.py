#!/usr/bin/env python3
"""gemini-3.8-flash transcript & speaker-order audit over assembled scene WAVs (Tier 1 QA).

Usage: python3 scripts/audit_audio_ep2.py [scene_id ...]
Prints per-scene: expected text, heard transcript, word-match ratio, and the model's verdict.
"""
from __future__ import annotations

import difflib
import json
import os
import re
import sys
from pathlib import Path

from google import genai
from google.genai import types

PROJECT = Path(__file__).resolve().parent.parent
MODEL = "gemini-3.8-flash"


def _key() -> str:
    for k in ("GEMINI_ULTRA_RAW_KEY", "GEMINI_BOOKMAKER_RAW_KEY", "GEMINI_API_KEY"):
        if os.environ.get(k):
            return os.environ[k]
    sys.exit("No Gemini key in env")


def norm(s: str) -> list[str]:
    return re.sub(r"[^a-z0-9' ]+", " ", s.lower().replace("-", " ")).split()


def main():
    sb = json.loads((PROJECT / "storyboard.json").read_text())
    want = set(sys.argv[1:])
    client = genai.Client(api_key=_key())
    worst = []
    for sc in sb["scenes"]:
        sid = sc["id"]
        if want and sid not in want:
            continue
        wav = PROJECT / "assets" / "audio" / f"{sid}.wav"
        expected = [f'{ln["speaker"]}: {ln["text"]}' for ln in sc["narration"]]
        prompt = (
            "Transcribe this children's-story audio exactly, word for word. Then on a new line starting with "
            "'VOICES:' list the speaking turns in order as female/male (e.g. 'female, male'). Then on a new line "
            "starting with 'ISSUES:' note any garbled, cut-off, repeated, or extra words compared to the expected "
            "script below, or write 'none'.\nExpected script (speaker labels are NOT spoken):\n" + "\n".join(expected)
        )
        resp = client.models.generate_content(
            model=MODEL,
            contents=[types.Part.from_bytes(data=wav.read_bytes(), mime_type="audio/wav"), prompt],
        )
        out = (resp.text or "").strip()
        heard = out.split("VOICES:")[0]
        exp_words = norm(" ".join(ln["text"] for ln in sc["narration"]))
        ratio = difflib.SequenceMatcher(None, exp_words, norm(heard)).ratio()
        worst.append((ratio, sid))
        print(f"=== {sid}  match={ratio:.2f}")
        print(out)
        print()
    print("Lowest match:", sorted(worst)[:4])


if __name__ == "__main__":
    main()

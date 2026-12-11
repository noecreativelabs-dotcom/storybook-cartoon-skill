#!/usr/bin/env python3
"""Starter template for solo per-turn multi-voice storybook narration (`gemini-3.8-flash-tts`
with automatic `429` fallback to `gemini-3.8-flash-lite-tts`) and original instrumental
background music (`lyria-3.5`).

Key Tier 1 practices baked in:
  - 1 spoken turn per TTS API call (zero `<short pause>` tags, zero multi-turn batch splitting)
  - Explicit BCP-47 `language` code in `speech_config`
  - Automatic `429` rate-limit fallback to `gemini-3.8-flash-lite-tts`
  - `lyria-3.5` called with `api_version="v1beta"` and `store=False`

Usage:
  python3 scripts/generate_audio_gemini.py all
  python3 scripts/generate_audio_gemini.py music
  python3 scripts/generate_audio_gemini.py tts [scene_01 scene_02 ...]
"""

import base64
import json
import os
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from google import genai

PROJECT_DIR = Path(__file__).resolve().parent.parent
STORYBOARD_PATH = PROJECT_DIR / "storyboard.json"
AUDIO_DIR = PROJECT_DIR / "assets" / "audio"
PARTS_DIR = AUDIO_DIR / "parts_gemini"
ENV_PATH = PROJECT_DIR / ".env"

# Customize cast voices, BCP-47 language codes (e.g., "en-US", "en-GB", "en-IN"), and direction.
# You can also override this dictionary under `"speaker_styles"` in `storyboard.json`.
DEFAULT_SPEAKER_STYLES = {
    "Narrator": {
        "voice": "Aoede",
        "language": "en-US",
        "atempo": 1.00,
        "style": "Warm, expressive children's storybook narrator, steady natural conversational pace, clear and engaging",
    },
    "ChildA": {
        "voice": "Leda",
        "language": "en-US",
        "atempo": 1.00,
        "style": "Bright, curious 9-year-old girl speaking clearly and enthusiastically at a natural conversational pace",
    },
    "ChildB": {
        "voice": "en-us-zeno",
        "language": "en-US",
        "atempo": 1.00,
        "style": "Playful, cheerful 7-year-old boy speaking clearly at a natural conversational pace",
    },
    "Parent": {
        "voice": "Charon",
        "language": "en-US",
        "atempo": 1.00,
        "style": "Kind, warm parent speaking gently and thoughtfully at a steady conversational pace",
    },
}

DEFAULT_BGM_PROMPT = (
    "Purely instrumental warm acoustic children's storybook background score performed on "
    "gentle acoustic guitar, soft piano, light celesta, and warm pizzicato strings. "
    "Uplifting, cozy, playful, and heartwarming mood suitable under spoken storytelling. "
    "No vocals, no singing, clean studio recording."
)


def load_api_key() -> str:
    for var in ("GEMINI_API_KEY", "GEMINI_TTS_KEY", "GEMINI_API_KEY_BOOKMAKER", "GEMINI_BOOKMAKER_RAW_KEY"):
        if os.environ.get(var):
            return os.environ[var]
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("GEMINI_API_KEY not found in environment or .env")


def get_duration(ffmpeg_bin: str, media_path: Path) -> float:
    proc = subprocess.run([ffmpeg_bin, "-i", str(media_path), "-f", "null", "-"], capture_output=True, text=True)
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def trim_and_normalize_wav(ffmpeg_bin: str, in_wav: Path, out_wav: Path, atempo: float = 1.0):
    """Trim leading/trailing silence cleanly, apply optional pitch-preserving tempo, and normalize to 44.1kHz stereo WAV."""
    tempo_filter = f"atempo={atempo}," if abs(atempo - 1.0) > 0.01 else ""
    af = (
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,"
        "areverse,"
        f"{tempo_filter}"
        "aresample=44100,aformat=channel_layouts=stereo"
    )
    subprocess.run(
        [ffmpeg_bin, "-y", "-i", str(in_wav), "-af", af, "-ar", "44100", "-ac", "2", str(out_wav)],
        check=True,
        capture_output=True,
    )


def build_scene_wav(ffmpeg_bin: str, line_wavs: list[Path], out_wav: Path, lead_pad: float, tail_pad: float, speaker_gap: float):
    inputs = []
    filter_parts = [f"aevalsrc=0:d={lead_pad}:s=44100:c=stereo[lead]"]
    concat_labels = ["[lead]"]
    for i, wav in enumerate(line_wavs):
        inputs.extend(["-i", str(wav)])
        filter_parts.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo[a{i}]")
        concat_labels.append(f"[a{i}]")
        if i < len(line_wavs) - 1:
            filter_parts.append(f"aevalsrc=0:d={speaker_gap}:s=44100:c=stereo[g{i}]")
            concat_labels.append(f"[g{i}]")
    filter_parts.append(f"aevalsrc=0:d={tail_pad}:s=44100:c=stereo[tail]")
    concat_labels.append("[tail]")
    fg = ";".join(filter_parts) + f";{''.join(concat_labels)}concat=n={len(concat_labels)}:v=0:a=1[out]"
    subprocess.run(
        [ffmpeg_bin, "-y", *inputs, "-filter_complex", fg, "-map", "[out]", "-ar", "44100", "-ac", "2", str(out_wav)],
        check=True,
        capture_output=True,
    )


def synthesize_turn_with_fallback(client: genai.Client, text: str, cfg: dict) -> bytes:
    """Synthesize one spoken turn with automatic 429 fallback from flash-tts to flash-lite-tts."""
    models = ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts")
    last_err: Exception | None = None
    for idx, model in enumerate(models):
        try:
            interaction = client.interactions.create(
                model=model,
                input=[{
                    "type": "user_input",
                    "content": [{
                        "type": "text",
                        "text": text,
                        "annotations": [{
                            "type": "speech_metadata",
                            "style": cfg["style"],
                        }],
                    }],
                }],
                response_format={"type": "audio"},
                generation_config={
                    "speech_config": [{"voice": cfg["voice"], "language": cfg.get("language", "en-US")}],
                },
            )
            if not interaction.output_audio or not interaction.output_audio.data:
                raise RuntimeError(f"{model} returned no output_audio")
            return base64.b64decode(interaction.output_audio.data)
        except Exception as err:
            last_err = err
            if idx == 0 and ("429" in str(err) or "RESOURCE_EXHAUSTED" in str(err)):
                print(f"    [429] Falling back to {models[1]}...", flush=True)
                continue
            raise
    raise RuntimeError(f"TTS failed after fallback: {last_err}")


def generate_tts(client: genai.Client, ffmpeg_bin: str, only_ids: set[str] | None):
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    storyboard = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    speaker_styles = {**DEFAULT_SPEAKER_STYLES, **storyboard.get("speaker_styles", {})}
    scenes = storyboard["scenes"]
    timings = {}

    for s_idx, scene in enumerate(scenes):
        sid = scene["id"]
        if only_ids and sid not in only_ids:
            continue

        lines = scene.get("narration", [])
        line_wavs = []
        line_timings = []
        is_first = s_idx == 0
        is_last = s_idx == len(scenes) - 1
        lead_pad = scene.get("lead_pad", 1.4 if is_first else 0.45)
        tail_pad = scene.get("tail_pad", 2.4 if is_last else 0.65)
        speaker_gap = scene.get("speaker_gap", 0.65)

        cursor = lead_pad
        for idx, item in enumerate(lines):
            speaker = item["speaker"]
            text = item["text"]
            cfg = speaker_styles.get(speaker, speaker_styles["Narrator"])
            raw_wav = PARTS_DIR / f"{sid}_line_{idx:02d}_raw.wav"
            clean_wav = PARTS_DIR / f"{sid}_line_{idx:02d}.wav"
            print(f"[{sid}] TTS line {idx+1}/{len(lines)} ({speaker} / {cfg['voice']})...", flush=True)

            audio_bytes = synthesize_turn_with_fallback(client, text, cfg)
            raw_wav.write_bytes(audio_bytes)
            trim_and_normalize_wav(ffmpeg_bin, raw_wav, clean_wav, atempo=cfg.get("atempo", 1.0))
            dur = get_duration(ffmpeg_bin, clean_wav)
            line_wavs.append(clean_wav)
            line_timings.append({
                "speaker": speaker,
                "text": text,
                "start": round(cursor, 2),
                "end": round(cursor + dur, 2),
            })
            cursor += dur + speaker_gap

        out_wav = AUDIO_DIR / f"{sid}.wav"
        build_scene_wav(ffmpeg_bin, line_wavs, out_wav, lead_pad=lead_pad, tail_pad=tail_pad, speaker_gap=speaker_gap)
        total_dur = get_duration(ffmpeg_bin, out_wav)
        timings[sid] = {
            "wav": str(out_wav.relative_to(PROJECT_DIR)),
            "duration_sec": round(total_dur, 2),
            "lines": line_timings,
        }
        print(f"  -> {out_wav.name}: {total_dur:.2f}s", flush=True)

    timings_path = AUDIO_DIR / "timings.json"
    existing = json.loads(timings_path.read_text(encoding="utf-8")) if timings_path.exists() else {}
    existing.update(timings)
    timings_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    total_all = sum(v["duration_sec"] for v in existing.values())
    print(f"\nTTS Done! Total runtime across {len(existing)} scenes: {total_all:.1f}s ({total_all/60:.2f} min)")


def generate_music(client: genai.Client, ffmpeg_bin: str):
    """Generate an original instrumental score via Lyria 3.5 and loop it seamlessly into assets/audio/bgm.wav."""
    prompt = DEFAULT_BGM_PROMPT
    if STORYBOARD_PATH.exists():
        sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
        if sb.get("bgm_prompt"):
            prompt = sb["bgm_prompt"]

    out_mp3 = AUDIO_DIR / "bgm_raw.mp3"
    print(f"[Lyria 3.5] Generating {out_mp3.name}...", flush=True)
    interaction = client.interactions.create(model="lyria-3.5", input=prompt, store=False)
    audio_bytes = None
    if interaction.output_audio and interaction.output_audio.data:
        audio_bytes = base64.b64decode(interaction.output_audio.data)
    else:
        for step in interaction.steps or []:
            if step.type == "model_output":
                for block in step.content or []:
                    if block.type == "audio" and block.data:
                        audio_bytes = base64.b64decode(block.data)
                        break
    if not audio_bytes:
        raise RuntimeError(f"Lyria 3.5 returned no audio for {out_mp3.name}")
    out_mp3.write_bytes(audio_bytes)
    dur = get_duration(ffmpeg_bin, out_mp3)
    print(f"  -> Saved {out_mp3.name} ({dur:.1f}s)", flush=True)

    # Loop smoothly with a 4s crossfade into bgm.wav (~540s headroom)
    bgm_out = AUDIO_DIR / "bgm.wav"
    fg = (
        "[0:a]aresample=44100,aformat=channel_layouts=stereo,asplit=4[a0][a1][a2][a3];"
        "[a0][a1]acrossfade=d=4.0:c1=tri:c2=tri[ab];"
        "[ab][a2]acrossfade=d=4.0:c1=tri:c2=tri[abc];"
        "[abc][a3]acrossfade=d=4.0:c1=tri:c2=tri,atrim=0:540[out]"
    )
    subprocess.run(
        [ffmpeg_bin, "-y", "-i", str(out_mp3), "-filter_complex", fg, "-map", "[out]", "-ar", "44100", "-ac", "2", str(bgm_out)],
        check=True,
        capture_output=True,
    )
    print(f"Combined Lyria 3.5 BGM -> {bgm_out}")


def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    client = genai.Client(api_key=load_api_key(), http_options={"api_version": "v1beta"})

    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "music":
        generate_music(client, ffmpeg_bin)
    elif mode == "tts":
        only = set(sys.argv[2:]) if len(sys.argv) > 2 else None
        generate_tts(client, ffmpeg_bin, only)
    else:
        generate_music(client, ffmpeg_bin)
        generate_tts(client, ffmpeg_bin, None)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Trim dead silences, measure each spoken line's true WPM, optionally re-synthesize
extreme WPM outliers, and auto-calibrate every line across all scenes into a consistent,
natural storytelling band (~158 WPM).

Usage:
  python3 scripts/calibrate_narration_wpm.py
  python3 scripts/calibrate_narration_wpm.py --target-wpm 158 --resynth scene_03:1 scene_08:0
"""

import argparse
import base64
import json
import os
import subprocess
from pathlib import Path

import imageio_ffmpeg
from google import genai

PROJECT_DIR = Path(__file__).resolve().parent.parent
STORYBOARD_PATH = PROJECT_DIR / "storyboard.json"
AUDIO_DIR = PROJECT_DIR / "assets" / "audio"
PARTS_DIR = AUDIO_DIR / "parts_gemini"
ENV_PATH = PROJECT_DIR / ".env"

TARGET_WPM = 158.0

# Fallback voice/style map if `storyboard.json` does not define `"speaker_styles"`.
DEFAULT_SPEAKER_CFG = {
    "Narrator": {
        "voice": "Aoede",
        "language": "en-US",
        "style": "Warm children's storybook narrator, steady moderate conversational pace, clear and engaging",
    },
    "ChildA": {
        "voice": "Leda",
        "language": "en-US",
        "style": "Bright, curious 9-year-old girl speaking clearly at a steady moderate conversational pace (not rushed)",
    },
    "ChildB": {
        "voice": "en-us-zeno",
        "language": "en-US",
        "style": "Playful, cheerful 7-year-old boy speaking clearly at a steady moderate conversational pace",
    },
    "Parent": {
        "voice": "Charon",
        "language": "en-US",
        "style": "Kind, warm parent speaking gently at a calm, steady moderate conversational pace",
    },
}


def load_api_key() -> str:
    for var in ("GEMINI_API_KEY", "GEMINI_TTS_KEY", "GEMINI_API_KEY_BOOKMAKER", "GEMINI_BOOKMAKER_RAW_KEY"):
        if os.environ.get(var):
            return os.environ[var]
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("GEMINI_API_KEY missing in environment or .env")


def get_duration(ffmpeg_bin: str, p: Path) -> float:
    proc = subprocess.run([ffmpeg_bin, "-i", str(p), "-f", "null", "-"], capture_output=True, text=True)
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def trim_dead_silences(ffmpeg_bin: str, in_wav: Path, trimmed_wav: Path):
    """Trim leading/trailing silence AND collapse any unnatural >0.40s internal dead air."""
    af = (
        "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB:"
        "stop_periods=-1:stop_duration=0.38:stop_threshold=-45dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,"
        "areverse,"
        "aresample=44100,aformat=channel_layouts=stereo"
    )
    subprocess.run([ffmpeg_bin, "-y", "-i", str(in_wav), "-af", af, "-ar", "44100", "-ac", "2", str(trimmed_wav)], check=True, capture_output=True)


def apply_atempo(ffmpeg_bin: str, in_wav: Path, out_wav: Path, tempo: float):
    if abs(tempo - 1.0) < 0.02:
        subprocess.run([ffmpeg_bin, "-y", "-i", str(in_wav), "-c", "copy", str(out_wav)], check=True, capture_output=True)
    else:
        subprocess.run(
            [ffmpeg_bin, "-y", "-i", str(in_wav), "-af", f"atempo={tempo:.3f}", "-ar", "44100", "-ac", "2", str(out_wav)],
            check=True,
            capture_output=True,
        )


def build_scene_wav(ffmpeg_bin: str, line_wavs: list[Path], out_wav: Path, lead_pad: float, tail_pad: float, speaker_gap: float):
    inputs = []
    filter_parts = [f"aevalsrc=0:d={lead_pad}:s=44100:c=stereo[lead]"]
    labels = ["[lead]"]
    for i, wav in enumerate(line_wavs):
        inputs.extend(["-i", str(wav)])
        filter_parts.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo[a{i}]")
        labels.append(f"[a{i}]")
        if i < len(line_wavs) - 1:
            filter_parts.append(f"aevalsrc=0:d={speaker_gap}:s=44100:c=stereo[g{i}]")
            labels.append(f"[g{i}]")
    filter_parts.append(f"aevalsrc=0:d={tail_pad}:s=44100:c=stereo[tail]")
    labels.append("[tail]")
    fg = ";".join(filter_parts) + f";{''.join(labels)}concat=n={len(labels)}:v=0:a=1[out]"
    subprocess.run([ffmpeg_bin, "-y", *inputs, "-filter_complex", fg, "-map", "[out]", "-ar", "44100", "-ac", "2", str(out_wav)], check=True, capture_output=True)


def synthesize_turn_with_fallback(client: genai.Client, text: str, cfg: dict) -> bytes:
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
                        "annotations": [{"type": "speech_metadata", "style": cfg["style"]}],
                    }],
                }],
                response_format={"type": "audio"},
                generation_config={"speech_config": [{"voice": cfg["voice"], "language": cfg.get("language", "en-US")}]},
            )
            if not interaction.output_audio or not interaction.output_audio.data:
                raise RuntimeError(f"{model} returned no output_audio")
            return base64.b64decode(interaction.output_audio.data)
        except Exception as err:
            last_err = err
            if idx == 0 and ("429" in str(err) or "RESOURCE_EXHAUSTED" in str(err)):
                continue
            raise
    raise RuntimeError(f"TTS failed after fallback: {last_err}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-wpm", type=float, default=TARGET_WPM, help="Target narration pace (default: 158)")
    parser.add_argument("--resynth", nargs="*", default=[], help="Lines to re-synthesize, e.g. scene_04:1 scene_08:0")
    args = parser.parse_args()

    resynth_lines: set[tuple[str, int]] = set()
    for spec in args.resynth:
        sid_part, idx_part = spec.split(":", 1)
        resynth_lines.add((sid_part, int(idx_part)))

    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    storyboard = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    speaker_cfg = {**DEFAULT_SPEAKER_CFG, **storyboard.get("speaker_styles", {})}
    scenes = storyboard["scenes"]
    client: genai.Client | None = None
    timings = {}

    print(f"{'Scene':<10} {'Idx':<3} {'Speaker':<15} {'RawWPM':<8} {'Tempo':<6} {'CalWPM':<8}")
    for s_idx, scene in enumerate(scenes):
        sid = scene["id"]
        lines = scene.get("narration", [])
        is_first = s_idx == 0
        is_last = s_idx == len(scenes) - 1
        lead_pad = scene.get("lead_pad", 1.4 if is_first else 0.45)
        tail_pad = scene.get("tail_pad", 2.4 if is_last else 0.65)
        speaker_gap = scene.get("speaker_gap", 0.65)

        line_wavs = []
        line_timings = []
        cursor = lead_pad

        for idx, item in enumerate(lines):
            spk = item["speaker"]
            txt = item["text"]
            words = len(txt.split())
            raw_wav = PARTS_DIR / f"{sid}_line_{idx:02d}_raw.wav"
            trimmed_wav = PARTS_DIR / f"{sid}_line_{idx:02d}_trim.wav"
            clean_wav = PARTS_DIR / f"{sid}_line_{idx:02d}.wav"

            if (sid, idx) in resynth_lines or not raw_wav.exists():
                if client is None:
                    client = genai.Client(api_key=load_api_key(), http_options={"api_version": "v1beta"})
                cfg = speaker_cfg.get(spk, speaker_cfg["Narrator"])
                raw_wav.write_bytes(synthesize_turn_with_fallback(client, txt, cfg))

            trim_dead_silences(ffmpeg_bin, raw_wav, trimmed_wav)
            raw_dur = get_duration(ffmpeg_bin, trimmed_wav)
            raw_wpm = words / max(0.15, raw_dur) * 60.0

            # Auto-calibrate lines with >= 6 words toward target_wpm, clamped gently [0.85, 1.24]
            if words >= 6:
                tempo = min(max(args.target_wpm / raw_wpm, 0.85), 1.24)
            else:
                # Short 2-5 word exclamations: only clamp extreme speedups (>190 WPM)
                tempo = min(max(165.0 / raw_wpm, 0.86), 1.05) if raw_wpm > 190 else 1.00

            apply_atempo(ffmpeg_bin, trimmed_wav, clean_wav, tempo)
            cal_dur = get_duration(ffmpeg_bin, clean_wav)
            cal_wpm = words / max(0.15, cal_dur) * 60.0
            print(f"{sid:<10} {idx:<3} {spk:<15} {raw_wpm:<8.1f} {tempo:<6.2f} {cal_wpm:<8.1f}", flush=True)

            line_wavs.append(clean_wav)
            line_timings.append({
                "speaker": spk,
                "text": txt,
                "start": round(cursor, 2),
                "end": round(cursor + cal_dur, 2),
            })
            cursor += cal_dur + speaker_gap

        out_wav = AUDIO_DIR / f"{sid}.wav"
        build_scene_wav(ffmpeg_bin, line_wavs, out_wav, lead_pad=lead_pad, tail_pad=tail_pad, speaker_gap=speaker_gap)
        total_dur = get_duration(ffmpeg_bin, out_wav)
        timings[sid] = {
            "wav": str(out_wav.relative_to(PROJECT_DIR)),
            "duration_sec": round(total_dur, 2),
            "lines": line_timings,
        }

    (AUDIO_DIR / "timings.json").write_text(json.dumps(timings, indent=2), encoding="utf-8")
    tot = sum(v["duration_sec"] for v in timings.values())
    print(f"\nCalibrated all {len(scenes)} scenes! Total runtime: {tot:.1f}s ({tot/60:.2f} min)")


if __name__ == "__main__":
    main()

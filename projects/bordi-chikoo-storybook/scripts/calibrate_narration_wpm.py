#!/usr/bin/env python3
"""Re-synthesize extreme WPM outlier lines (without 'fast pace' prompts) and auto-calibrate
every single line across all 18 scenes to a consistent, natural ~158 WPM band."""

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

SPEAKER_CFG = {
    "Narrator":        {"voice": "Kore",   "style": "Warm Indian-English children's storybook narrator from Maharashtra, steady moderate conversational pace, clear and engaging"},
    "Aai":             {"voice": "Aoede",  "style": "Warm, loving Indian mother from coastal Maharashtra speaking Indian-English at a steady, natural moderate conversational pace"},
    "Baba":            {"voice": "Charon", "style": "Kind, warm Indian father from coastal Maharashtra speaking Indian-English at a calm, steady moderate conversational pace"},
    "TeacherDeshmukh": {"voice": "Puck",   "style": "Expressive Indian village schoolteacher speaking Indian-English clearly at a steady moderate conversational pace"},
    "Boy":             {"voice": "Leda",   "style": "Curious young Indian schoolboy speaking Indian-English clearly at a steady, natural moderate pace (not rushed)"},
    "Bindi":           {"voice": "Aoede",  "style": "Playful 6-year-old Indian girl from Maharashtra speaking Indian-English cheerfully at a steady, continuous moderate pace without long pauses"},
    "Anandi":          {"voice": "Leda",   "style": "Bright, curious 8-year-old Indian girl from Maharashtra speaking Indian-English clearly at a steady moderate conversational pace"},
}

# Outliers caught by our WPM audit (>210 WPM or <120 WPM) to re-synthesize cleanly
RESYNTH_LINES = {
    ("scene_06", 1),  # Boy was 291.9 WPM!
    ("scene_08", 1),  # Bindi was 94.6 WPM!
    ("scene_14", 0),  # Baba was 230.8 WPM!
    ("scene_16", 1),  # Anandi was 116.4 WPM!
}


def load_api_key() -> str:
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("GEMINI_API_KEY missing")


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


def main():
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    client = genai.Client(api_key=load_api_key(), http_options={"api_version": "v1beta"})
    storyboard = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    timings = {}

    print(f"{'Scene':<9} {'Idx':<3} {'Speaker':<15} {'RawWPM':<8} {'Tempo':<6} {'CalWPM':<8}")
    for scene in storyboard["scenes"]:
        sid = scene["id"]
        lines = scene.get("narration", [])
        lead_pad = 1.4 if sid == "scene_01" else 0.45
        tail_pad = 1.3 if sid == "scene_18" else 0.65
        speaker_gap = 0.65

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

            if (sid, idx) in RESYNTH_LINES or not raw_wav.exists():
                cfg = SPEAKER_CFG[spk]
                interaction = client.interactions.create(
                    model="gemini-3.8-flash-tts",
                    input=[{
                        "type": "user_input",
                        "content": [{
                            "type": "text",
                            "text": txt,
                            "annotations": [{"type": "speech_metadata", "style": cfg["style"]}],
                        }],
                    }],
                    response_format={"type": "audio"},
                    generation_config={"speech_config": [{"voice": cfg["voice"], "language": "en-IN"}]},
                )
                raw_wav.write_bytes(base64.b64decode(interaction.output_audio.data))

            trim_dead_silences(ffmpeg_bin, raw_wav, trimmed_wav)
            raw_dur = get_duration(ffmpeg_bin, trimmed_wav)
            raw_wpm = words / max(0.15, raw_dur) * 60.0

            # Auto-calibrate lines with >= 6 words toward TARGET_WPM (158 WPM), clamped gently [0.85, 1.22]
            if words >= 6:
                tempo = min(max(TARGET_WPM / raw_wpm, 0.85), 1.22)
            else:
                # Short 2-5 word exclamations: only clamp extreme speedups (>190 WPM)
                tempo = min(max(165.0 / raw_wpm, 0.86), 1.05) if raw_wpm > 190 else 1.00

            apply_atempo(ffmpeg_bin, trimmed_wav, clean_wav, tempo)
            cal_dur = get_duration(ffmpeg_bin, clean_wav)
            cal_wpm = words / max(0.15, cal_dur) * 60.0
            print(f"{sid:<9} {idx:<3} {spk:<15} {raw_wpm:<8.1f} {tempo:<6.2f} {cal_wpm:<8.1f}", flush=True)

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
    print(f"\nCalibrated all 18 scenes! Total runtime: {tot:.1f}s ({tot/60:.2f} min)")


if __name__ == "__main__":
    main()

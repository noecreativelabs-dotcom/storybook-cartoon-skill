#!/usr/bin/env python3
"""Episode 2 narration: solo per-turn Gemini TTS (en-IN) + 429 fallback + duration sanity check
+ silence trim + automatic ~158 WPM calibration + per-scene WAV assembly + timings.json.

Usage:
  python3 scripts/generate_audio_ep2.py            # synthesize missing lines, calibrate, assemble
  python3 scripts/generate_audio_ep2.py --redo scene_v03:0 scene_v09:1   # force re-synthesis of lines
"""

import argparse
import base64
import json
import os
import subprocess
import time
from pathlib import Path

import imageio_ffmpeg
from google import genai

PROJECT_DIR = Path(__file__).resolve().parent.parent
STORYBOARD_PATH = PROJECT_DIR / "storyboard.json"
AUDIO_DIR = PROJECT_DIR / "assets" / "audio"
PARTS_DIR = AUDIO_DIR / "parts"
TARGET_WPM = 158.0
TTS_MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]

# Same voice cast as Episode 1. Chinti/Kunti/aunties are spoken inside Narrator lines.
SPEAKER_CFG = {
    "Narrator": {"voice": "Kore", "style": "Warm, gentle Indian-English children's storybook narrator from Maharashtra, calm steady moderate pace, tender and engaging"},
    "Aai": {"voice": "Aoede", "style": "Warm, loving Indian mother from coastal Maharashtra speaking Indian-English softly at a natural moderate pace, proud and tender"},
    "Baba": {"voice": "Charon", "style": "Kind, warm Indian father from coastal Maharashtra speaking Indian-English at a calm natural pace, affectionate"},
    "Bindi": {"voice": "Aoede", "style": "Playful, giggly 6-year-old Indian girl from Maharashtra speaking Indian-English cheerfully at a steady natural pace"},
    "Anandi": {"voice": "Leda", "style": "Bright, curious, confident 8-year-old Indian girl from Maharashtra speaking Indian-English clearly at a steady moderate pace"},
}
# Per-line style tweaks (pure style directions only; never inside the spoken text)
LINE_STYLE = {
    ("scene_v01", 1): "Excited little girl's happy squeal, say it cleanly in ONE quick crisp beat, do not stretch",
    ("scene_v08", 1): "Thoughtful, slightly puzzled father, gentle 'hmm' at the end",
    ("scene_v08", 2): "Cheerful, confident and determined",
    ("scene_v09", 1): "Counting earnestly then getting comically confused at the end",
    ("scene_v12", 1): "Delighted amazed father, warm laugh in the voice, say it cleanly, do not stretch",
    ("scene_v13", 0): "Very soft, slow, tender bedtime storyteller, the quoted line almost whispered",
}
LEAD_PAD = {"scene_v01": 1.6, "scene_v11": 1.9}
TAIL_PAD = {"scene_v13": 2.6, "scene_v11": 1.2}
SPEAKER_GAP = 0.55


def load_api_key() -> str:
    for var in ("GEMINI_ULTRA_RAW_KEY", "GEMINI_BOOKMAKER_RAW_KEY", "GEMINI_TTS_KEY", "GEMINI_API_KEY"):
        if os.environ.get(var):
            return os.environ[var]
    raise SystemExit("No Gemini API key found")


def ff(*args):
    subprocess.run([FFMPEG, "-y", *args], check=True, capture_output=True)


def duration(p: Path) -> float:
    proc = subprocess.run([FFMPEG, "-i", str(p), "-f", "null", "-"], capture_output=True, text=True)
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def pcm_to_wav(data: bytes, out: Path):
    """Gemini TTS returns raw 24 kHz 16-bit mono PCM (or a WAV); normalise to a real WAV file."""
    if data[:4] == b"RIFF":
        out.write_bytes(data)
        return
    raw = out.with_suffix(".pcm")
    raw.write_bytes(data)
    ff("-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw), str(out))
    raw.unlink()


def synth(client, text: str, style: str, voice: str, out: Path):
    words = len(text.split())
    for attempt in range(4):
        model = TTS_MODELS[0] if attempt < 2 else TTS_MODELS[1]
        try:
            it = client.interactions.create(
                model=model,
                input=[{"type": "user_input", "content": [{
                    "type": "text", "text": text,
                    "annotations": [{"type": "speech_metadata", "style": style}],
                }]}],
                response_format={"type": "audio"},
                generation_config={"speech_config": [{"voice": voice, "language": "en-IN"}]},
            )
            pcm_to_wav(base64.b64decode(it.output_audio.data), out)
            d = duration(out)
            if d > max(5.5, words * 0.68):
                print(f"    ! {out.name}: {d:.1f}s too long for {words} words (style read aloud?), retrying", flush=True)
                continue
            return model
        except Exception as e:  # 429 / transient -> retry, then fall back to lite model
            print(f"    ! {model} failed ({str(e)[:80]}), retrying", flush=True)
            time.sleep(4 * (attempt + 1))
    raise RuntimeError(f"TTS failed for {out.name}")


def main():
    global FFMPEG
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
    ap = argparse.ArgumentParser()
    ap.add_argument("--redo", nargs="*", default=[])
    args = ap.parse_args()
    redo = {(r.split(":")[0], int(r.split(":")[1])) for r in args.redo}

    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    client = genai.Client(api_key=load_api_key(), http_options={"api_version": "v1beta"})
    sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    timings = {}
    print(f"{'scene':<11}{'i':<3}{'speaker':<10}{'raw':>7}{'tempo':>7}{'cal':>7}")
    for sc in sb["scenes"]:
        sid = sc["id"]
        lead, tail = LEAD_PAD.get(sid, 0.45), TAIL_PAD.get(sid, 0.65)
        cursor, wavs, lines = lead, [], []
        for i, item in enumerate(sc["narration"]):
            spk, txt = item["speaker"], item["text"]
            cfg = SPEAKER_CFG[spk]
            raw = PARTS_DIR / f"{sid}_{i:02d}_raw.wav"
            trim = PARTS_DIR / f"{sid}_{i:02d}_trim.wav"
            clean = PARTS_DIR / f"{sid}_{i:02d}.wav"
            if (sid, i) in redo or not raw.exists():
                style = cfg["style"] + ("; " + LINE_STYLE[(sid, i)] if (sid, i) in LINE_STYLE else "")
                synth(client, txt, style, cfg["voice"], raw)
            ff("-i", str(raw), "-af",
               "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB:stop_periods=-1:stop_duration=0.38:stop_threshold=-45dB,"
               "areverse,silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,areverse,"
               "aresample=44100,aformat=channel_layouts=stereo", "-ar", "44100", "-ac", "2", str(trim))
            words = len(txt.split())
            raw_wpm = words / max(0.15, duration(trim)) * 60
            if words >= 6:
                tempo = min(max(TARGET_WPM / raw_wpm, 0.85), 1.22)
            else:
                tempo = min(max(165.0 / raw_wpm, 0.86), 1.05) if raw_wpm > 190 else 1.0
            if abs(tempo - 1) < 0.02:
                ff("-i", str(trim), "-c", "copy", str(clean))
            else:
                ff("-i", str(trim), "-af", f"atempo={tempo:.3f}", "-ar", "44100", "-ac", "2", str(clean))
            d = duration(clean)
            print(f"{sid:<11}{i:<3}{spk:<10}{raw_wpm:>7.0f}{tempo:>7.2f}{words / d * 60:>7.0f}", flush=True)
            wavs.append(clean)
            lines.append({"speaker": spk, "text": txt, "start": round(cursor, 2), "end": round(cursor + d, 2)})
            cursor += d + SPEAKER_GAP

        # assemble scene wav
        inputs, parts, labels = [], [f"aevalsrc=0:d={lead}:s=44100:c=stereo[lead]"], ["[lead]"]
        for k, w in enumerate(wavs):
            inputs += ["-i", str(w)]
            parts.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo[a{k}]")
            labels.append(f"[a{k}]")
            if k < len(wavs) - 1:
                parts.append(f"aevalsrc=0:d={SPEAKER_GAP}:s=44100:c=stereo[g{k}]")
                labels.append(f"[g{k}]")
        parts.append(f"aevalsrc=0:d={tail}:s=44100:c=stereo[tail]")
        labels.append("[tail]")
        out = AUDIO_DIR / f"{sid}.wav"
        ff(*inputs, "-filter_complex", ";".join(parts) + f";{''.join(labels)}concat=n={len(labels)}:v=0:a=1[out]",
           "-map", "[out]", "-ar", "44100", "-ac", "2", str(out))
        timings[sid] = {"wav": str(out.relative_to(PROJECT_DIR)), "duration_sec": round(duration(out), 2), "lines": lines}

    (AUDIO_DIR / "timings.json").write_text(json.dumps(timings, indent=2), encoding="utf-8")
    tot = sum(v["duration_sec"] for v in timings.values())
    print(f"\nTotal narration runtime: {tot:.1f}s ({tot / 60:.2f} min)")


if __name__ == "__main__":
    main()

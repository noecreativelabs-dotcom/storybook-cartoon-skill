---
name: storybook-cartoon
description: >-
  End-to-end production workflow for creating illustrated children's storybook cartoon videos
  (2D picture-book illustrations, multi-voice character narration, instrumental background music,
  programmatic educational/math overlays, and crisp under-20MB 720p video rendering) using the
  Gemini API (gemini-nano-banana-2.1, gemini-3.8-flash-tts, lyria-3.5) and Python/ffmpeg.
  Activate whenever the user wants to turn a story or script into an illustrated storybook video,
  animated picture-book movie, or narrated cartoon.
---

# Illustrated Storybook Cartoon Video Skill (`storybook-cartoon`)

This skill encodes battle-tested procedures for turning a written story into a broadcast-clean, shareable (`< 20 MB`, `720p`) illustrated storybook video with expressive multi-voice narration, custom background music, strict visual continuity, and cost discipline (typically `\$1–\$2.50` total API spend per 5–6 minute movie).

Read [references/lessons-learned.md](./references/lessons-learned.md) when troubleshooting continuity, scale, audio pacing, or encoding artifacts, and adapt the reference templates in [scripts/](./scripts/) for each new story project.

---

## 0. Model Tier Mandate, Principled Override Authority & Self-Evolution Protocol

### A. Frontier Reasoning Model Mandate for Phase 1 (Planning & Storyboarding)
- **Why this matters:** Lightweight/fast models (e.g., Hydrogen / Flash-Lite) produce sparse, 1-shot-per-paragraph storyboards that miss rapid conversational head-turns, comedic reaction close-ups, imagination cutaways, eye-line blocking, and on-screen educational cues—causing expensive downstream image regeneration.
- **Mandate:** **Phase 1 (Story Analysis, Production Bible, Spatial Blocking & Multi-Shot Storyboard)** MUST be performed by a **frontier reasoning model** (Pro / Carbon tier).
  - If you are already running on a frontier reasoning model, design the full dense shot breakdown directly, relying on your own narrative and visual judgment rather than mechanical paragraph splitting.
  - If you are running on a lightweight model, **do not draft the storyboard yourself**: either delegate Phase 1 via `invoke_subagent(..., Model="pro")` or ask the user to switch the conversation to a frontier Pro/Carbon model before generating any reference or scene art.

### B. Two-Tier Rule Architecture & Principled Override Authority
This skill separates rules into two distinct tiers:
1. **Tier 1 — Hard Technical & Platform Invariants (Keep Unless Platform Specs Change):**
   - Remote viewer `< 2 MB` proxy limit (`1920x1080` JPEG q88 `< 1 MB` saved assets).
   - Floating-point sub-pixel camera drift (`Pillow AFFINE + BICUBIC`) instead of `ffmpeg zoompan` (which shakes due to integer pixel rounding).
   - Per-scene fades + `ffmpeg -f concat -c copy` instead of giant 15+ input `xfade` graphs.
   - **Solo Per-Turn TTS (`gemini-3.8-flash-tts`) + Transcript Audit:** Synthesize **1 spoken turn per TTS API call** with zero `<short pause>` tags and zero silence-gap batch splitting (multi-turn DP batch splitting chops mid-sentence on ellipses `...` and counting pauses, leaking trailing words into later speakers' slots, and TTS can speak `<short pause>` aloud). Run an automated per-scene `gemini-3.8-flash` transcript & speaker-order audit before video render.
   - **Per-Scene MP4 Cache Keying:** Hash caption text + overlay badges + image/audio mtimes or digests (never duration alone, or caption-only edits serve stale cached video frames).
   - True **2-pass VBR** (`-tune animation -qcomp 0.85 -rc-lookahead 60`, **no** tight single-pass `-maxrate`/`-bufsize` VBV choke) for `< 20 MB` `720p` videos so scene openings are razor-sharp from Frame 1.
   - Explicit `"language"` code in `gemini-3.8-flash-tts` `speech_config` + per-line silence-trimmed WPM normalization + `.env` secret protection + living `PROJECT_PLAN.md` in every project directory so decisions survive compactions.
2. **Tier 2 — Creative, Structural & Workflow Heuristics (Explicitly Overridable!):**
   - Every shot-density guideline, continuity-chaining pattern, overlay style, WPM target, and audio mix number below is a **strong baseline, NOT a rigid constraint**.
   - **Override Authority:** A frontier reasoning model is **explicitly authorized and encouraged to override** any Tier 2 suggestion whenever it considers the rule and knows a better narrative, visual, or technical solution for the story at hand (or when newer Gemini models unlock cleaner capabilities).
   - **Transparency:** When overriding a Tier 2 heuristic, briefly note to the user in 1–2 sentences what default you are overriding and why your alternative works better.

### C. Cross-Conversation Self-Update Protocol (Mandatory)
This skill is a **living document** designed to improve across conversations (including remote/cloud conversations):
1. Whenever you override a heuristic—or discover a better prompt, Continuity fix, API feature, or encoding improvement during user feedback—**wait for the user to verify that the result is better**.
2. Once the user confirms the alternative works better, **immediately update this `SKILL.md` (and [references/lessons-learned.md](./references/lessons-learned.md)) right inside that conversation** so the improved technique becomes the new baseline (or a documented branch option).
3. **Cloud Git Persistence:** When this skill lives inside a Git-backed workspace (e.g., `.agents/skills/storybook-cartoon/` cloned in a remote cloud conversation), stage, commit, and push the skill update (`git add .agents/skills/storybook-cartoon && git commit -m "skill(storybook-cartoon): <concise improvement>" && git push`) after confirming with the user if pushing to a shared remote, so every future cloud conversation inherits the upgraded skill automatically.

---

## 1. Upfront Scope, Cost & Environment Preflight

1. **Confirm Visual Mode, Print Book & Living `PROJECT_PLAN.md` Upfront:**
   - **Illustrated Picture-Book Mode (Default, ~\$1–\$2.50 total):** High-craft 2D illustrations (`gemini-nano-banana-2.1`) + dense multi-shot cinematic coverage + sub-pixel camera drift + `gemini-3.8-flash-tts` + `lyria-3.5` / FluidSynth.
   - **Hybrid AI Video Clip Mode (~\$5+):** Only add `gemini-omni-1.2-flash` (`~\$0.07/sec`) if the user explicitly wants AI-animated motion clips.
   - **Living Project Plan:** Create `projects/<story-slug>/PROJECT_PLAN.md` during Phase 1 and update it after every milestone (locked typography/voice choices, verified assets, bug fixes, open items) so long multi-round projects never lose decisions across conversation compactions.
   - Remind users using Google AI Studio credits to enable **Prepay** with **Auto-Reload OFF** and set a **Monthly Spend Cap** so surprise charges are impossible.
2. **Self-Contained Media Stack & API Key Hygiene:**
   - Install user-local dependencies if missing: `pip3 install --user google-genai imageio-ffmpeg Pillow numpy`. Use `imageio_ffmpeg.get_ffmpeg_exe()` when `ffmpeg` is not on system `PATH`. If synthesizing authentic public-domain sheet music / carols, install `fluidsynth fluid-soundfont-gm` (`FluidR3_GM.sf2`).
   - Store API keys in `.env` (`chmod 600`) and ensure `.env` is listed in `.gitignore` before any `git` operation. Never echo raw keys.
   - Prefer direct Linux/workspace Python SDK execution over cross-OS browser automation tools when generating media. Even in cloud conversations, direct `google-genai` API calls (`gemini-nano-banana-2.1`) remain preferable to browser UIs like Google Flow because exact multi-image reference chaining, reproducible prompt scripts, automatic `< 1 MB` compression, and zero login/UI/anti-bot friction outweigh the minimal ~\$2 API cost (users can still drop manually created Flow images into `assets/scenes/` anytime).

---

## 2. Phase 1: Dense Multi-Shot Storyboard, Script Hygiene & Production Bible (Frontier Model)

Do **not** merely assign one static wide image per paragraph. Break the story down like a seasoned animation director:

1. **Extract Every Visual & Educational Beat (`storyboard.json` + `production_bible.md`):**
   - **Wide Establishing Shots:** Introduce each new location/time block once so the viewer understands the full spatial geography.
   - **Action & Head-Turn Sub-Shots (`scene_06a`, `scene_06b`, etc.):** Split rapid back-and-forth exchanges (e.g., a speaker facing Group A, then turning sharply toward an interruption in Group B, pointing left, spinning right) into dedicated sub-shots so visuals match the exact physical action in the narration.
   - **Expressive Reaction Close-Ups:** Cut in close when characters giggle, whisper, look puzzled, eat sticky fruit, or draw in the dust. When story objects come alive from picture cards or books, render them as expressive **full-bodied 3D watercolor characters** leaping off the page/card — not flat pasted card copies.
   - **Imagination & Off-Screen Cutaways:** Whenever characters talk about, calculate, or imagine something off-screen (e.g., rows of orchard trees, nocturnal animals eating fruit, harvest workers filling baskets), cut away to a vivid full-frame visualization rather than holding a static wide talking-head shot for 45 seconds!
   - **On-Screen Educational / Diagram Cues:**
     - Use **programmatic Pillow overlays / compositors** for crisp multi-step equations and counting diagrams. When rendering card grids (e.g., `6 × 7`, `12 × 13`), enforce **equal horizontal and vertical unit spacing (`square tiles + uniform gaps`)** so rectangular arrays truly look rectangular rather than misleadingly square.
     - Keep interactive **"Your Turn!" pause diagrams spoiler-free** (use neutral `?` badges/sparkles rather than directional solution arrows).
   - **Print vs. Full-Cast Audio Script Adaptation:** Keep lively descriptive beats in the print book while letting full-cast video voice scripts drop redundant print attribution tags (*"Maya said"*, *"he gasped"*) when the voice actor delivers the emotion directly.
   - Aim to keep individual visuals on screen for **~5–13 seconds** on average so the film feels alive and well-paced.

2. **Split Reference Sheets Strictly by Cast Group & Prop-Clean Settings:**
   - **Never** combine unrelated cast groups on one character sheet (e.g., keep `ref_children.jpg`, `ref_parents_only.jpg`, and `ref_teachers_only.jpg` separate)—otherwise image models will pull parents onto school mats ("cast photobombing").
   - Keep **setting reference sheets (`ref_*.jpg`) 100% free of temporary props** (no picnic mats, tiffin carriers, or characters), so later walk/harvest cutaways in that setting aren't polluted by leftover props.

---

## 3. Phase 2: Illustration Generation & Self-Audit Checklist (`gemini-nano-banana-2.1`)

Generate and review in gated batches (**References → First 4–5 Scenes → Remaining Location Blocks**):

1. **Master-Shot Continuity Chaining Within Each Location Block:**
   - For consecutive scenes in the same place and time (e.g., Scenes 5–9 at school, Scenes 13–17 on an evening veranda), generate and lock **one master establishing shot** first, then pass **that master scene image itself** (not just the empty background sheet) as the primary reference anchor for follow-up angles and beats in that block.
2. **Enforce Real-World Scale, Eye-Lines, Seating & Cast Counts in Prompts:**
   - **Scale Anchors:** Always state eye-level camera perspective and concrete physical ratios (*"7-foot wooden doorways towering above 8-year-old child; 25-foot mature orchard trunks"*). When chaining shots at the same camera setup, state *"KEEP EXACT SAME CAMERA DISTANCE AND CHARACTER-TO-BACKGROUND SCALE AS ANCHOR IMAGE"*. Never drift child proportions across consecutive rug/room shots.
   - **Prevent Clone/Duplicate Characters on Movement:** When moving a character from their spot in an anchor image, state the exact total person count (*"EXACTLY THREE PEOPLE TOTAL — ONLY ONE Baba"*) and explicitly instruct removal from the old position.
   - **Natural Seating & Eye-Lines:** Seat characters on concrete props/stools rather than awkward hovering squats or cross-frame reaching behind lanterns, and explicitly direct facing (*"Aai turns LEFT toward Anandi so they make warm eye contact"*).
   - **Drawn vs. 3D Props:** Specify *"drawn in flat white chalk lines on the slate (NOT real 3D fruit)"* when characters sketch objects.
3. **Mandatory `< 1 MB` Save Optimization & Visual Self-Audit (`read_file`):**
   - Immediately resize/save every generated JPEG to `1920x1080`, `quality=88, optimize=True` (`~450–750 KB`) so it stays safely below the `2 MB` remote IDE viewer proxy limit (`Tier 1 Invariant`).
   - **Visually inspect every single generated image via `read_file`** before moving on: check cast count (no clones/photobombs), character-to-architecture scale, sibling height ratios, eye-lines, prop cleanliness, and diagram/slate text accuracy. Regenerate defective frames immediately before presenting to the user.

---

## 4. Phase 3: Multi-Voice Narration, Traditional Carols & Music (`gemini-3.8-flash-tts` + `FluidSynth` / `lyria-3.5`)

1. **Authentic Cast Voices, Young-Cast De-Nasaling & Solo Per-Turn Synthesis (`gemini-3.8-flash-tts`):**
   - **Tier 1 Invariant:** Synthesize **1 spoken turn per API call** (`solo_<turn>.wav`) with zero `<short pause>` tags and zero multi-turn silence-gap DP splitting. Multi-turn batch splitting breaks mid-sentence on natural ellipses (`...`), counting cadences, and dramatic pauses, causing stray trailing words to leak into subsequent speakers, and TTS may speak `<short pause>` aloud.
   - **Tier 1 Invariant:** Always pass `"language": "<BCP-47>"` (e.g., `"en-IN"` or `"en-US"`) when regional accent anchoring is required—style prompts alone let voices like `Zephyr` drift.
   - **Proven General/Holiday Children's Cast Recipe (De-Nasaled & Natural):**
     - Warm young-woman storyteller: `Aoede` (raw `-16.0 dBFS`, no synthetic pitch shift).
     - Clear non-nasal ~9yo girl: `Leda` + gentle Praat (`1.05x` formant / `1.04x` pitch) + subtle denasal EQ (`-1.5 dB @ 1200 Hz`, `+0.8 dB @ 300 Hz`).
     - Bright ~7yo boy: `en-us-zeno` + gentle Praat (`1.08x` formant / `0.97x` pitch).
   - **Never** include `"fast pace"` in style instructions—generative TTS interprets `"fast pace"` literally (~280+ WPM!). Ask for *"natural warm storytelling pace"* instead.
   - **Automated Audio QA:** Run a `gemini-3.8-flash` transcript & completeness audit over every assembled scene WAV before rendering the video.
2. **Per-Line Silence Trimming & Automatic WPM Calibration ([scripts/calibrate_narration_wpm.py](./scripts/calibrate_narration_wpm.py)):**
   - Generative TTS varies across lines (~95 WPM on poetic openings vs ~220+ WPM on excited exclamations). Trim dead silence (`silenceremove`), tighten unusually long mid-line gaps cleanly, measure each spoken line's true WPM (`word_count / active_speech_minutes`), and apply pitch-preserving `atempo = clamp(TARGET_WPM / raw_wpm, 0.85, 1.24)` with `TARGET_WPM ≈ 158` when calibrating variable lines.
3. **Traditional Known Songs / Carols (FluidSynth Instrumental + Spoken Recitation Pattern):**
   - **API Limitation:** `gemini-3.8-flash-tts` drifts ~23–27 cents off pitch when singing a cappella, while `lyria-3-clip-preview` and `lyria-3.5` reject familiar carol prompts with `400 recitation` blocks or compose a `DIFFERENT_MELODY`.
   - **Verified Winning Pattern:** Render the exact public-domain sheet music MIDI score via **`FluidSynth` + `/usr/share/sounds/sf2/FluidR3_GM.sf2`** in a warm acoustic chamber ensemble (Celesta, subtle Glockenspiel, rolled Nylon Acoustic Guitar, Orchestral Harp, gentle Jingle Bells) + pair with **tempo-matched, phrase-locked cheerful spoken recitation** in the child character's approved voice (`SPOKEN_OK` verified by `gemini-3.8-flash` to reject accidental off-key singing). Carve `-2.8 dB @ 2.1 kHz` vocal-pocket EQ + subtle `-3.5 dB` dip during speech phrases, and duck continuous background music deeply (`-34.0 dB`) across carol spans so zero keys/tempos clash.
4. **Original Continuous Background Score (`lyria-3.5` or Procedural Celesta/Harp):**
   - Generate a cohesive ~3–4 minute background instrumental (using `lyria-3.5` for freeform mood scores or C-major MIDI/synthesized celesta+harp), loop cleanly with equal-power crossfade, carve a vocal-clarity EQ pocket (`-3.5 dB @ ~2.2 kHz`), and apply smooth 3-tier BGM ducking (`-14.5 dB` idle/pause, `-23.5 dB` speech, `-34.0 dB` carol/song spans). Note: `lyria-3.5` interactions require `http_options={"api_version": "v1beta"}` and `store=False`.

---

## 5. Phase 4: Printable Picture-Book PDF (`Option A1 Gold`) & Video Mastering

### A. Printable Picture-Book Standard (`11×8.5in` Landscape PDF via Headless Chrome)
When the user wants a printable storybook companion alongside or before the video:
- **Framing (`Option A1 Gold`):** Warm radial parchment (`#FEFBF3 → #F6ECD6`), single antique gold (`#D4A143`) perimeter rule (`inset: 0.24in`), four bell-and-holly watercolor corner vignettes, full-width `16:9` art (`9.60 × 5.40 in`) aligned strictly to text column width, and a delicate horizontal red/green/gold divider above the prose.
- **Typography:** `Fraunces` (display headings, highlighted carol verses with gold side-border + notes, italic emphasis words) paired with `Nunito` (`14.2pt` body prose). Keep body font size **100% uniform across every story page** (adjust spacing cleanly rather than shrinking font on busy pages).
- **Welcome, Epilogue & Duplex Cut-Out Hygiene:** Open the Welcome/Title page directly on parchment with a warm scene vignette (never a flat white character-turnaround sheet or heavy card box). Place detachable single-sided cut-out card sheets at the very back, each preceded by an explicit blank white separator page so home/duplex printing works cleanly.

### B. Crisp Sub-Pixel Video Rendering & 2-Pass VBR `< 20 MB` Mastering
Follow [scripts/render_storybook.py](./scripts/render_storybook.py):

1. **Zero-Jitter Sub-Pixel Camera Drift (`Tier 1 Invariant`):**
   - Render each scene at `1280x720`, `24 fps` in parallel worker processes using floating-point `PIL.Image.transform((1280, 720), Image.Transform.AFFINE, ..., resample=Image.Resampling.BICUBIC)` piped as raw RGB24 frames into `ffmpeg`. Never use `ffmpeg zoompan`.
   - Composite non-occluding read-along captions, opening title card, sub-shot cross-dissolves (`Image.blend` over ~0.35s), and programmatic math/educational overlays directly in the Pillow frame loop.
   - **Per-Subshot Non-Occluding Overlay Placement ([scripts/smart_layout.py](./scripts/smart_layout.py) + `layout_zones.json`):** Use a multimodal semantic zone pass (with offline CV fallback) per subshot rather than hardcoding bottom captions: default captions to `top_center` over sky/canopy/rafters, automatically drop captions to `bottom_center` when character heads, opening titles, or upper dream clouds occupy the top, exchange math chalkboard badges into non-overlapping bottom or open-sky zones, and split subtitle/badge intervals cleanly across subshot cuts.
   - When matching print-book aesthetics in video (`Option A1 Gold` frame), use the same warm parchment mat, single `#D4A143` gold hairline, corner bells, dedicated top math/pause ribbon zone, `992×558` rounded art window, and dedicated bottom caption stage.
   - **Per-Scene Cache Hashing (`Tier 1 Invariant`):** Always invalidate cached per-scene `.mp4` files using a hash of caption text, overlay badges, scene image mtime/hash, and audio mtime/hash—never clip duration alone!
   - Apply smooth `0.30s` (or warm-ivory) video/audio fade-in and fade-out per scene, then stitch all scenes instantaneously via `ffmpeg -f concat -safe 0 -c copy`.
2. **Deliver Both HQ Master & Crisp `< 20 MB` Shareable MP4 (`Tier 1 Invariant`):**
   - **Never** use tight single-pass VBV caps (`-maxrate 280k -bufsize 600k`) to hit `< 20 MB`—that starves scene-change keyframes (I-frames) and makes every scene start blurry for 1–2 seconds!
   - Always run **true 2-pass VBR** (`-c:v libx264 -preset medium/slow -tune animation -profile:v main -pix_fmt yuv420p -qcomp 0.85 -rc-lookahead 60 -b:v <calculated_kbps> -pass 1` then `-pass 2 -c:a aac -b:a 112k -movflags +faststart`, **without** tight `-maxrate`/`-bufsize` caps) sized to target `~18.3–18.5 MB` (`(18.3 * 8192 / duration_sec) - a_kbps` kbps).
   - **Verify Output Quality Before Delivering:** Confirm final file size `< 20.0 MB`, inspect extracted rendered MP4 PNG frames (captions, diagrams, math badges) via `view_file`, and run final `gemini-3.8-flash` audio verification directly on clips extracted from the final rendered MP4 (including BGM transitions and dialogue continuity).

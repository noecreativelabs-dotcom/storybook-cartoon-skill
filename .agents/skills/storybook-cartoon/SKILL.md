---
name: storybook-cartoon
description: >-
  End-to-end production workflow for creating illustrated children's storybook cartoon videos
  (2D picture-book illustrations, optional hybrid gemini-omni-1.2-flash AI motion clips,
  optional procedural 2D diagram/card animations, multi-voice character narration, optional
  beat-locked song/verse recitation, instrumental background music, printable picture-book PDFs,
  and crisp under-20MB 720p MP4s) using the Gemini API (gemini-nano-banana-2.1,
  gemini-omni-1.2-flash, gemini-3.8-flash-tts, lyria-3.5) and Python/ffmpeg/FluidSynth.
  Activate whenever the user wants to turn any story or script into an illustrated storybook
  video, animated picture-book movie, printable storybook PDF, or narrated cartoon.
---

# Illustrated Storybook Cartoon Video Skill (`storybook-cartoon`)

This skill encodes battle-tested procedures for turning **any** written children's story (narrative, adventure, bedtime, educational, seasonal, or musical) into a broadcast-clean, shareable (`< 20 MB`, `720p`) illustrated storybook video—and an optional printable picture-book PDF—with expressive multi-voice narration, custom background music, strict visual continuity, and cost discipline (typically `\$1–\$2.50` total API spend per 5–6 minute pure illustrated movie).

Read [references/lessons-learned.md](./references/lessons-learned.md) when troubleshooting continuity, scale, audio pacing, hybrid animation, or encoding artifacts, and adapt the starter templates in [scripts/](./scripts/) for each new story project.

---

## 0. Model Tier Mandate, Principled Override Authority & Self-Evolution Protocol

### A. Frontier Reasoning Model Mandate for Phase 1 (Planning & Storyboarding)
- **Why this matters:** Lightweight/fast models (e.g., Flash-Lite) produce sparse, 1-shot-per-paragraph storyboards that miss rapid conversational head-turns, comedic reaction close-ups, imagination cutaways, eye-line blocking, and visual storytelling cues—causing expensive downstream image regeneration.
- **Mandate:** **Phase 1 (Story Analysis, Production Bible, Spatial Blocking & Multi-Shot Storyboard)** MUST be performed by a **frontier reasoning model** (Pro tier).
  - If you are already running on a frontier reasoning model, design the full dense shot breakdown directly, relying on your own narrative and visual judgment rather than mechanical paragraph splitting.
  - If you are running on a lightweight model, **do not draft the storyboard yourself**: either delegate Phase 1 via `invoke_subagent(..., Model="pro")` or ask the user to switch the conversation to a frontier Pro model before generating any reference or scene art.

### B. Two-Tier Rule Architecture & Principled Override Authority
This skill separates rules into two distinct tiers:
1. **Tier 1 — Hard Technical & Platform Invariants (Keep Unless Platform Specs Change):**
   - Remote viewer `< 2 MB` proxy limit (`1920x1080` JPEG q88 `< 1 MB` saved assets).
   - Floating-point sub-pixel camera drift (`Pillow AFFINE + BICUBIC`) instead of `ffmpeg zoompan` (which shakes due to integer pixel rounding).
   - Per-scene fades + `ffmpeg -f concat -c copy` instead of giant 15+ input `xfade` graphs.
   - **Solo Per-Turn TTS (`gemini-3.8-flash-tts`) + `429` Fallback + Transcript Audit:** Synthesize **1 spoken turn per TTS API call** with zero `<short pause>` tags and zero silence-gap batch splitting (multi-turn DP batch splitting chops mid-sentence on ellipses `...` and counting pauses, leaking trailing words into later speakers' slots, and TTS can speak `<short pause>` aloud). Include automatic per-turn `429` fallback from `gemini-3.8-flash-tts` → `gemini-3.8-flash-lite-tts`, and run an automated per-scene `gemini-3.8-flash` transcript & speaker-order audit before video render.
   - **Per-Scene MP4 Cache Keying:** Hash `FX_VERSION` + caption/timing JSON + overlay badges + image/audio mtimes & sizes + AI clip start/mode/mtime + 2D animation script mtime/size (never duration alone, so caption-only polish rebuilds affected scenes fast while preserving untouched scenes and allowing instant recovery after an encode timeout).
   - True **2-pass VBR** (`-tune animation -qcomp 0.85 -rc-lookahead 60`, **no** tight single-pass `-maxrate`/`-bufsize` VBV choke) for `< 20 MB` `720p` videos so scene openings are razor-sharp from Frame 1.
   - **Direct-on-MP4 Visual Progression & Audio QA:** Extract multi-timestamp progression contact sheets (covering animated beats, AI clip transitions, captions, and fades) and direct audio slices from the final `< 20 MB` MP4, inspecting both visually (`view_file`) and with `gemini-3.8-flash`.
   - Explicit `"language"` code in `gemini-3.8-flash-tts` `speech_config` + per-line silence-trimmed WPM normalization + `.env` secret protection + living `PROJECT_PLAN.md` in every project directory so decisions survive compactions.
2. **Tier 2 — Creative, Structural & Workflow Heuristics (Explicitly Overridable!):**
   - Every shot-density guideline, continuity-chaining pattern, overlay style, WPM target, typography pairing, and audio mix number below is a **strong baseline, NOT a rigid constraint**.
   - **Override Authority:** A frontier reasoning model is **explicitly authorized and encouraged to override** any Tier 2 suggestion whenever it considers the rule and knows a better narrative, visual, or technical solution for the story at hand (or when newer Gemini models unlock cleaner capabilities).
   - **Transparency:** When overriding a Tier 2 heuristic, briefly note to the user in 1–2 sentences what default you are overriding and why your alternative works better.

### C. Cross-Conversation Self-Update Protocol (Mandatory)
This skill is a **living document** designed to improve across conversations (including remote/cloud conversations):
1. Whenever you override a heuristic—or discover a better prompt, continuity fix, API feature, or encoding improvement during user feedback—**wait for the user to verify that the result is better**.
2. Once the user confirms the alternative works better, **immediately update this `SKILL.md` (and [references/lessons-learned.md](./references/lessons-learned.md)) right inside that conversation** so the improved technique becomes the new baseline (or a documented branch option).
3. **Cloud Git Persistence:** When this skill lives inside a Git-backed workspace (e.g., `.agents/skills/storybook-cartoon/` cloned in a remote cloud conversation), stage, commit, and push the skill update (`git add .agents/skills/storybook-cartoon && git commit -m "skill(storybook-cartoon): <concise improvement>" && git push`) after confirming with the user if pushing to a shared remote, so every future cloud conversation inherits the upgraded skill automatically.

---

## 1. Upfront Scope, Cost & Environment Preflight

1. **Confirm Visual Mode, Animation Tier, Print Book & Living `PROJECT_PLAN.md` Upfront:**
   - **Illustrated Picture-Book Mode (Default, ~\$1–\$2.50 total):** High-craft 2D illustrations (`gemini-nano-banana-2.1`) + dense multi-shot cinematic coverage + sub-pixel camera drift + `gemini-3.8-flash-tts` + `lyria-3.5` (or FluidSynth for traditional sheet music).
   - **Procedural 2D Diagram/Card Animation Mode (`\$0` incremental API cost — Optional):** Programmatic 24 fps Pillow animations for structured counting, geometry, or puzzle sequences (stacks building up, pieces arcing across piles, geometric flips & locks)—zero API cost and strictly more accurate than generative AI video.
   - **Hybrid AI Motion Clips (`gemini-omni-1.2-flash`, ~\$0.42 per 6s `720p` clip — Optional):** Only add `gemini-omni-1.2-flash` (`~\$0.07/sec`) if the user wants organic character motion or comedic physical transformations. Always generate and get user sign-off on **1 single pilot clip** before rendering a multi-clip bundle.
   - **Printable Picture-Book Companion (Optional):** Confirm early whether the user wants video only, print PDF only, or both (and whether to finalize print art/text first before narrating the video).
   - **Living Project Plan:** Create `projects/<story-slug>/PROJECT_PLAN.md` during Phase 1 and update it after every milestone (locked art style, typography/voice choices, verified assets, bug fixes, open items) so long multi-round projects never lose decisions across conversation compactions.
   - Remind users using Google AI Studio credits to enable **Prepay** with **Auto-Reload OFF** and set a **Monthly Spend Cap** so surprise charges are impossible.
2. **Self-Contained Media Stack & API Key Hygiene:**
   - Install user-local dependencies if missing: `pip3 install --user google-genai imageio-ffmpeg Pillow numpy`. Use `imageio_ffmpeg.get_ffmpeg_exe()` when `ffmpeg` is not on system `PATH`. If synthesizing authentic public-domain sheet music / songs, install `fluidsynth fluid-soundfont-gm` (`FluidR3_GM.sf2`).
   - Store API keys in `.env` (`chmod 600`) and ensure `.env` is listed in `.gitignore` before any `git` operation. Never echo raw keys.
   - Prefer direct Linux/workspace Python SDK execution over cross-OS browser automation tools when generating media. Even in cloud conversations, direct `google-genai` API calls (`gemini-nano-banana-2.1`) remain preferable to browser UIs because exact multi-image reference chaining, reproducible prompt scripts, automatic `< 1 MB` compression, and zero login/UI/anti-bot friction outweigh the minimal ~\$2 API cost (users can still drop manually created images into `assets/scenes/` anytime).

---

## 2. Phase 1: Dense Multi-Shot Storyboard, Script Hygiene & Production Bible (Frontier Model)

Do **not** merely assign one static wide image per paragraph. Break the story down like a seasoned animation director:

1. **Extract Every Visual & Narrative Beat (`storyboard.json` + `production_bible.md`):**
   - **Wide Establishing Shots:** Introduce each new location/time block once so the viewer understands the full spatial geography.
   - **Action & Head-Turn Sub-Shots (`scene_06a`, `scene_06b`, etc.):** Split rapid back-and-forth exchanges (e.g., a speaker facing Group A, then turning sharply toward an interruption in Group B, pointing left, spinning right) into dedicated sub-shots so visuals match the exact physical action in the narration.
   - **Expressive Reaction Close-Ups:** Cut in close when characters giggle, whisper, look puzzled, react to a surprise, or sketch/examine a key prop. When story objects come alive from picture cards or books, render them as expressive **full-bodied 3D illustrated characters** leaping off the page/card — not flat pasted copies.
   - **Imagination & Off-Screen Cutaways:** Whenever characters talk about, calculate, or imagine something off-screen (e.g., distant landscapes, imagined creatures, counting scenarios, or flashbacks), cut away to a vivid full-frame visualization rather than holding a static wide talking-head shot for 45 seconds!
   - **On-Screen Educational / Diagram Cues *(Optional — for educational or puzzle stories)*:**
     - Use **programmatic Pillow overlays / compositors** for crisp multi-step equations, labels, and counting diagrams rather than trusting generative image models with exact text/math. When rendering card/tile grids (e.g., `6 × 7`, `12 × 13`), enforce **equal horizontal and vertical unit spacing (`square tiles + uniform gaps`)** so rectangular arrays truly look rectangular rather than misleadingly square.
     - Keep interactive **"Your Turn!" pause diagrams spoiler-free** (use neutral `?` badges/sparkles rather than directional solution arrows).
   - **Print vs. Video Script Adaptation, Tightening & Visual-First Reactions:** Keep lush descriptive prose in the print book while letting video scripts drop redundant print attribution tags (*"she said"*, *"he gasped"*) **and** cut narration that animations or self-evident visuals already show (e.g., describing a movement or diagram label viewers can plainly read on screen). On animated comedic transformations, inspect actual clip frames first, play synced SFX over the silent buildup, and start the character's verbal reaction strictly **after** viewers see the visual punchline.
   - Aim to keep individual visuals on screen for **~5–13 seconds** on average so the film feels alive and well-paced.

2. **Split Reference Sheets Strictly by Cast Group & Prop-Clean Settings:**
   - **Never** combine unrelated cast groups on one character sheet (e.g., keep `ref_children.jpg`, `ref_parents_only.jpg`, and `ref_teachers_only.jpg` separate)—otherwise image models will pull extra characters into scenes where they don't belong ("cast photobombing").
   - Keep **setting reference sheets (`ref_*.jpg`) 100% free of temporary props** (no picnic mats, bags, books, or characters), so later scenes in that location aren't polluted by leftover props.

---

## 3. Phase 2: Illustration Generation & Self-Audit Checklist (`gemini-nano-banana-2.1`)

Generate and review in gated batches (**References → First 4–5 Scenes → Remaining Location Blocks**):

1. **Master-Shot Continuity Chaining Within Each Location Block:**
   - For consecutive scenes in the same place and time (e.g., a multi-beat classroom, living-room, or outdoor sequence), generate and lock **one master establishing shot** first, then pass **that master scene image itself** (not just the empty background sheet) as the primary reference anchor for follow-up angles and beats in that block.
2. **Enforce Real-World Scale, Eye-Lines, Seating & Cast Counts in Prompts:**
   - **Scale Anchors:** Always state eye-level camera perspective and concrete physical ratios (*"7-foot wooden doorways towering above an 8-year-old child; 25-foot mature trees where seated characters reach only the lower trunk"*). When chaining shots at the same camera setup, state *"KEEP EXACT SAME CAMERA DISTANCE AND CHARACTER-TO-BACKGROUND SCALE AS ANCHOR IMAGE"*. Never drift child/sibling height ratios across consecutive shots.
   - **Prevent Clone/Duplicate Characters on Movement:** When moving a character from their spot in an anchor image, state the exact total person count (*"EXACTLY THREE PEOPLE TOTAL — ONLY ONE Father"*) and explicitly instruct removal from the old position.
   - **Natural Seating & Eye-Lines:** Seat characters on concrete props/furniture rather than awkward hovering squats or cross-frame reaching behind foreground objects, and explicitly direct facing (*"Parent turns LEFT toward Child so they make warm eye contact"*).
   - **Drawn vs. 3D Props:** Specify *"drawn in flat white chalk lines on the slate (NOT real 3D objects)"* when characters sketch items on boards or paper.
3. **Mandatory `< 1 MB` Save Optimization & Visual Self-Audit (`view_file`):**
   - Immediately resize/save every generated JPEG to `1920x1080`, `quality=88, optimize=True` (`~450–750 KB`) so it stays safely below the `2 MB` remote IDE viewer proxy limit (`Tier 1 Invariant`).
   - **Visually inspect every single generated image via `view_file`** before moving on: check cast count (no clones/photobombs), character-to-architecture scale, height ratios, eye-lines, prop cleanliness, and any diagram/text accuracy. Regenerate defective frames immediately before presenting to the user.
4. **Hybrid AI-Scene + Programmatic Perspective & 3-Layer Z-Depth Compositing *(Optional — for exact counting grids & diagram sight gags)*:**
   - **Perspective Floor/Tabletop Grids:** Never rely on AI image generation for dense custom tile/card arrays (AI invents generic artwork or flips vertical columns into horizontal rows). Generate the room & characters chained to your prop style sheet and prior scene anchors, cleanly erase scrambled AI props by sampling strictly inside verified rug/floor color pixels with matching texture, and composite exact sprite PNGs via `PIL.Image.Transform.PERSPECTIVE` (even painting an active piece cleanly into a character's hand).
   - **3-Layer Z-Depth Sight Gags on Exact Geometric Holes:** When a character pokes through an exact geometric gap in a diagram, render the exact wall/grid programmatically, generate matching **back** (tail/body) and **front** (head/arms) illustrated sprites on pure `#FFFFFF` (flood-fill alpha-masked), and layer them: **back sprite behind wall → programmatic grid with gap → front sprite clipped cleanly to the inner gap edges**.

---

## 4. Phase 3: Multi-Voice Narration, Optional Songs & Music (`gemini-3.8-flash-tts` + `lyria-3.5` / `FluidSynth`)

1. **Authentic Cast Voices, Young-Cast De-Nasaling, Previews & Solo Per-Turn Synthesis (`gemini-3.8-flash-tts`):**
   - **Tier 1 Invariant:** Synthesize **1 spoken turn per API call** (`solo_<turn>.wav`) with zero `<short pause>` tags and zero multi-turn silence-gap DP splitting, and include automatic per-turn `429` fallback (`gemini-3.8-flash-tts` → `gemini-3.8-flash-lite-tts`). Multi-turn batch splitting breaks mid-sentence on ellipses (`...`), counting cadences, and dramatic pauses.
   - **Tier 1 Invariant (Structured `speechMetadata` Only!):** **Never** prepend `"Style: ...\nSpeak this line naturally:\n"` inside the `"text"` string—Gemini TTS intermittently reads inline style directions aloud! Always pass pure spoken text in `"text"` and place style/mood directions exclusively in `"speechMetadata": {"style": ...}`, backed by a per-line duration sanity check (`dur <= max(5.5, words * 0.68)`).
   - **Tier 1 Invariant (Raw Key + AI Studio Prepay/Ultra Credits):** Google AI Studio (`generativelanguage.googleapis.com`) rejects `Authorization: Bearer` proxy secrets (`HTTP 401`); request Gemini API keys as `kind="raw_secret"` sent via `x-goog-api-key`. On `HTTP 402` for Google AI Pro/Ultra accounts, remind the user to claim monthly credits in the AI Studio left sidebar and keep a `> $0` paid Prepay balance on the same Cloud project.
   - **Tier 1 Invariant:** Always pass `"language": "<BCP-47>"` (e.g., `"en-US"`, `"en-GB"`, `"en-IN"`, `"es-ES"`) inside `speech_config`—style prompts alone let voices drift accents.
   - **Example De-Nasaled Children's Cast Recipe (English — adapt freely for other ages/accents):**
     - Warm storyteller narrator: `Aoede` or `Kore` (raw `-16.0 dBFS`, no synthetic pitch shift).
     - Clear non-nasal ~8–10yo girl: `Leda` + gentle Praat (`1.05x` formant / `1.04x` pitch) + subtle denasal EQ (`-1.5 dB @ 1200 Hz`, `+0.8 dB @ 300 Hz`).
     - Bright ~6–7yo boy: `en-us-zeno` + gentle Praat (`1.08x` formant / `0.97x` pitch).
     - Adult voices: `Aoede` (warm mother/woman), `Charon` (warm father/man), `Puck` (lively comic adult/teacher).
   - **Crisp Interjection Rule:** Never include generic `"fast pace"` (which pushes generative TTS to ~280+ WPM), yet explicitly prompt brisk single-word callouts so TTS doesn't stretch them melodramatically (*"Say the callout cleanly and briskly in ONE quick crisp beat, do NOT stretch"*).
   - **Non-Destructive Audio Preview Gating:** When iterating on pacing or song tempo mid-project, synthesize isolated preview MP3s in a scratch folder (`assets/audio/preview/`) without altering production WAVs; once approved, import those exact approved preview WAVs straight into production to eliminate regeneration drift.
   - **Automated Audio QA:** Run a `gemini-3.8-flash` transcript & completeness audit over assembled scene WAVs before rendering the video.
2. **Per-Line Silence Trimming & Automatic WPM Calibration ([scripts/calibrate_narration_wpm.py](./scripts/calibrate_narration_wpm.py)):**
   - Generative TTS varies across lines (~95 WPM on poetic openings vs ~220+ WPM on excited exclamations). Trim dead silence (`silenceremove`), tighten unusually long mid-line gaps cleanly, measure each spoken line's true WPM (`word_count / active_speech_minutes`), and apply pitch-preserving `atempo = clamp(TARGET_WPM / raw_wpm, 0.85, 1.24)` with `TARGET_WPM ≈ 158` when calibrating variable lines.
3. **Traditional Known Songs & Verses *(Optional — Atomic Beat-Locked FluidSynth + Spoken Recitation)*:**
   - **API Limitation:** `gemini-3.8-flash-tts` drifts ~23–27 cents off pitch when singing a cappella, while `lyria-3-clip-preview` and `lyria-3.5` reject familiar copyrighted/traditional song prompts with `400 recitation` blocks or compose a `DIFFERENT_MELODY`.
   - **Full Brisk Verses > Mid-Verse Fades:** On familiar cumulative songs or nursery rhymes, even gradual cosine fades mid-verse sound truncated; prefer playing complete verses at a lively tempo (`~145–152 BPM`) with full lyrics displayed cleanly.
   - **Atomic Per-Line Downbeat Locking:** Never synthesize an entire multi-line verse countdown as one continuous speech block—connected lines skip natural musical breaths and finish ~2s before the final chord. Synthesize **each lyric line separately**, leave finale phrases un-crushed (`tighten_gaps=None`), relax target BPM slightly if needed (capped at `1.16x` pitch-preserving `atempo`), and anchor every line onto its exact `FluidSynth` sheet-music MIDI downbeat (`/usr/share/sounds/sf2/FluidR3_GM.sf2`) so the final tonic resolution lands right on cue (`drift <= ±0.15s`, `SPOKEN_OK` verified). Carve `-2.8 dB @ 2.1 kHz` vocal-pocket EQ + `-3.5 dB` smooth dip during speech, and duck continuous BGM (`-34.0 dB`) across song spans.
4. **Original Continuous Background Score (`lyria-3.5` or Procedural Acoustic/MIDI):**
   - Generate a cohesive ~2–4 minute instrumental score matching the story's mood and cultural setting via `lyria-3.5` (always purely instrumental, no vocals), loop cleanly with equal-power crossfade, carve a vocal-clarity EQ pocket (`-3.5 dB @ ~2.2 kHz`), and apply smooth BGM ducking (sidechain compression or 3-tier gain automation: `-14.5 dB` idle/pause, `-23.5 dB` speech, `-34.0 dB` song spans). Note: `lyria-3.5` interactions require `http_options={"api_version": "v1beta"}` and `store=False`.
5. **Split-Line Cut Continuity & Flexible Foley SFX Anchoring:**
   - To run a character's explanation live across a wide-to-close-up or diagram cut without re-calling TTS, split the locked multi-sentence clip at its inter-sentence silence gap with short `~8–10ms` linear edge tapers and tighten the transition fade (`~0.10s`) across the cut.
   - Support three SFX anchor modes per line tuple `(sfx, line_idx, rel_t, vol)`: speech-onset (`line_idx >= 0, rel_t >= 0`), speech-end (`line_idx >= 0, rel_t < 0`, landing a crisp *CLICK!* right on a closing word), and absolute scene-start (`line_idx == -1`, syncing clicks to procedural animations or silent visual beats).

---

## 5. Phase 4: Printable Picture-Book PDF & Video Mastering

### A. Printable Picture-Book Standard (`11×8.5in` Landscape PDF via Headless Chrome — Optional)
When the user wants a printable storybook companion alongside or before the video:
- **Page Framing (Adapt Palette & Motifs to Story):** Warm radial parchment or cream paper (`#FEFBF3 → #F6ECD6`), single accent perimeter rule (e.g., antique gold `#D4A143`, `inset: 0.24in`), optional story-themed watercolor corner vignettes (botanical, nautical, celestial, seasonal, etc.), `16:9` art (`9.40 × 5.29 in` for ages 8+ or `9.60 × 5.40 in` for younger readers), and a delicate horizontal divider above the prose.
- **Bookstore Hardcover Typography:**
  - **Ages 8+ Default:** Crisp 3-tier hierarchy—**`Fraunces`** (display titles & folios), **`Vollkorn`** literary serif (**`12.8pt`**, `1.48` line-height, `font-variant-numeric: lining-nums;`, regular `400` with accent-color bold-italic emphasis) inside a **centered `8.15in` measure** (`~68–78` chars/line), and **`Nunito`** strictly for compact UI labels, pause pills, and optional footer concept ribbons.
  - **Early Readers (Ages 4–6 Option):** Clean sans-serif **`14.2pt Nunito`** body prose.
  - **Uniformity Rule:** Keep body font size **100% uniform** across every story page—never shrink font on busy pages; tighten prose or split onto two spreads instead.
- **Formula Locking & Selective Ribbons *(for educational/math books)*:** Bind short inline equations (`3 × 3 = 9`, short tuples) with `&nbsp;` so formulas never split across a line break, and render footer concept ribbons **selectively** on discovery/recap spreads so narrative and pause pages stay uncluttered.
- **Welcome Page, Back-Matter & Duplex Hygiene:** Open the Welcome/Title page directly on paper with a warm story vignette (never a flat white character-turnaround sheet or heavy card box). If including an Activity Sheet for ages 8+, add a **"Spot the Trap!"** non-example challenge + upside-down answer key. Place any detachable single-sided cut-out/activity sheets at the very back, each backed by an explicit blank white separator page so duplex printing works cleanly.
- **Mandatory Children's Book Editor Gate (Direct `view_file` PDF Audit):** Before finalizing any print PDF, inspect every rendered page directly via `view_file` (works even without `pdftoppm`) wearing a Children's Book Editor hat: verify (1) zero mystery/puzzle spoilers, (2) clear pacing with one key beat per spread (plus brief backstory/recap for sequels), (3) crisp, unambiguous phrasing (especially on educational questions or *"Your Turn!"* prompts), (4) natural dialogue flow across page turns, and (5) zero single-word widows or broken inline formulas.

### B. Crisp Sub-Pixel Video, Optional Hybrid Motion & 2-Pass VBR `< 20 MB` Mastering
Adapt [scripts/render_storybook.py](./scripts/render_storybook.py) (plus optional custom procedural 2D animation modules when needed):

1. **Zero-Jitter Sub-Pixel Camera Drift & Hybrid Animation Layering:**
   - **Static Scenes (`Tier 1 Invariant`):** Render at `1280x720`, `24 fps` in parallel worker processes using floating-point `PIL.Image.transform((1280, 720), Image.Transform.AFFINE, ..., resample=Image.Resampling.BICUBIC)` piped as raw RGB24 frames into `ffmpeg`. Never use `ffmpeg zoompan`.
   - **AI Motion Clips (`single` vs. `interp`, Optional):** Mute AI clip audio tracks (retaining master dialogue + SFX + BGM); apply `1.000` scale-matched gentle breathing drift before/after `"single"` clips with `0.22s` blend-in / `0.35s` blend-out; recalculate every clip `start_sec` cue whenever audio edits shorten scene lengths.
   - **Procedural 2D Diagram/Card Animations (`\$0`, Optional):** Pre-bake drop-shadow RGBA sprites once at inner-window size (`992×558`, ~3.75× faster than `1920×1080`), extract assets self-contained from permanent `assets/references/` files, animate smooth eased Bezier trajectories and rigid centroid rotations (keeping icons upright to prevent upside-down crossfade ghosting), and crossfade onto static book diagrams **only** when the static image matches the landed end state. Prefer **show-don't-list foreground highlight overlays** (lighting up groups with synced chimes instead of reciting long lists aloud), **action-over-line motion** (landing click/lock foley right at the setup line's end), and brisk **`2.0s` *"Your Turn!"* pause rings** (`~175–180 WPM` educational cadence, `0.24s` inter-line breaths) so viewers can pause manually without bloating runtime.
   - **Non-Occluding Overlays ([scripts/smart_layout.py](./scripts/smart_layout.py)) & Framing:** Place captions dynamically via `smart_layout.py` over safe backdrop zones, or use a dedicated storybook border frame (rounded art window + top ribbon + bottom caption stage). Tighten cut fades (`~0.10s`) across continuous split-dialogue cuts.
   - **Per-Scene Cache Hashing (`Tier 1 Invariant`):** Hash `FX_VERSION` + caption/timing JSON + overlay badges + scene image/WAV + AI clip offsets/mtimes + 2D animation module mtimes in a per-scene cache directory—never clip duration alone!
   - **Stitch & Peaceful Finale Dissolve:** Apply `0.22s–0.30s` transitions per scene, close the final scene with a generous `~2.4s` tail, **`1.40s` cosine visual dissolve**, and **`2.40s` raised-cosine BGM fadeout**, and stitch instantaneously via `ffmpeg -f concat -safe 0 -c copy`.
2. **Deliver Both HQ Master & Crisp `< 20 MB` Shareable MP4 (`Tier 1 Invariant`):**
   - **Never** use tight single-pass VBV caps (`-maxrate 280k -bufsize 600k`) to hit `< 20 MB`—that starves scene-change keyframes (I-frames) and makes every scene start blurry for 1–2 seconds!
   - Always run **true 2-pass VBR** (`-c:v libx264 -preset medium/slow -tune animation -profile:v main -pix_fmt yuv420p -qcomp 0.85 -rc-lookahead 60 -b:v <calculated_kbps> -pass 1` then `-pass 2 -c:a aac -b:a 112k -movflags +faststart`, **without** tight `-maxrate`/`-bufsize` caps) sized to target `~18.3–18.5 MB` (`(18.3 * 8192 / duration_sec) - a_kbps` kbps).
   - **Direct-on-MP4 Visual Progression & Audio QA:** Confirm final file size `< 20.0 MB`, inspect multi-timestamp progression contact sheets (animated transitions, overlays, captions, and end fade) directly extracted from the final MP4 via `view_file`, and run `gemini-3.8-flash` audio verification directly on slices extracted from the final rendered MP4 using **exact cumulative scene boundaries** computed from `timings.json` (never guessed timestamps).

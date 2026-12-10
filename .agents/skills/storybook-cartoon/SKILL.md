---
name: storybook-cartoon
description: >-
  End-to-end production workflow for creating illustrated children's storybook cartoon videos
  (2D picture-book illustrations, hybrid gemini-omni-1.2-flash AI motion clips, procedural 2D
  card/diagram animations, multi-voice character narration, beat-locked carol recitation,
  instrumental background music, printable picture-book PDFs, and crisp under-20MB 720p MP4s)
  using the Gemini API (gemini-nano-banana-2.1, gemini-omni-1.2-flash, gemini-3.8-flash-tts,
  lyria-3.5) and Python/ffmpeg/FluidSynth.
  Activate whenever the user wants to turn a story or script into an illustrated storybook video,
  animated picture-book movie, printable storybook PDF, or narrated cartoon.
---

# Illustrated Storybook Cartoon Video Skill (`storybook-cartoon`)

This skill encodes battle-tested procedures for turning a written story into a broadcast-clean, shareable (`< 20 MB`, `720p`) illustrated storybook video (and optional printable picture-book PDF) with expressive multi-voice narration, custom background music, strict visual continuity, and cost discipline (typically `\$1–\$2.50` total API spend per 5–6 minute pure illustrated movie).

Read [references/lessons-learned.md](./references/lessons-learned.md) when troubleshooting continuity, scale, audio pacing, hybrid animation, or encoding artifacts, and adapt the reference templates in [scripts/](./scripts/) for each new story project.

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
   - **Solo Per-Turn TTS (`gemini-3.8-flash-tts`) + `429` Fallback + Transcript Audit:** Synthesize **1 spoken turn per TTS API call** with zero `<short pause>` tags and zero silence-gap batch splitting (multi-turn DP batch splitting chops mid-sentence on ellipses `...` and counting pauses, leaking trailing words into later speakers' slots, and TTS can speak `<short pause>` aloud). Include automatic per-turn `429` fallback from `gemini-3.8-flash-tts` → `gemini-3.8-flash-lite-tts`, and run an automated per-scene `gemini-3.8-flash` transcript & speaker-order audit before video render.
   - **Per-Scene MP4 Cache Keying:** Hash `FX_VERSION` + caption/timing JSON + overlay badges + image/audio mtimes & sizes + Omni clip start/mode/mtime + 2D animation script mtime/size (never duration alone, so caption-only polish rebuilds affected scenes fast while preserving untouched scenes and allowing instant recovery after an encode timeout).
   - True **2-pass VBR** (`-tune animation -qcomp 0.85 -rc-lookahead 60`, **no** tight single-pass `-maxrate`/`-bufsize` VBV choke) for `< 20 MB` `720p` videos so scene openings are razor-sharp from Frame 1.
   - **Direct-on-MP4 Visual Progression & Audio QA:** Extract multi-timestamp progression contact sheets (covering 2D card flights, AI clip transitions, captions, and fades) and direct audio slices from the final `< 20 MB` MP4, inspecting both visually (`view_file`) and with `gemini-3.8-flash`.
   - Explicit `"language"` code in `gemini-3.8-flash-tts` `speech_config` + per-line silence-trimmed WPM normalization + `.env` secret protection + living `PROJECT_PLAN.md` in every project directory so decisions survive compactions.
2. **Tier 2 — Creative, Structural & Workflow Heuristics (Explicitly Overridable!):**
   - Every shot-density guideline, continuity-chaining pattern, overlay style, WPM target, and audio mix number below is a **strong baseline, NOT a rigid constraint**.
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
   - **Illustrated Picture-Book Mode (Default, ~\$1–\$2.50 total):** High-craft 2D illustrations (`gemini-nano-banana-2.1`) + dense multi-shot cinematic coverage + sub-pixel camera drift + `gemini-3.8-flash-tts` + `lyria-3.5` / FluidSynth.
   - **Procedural 2D Diagram/Card Animation Mode (`\$0` incremental API cost):** Programmatic 24 fps Pillow animations (`render_2d_card_animations.py`) for structured math/counting sequences (staircases building up, cards arcing across stacks, geometric 180° flips & locks)—zero API cost and strictly more mathematically accurate than generative AI video.
   - **Hybrid AI Motion Clips (`gemini-omni-1.2-flash`, ~\$0.42 per 6s `720p` clip):** Only add `gemini-omni-1.2-flash` (`~\$0.07/sec`) if the user wants organic character motion or comedic physical transformations. Always generate and get user sign-off on **1 single pilot clip** before rendering a multi-clip bundle.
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
   - **Print vs. Video Script Adaptation, Tightening & Visual-First Reactions:** Keep lush descriptive prose in the print book while letting video scripts drop redundant print attribution tags (*"Maya said"*, *"he gasped"*) **and** cut narration that animations or self-evident diagrams already show (e.g., flying birds during carols, *"Day 5—a staircase from one to five"* over labeled diagrams, or *"Click! They locked together"* after a flip animation). On animated comedic transformations, inspect actual clip frames first, play synced SFX over the silent buildup, and start the character's verbal reaction (*"Ooh la la!"*) strictly **after** viewers see the transformation.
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
3. **Mandatory `< 1 MB` Save Optimization & Visual Self-Audit (`view_file`):**
   - Immediately resize/save every generated JPEG to `1920x1080`, `quality=88, optimize=True` (`~450–750 KB`) so it stays safely below the `2 MB` remote IDE viewer proxy limit (`Tier 1 Invariant`).
   - **Visually inspect every single generated image via `view_file`** before moving on: check cast count (no clones/photobombs), character-to-architecture scale, sibling height ratios, eye-lines, prop cleanliness, and diagram/slate text accuracy. Regenerate defective frames immediately before presenting to the user.
4. **Hybrid AI-Scene + Programmatic Perspective & 3-Layer Z-Depth Compositing (Solving AI Math Limits):**
   - **Perspective Floor/Tabletop Grids:** Never rely on AI image generation for dense custom card arrays (AI invents generic holiday cards or flips vertical columns into horizontal rows). Generate the room & characters chained to `ref_cards_style.jpg` and prior scene anchors, cleanly erase scrambled cards by sampling strictly inside verified rug/floor color pixels (e.g., `R - G > 28` for burgundy rugs) with matching woven texture, and composite exact `cards_cutout/` sprites via `PIL.Image.Transform.PERSPECTIVE` (even painting an active card directly into a character's hand).
   - **3-Layer Z-Depth Sight Gags on Exact Math Holes:** When a character pokes through an exact geometric gap (e.g., a 3-card hole in an uneven staircase), render the exact card wall programmatically, generate matching **back** (tail/rump/feet) and **front** (head/neck) watercolor sprites on pure `#FFFFFF` (flood-fill alpha-masked), and layer them: **back sprite behind wall → card wall with dashed hole → front sprite clipped cleanly to the inner hole edges**.

---

## 4. Phase 3: Multi-Voice Narration, Traditional Carols & Music (`gemini-3.8-flash-tts` + `FluidSynth` / `lyria-3.5`)

1. **Authentic Cast Voices, Young-Cast De-Nasaling, Previews & Solo Per-Turn Synthesis (`gemini-3.8-flash-tts`):**
   - **Tier 1 Invariant:** Synthesize **1 spoken turn per API call** (`solo_<turn>.wav`) with zero `<short pause>` tags and zero multi-turn silence-gap DP splitting, and include automatic per-turn `429` fallback (`gemini-3.8-flash-tts` → `gemini-3.8-flash-lite-tts`). Multi-turn batch splitting breaks mid-sentence on ellipses (`...`), counting cadences, and dramatic pauses.
   - **Tier 1 Invariant:** Always pass `"language": "<BCP-47>"` (e.g., `"en-IN"` or `"en-US"`) when regional accent anchoring is required—style prompts alone let voices like `Zephyr` drift.
   - **Proven General/Holiday Children's Cast Recipe (De-Nasaled & Natural):**
     - Warm young-woman storyteller: `Aoede` (raw `-16.0 dBFS`, no synthetic pitch shift).
     - Clear non-nasal ~9yo girl: `Leda` + gentle Praat (`1.05x` formant / `1.04x` pitch) + subtle denasal EQ (`-1.5 dB @ 1200 Hz`, `+0.8 dB @ 300 Hz`).
     - Bright ~7yo boy: `en-us-zeno` + gentle Praat (`1.08x` formant / `0.97x` pitch).
   - **Tight Callouts Without Stretching (`"Maya!"` Rule):** Never include generic `"fast pace"` (which pushes generative TTS to ~280+ WPM), yet explicitly prompt brisk interjections to avoid elongated single-word drama (*"Say 'Maya!' cleanly and briskly in ONE quick crisp beat, do NOT stretch"*).
   - **Non-Destructive Audio Preview Gating:** When iterating on song tempo or scene pacing mid-project, synthesize isolated preview MP3s in a separate scratch folder (`assets/audio/v5_preview_brisk/`) without altering production WAVs; once approved, import those exact approved preview WAVs straight into production to eliminate regeneration drift.
   - **Automated Audio QA:** Run a `gemini-3.8-flash` transcript & completeness audit over assembled scene WAVs before rendering the video.
2. **Per-Line Silence Trimming & Automatic WPM Calibration ([scripts/calibrate_narration_wpm.py](./scripts/calibrate_narration_wpm.py)):**
   - Generative TTS varies across lines (~95 WPM on poetic openings vs ~220+ WPM on excited exclamations). Trim dead silence (`silenceremove`), tighten unusually long mid-line gaps cleanly, measure each spoken line's true WPM (`word_count / active_speech_minutes`), and apply pitch-preserving `atempo = clamp(TARGET_WPM / raw_wpm, 0.85, 1.24)` with `TARGET_WPM ≈ 158` when calibrating variable lines.
3. **Traditional Known Songs / Carols (Atomic Beat-Locked FluidSynth + Spoken Recitation Pattern):**
   - **API Limitation:** `gemini-3.8-flash-tts` drifts ~23–27 cents off pitch when singing a cappella, while `lyria-3-clip-preview` and `lyria-3.5` reject familiar carol prompts with `400 recitation` blocks or compose a `DIFFERENT_MELODY`.
   - **Full Brisk Verses > Mid-Verse Fades:** On familiar cumulative songs, even gradual cosine fades mid-verse sound truncated; prefer playing complete verses at a lively tempo (`~145–152 BPM`) with full lyrics displayed cleanly.
   - **Atomic Per-Line Downbeat Locking:** Never synthesize an entire multi-line countdown (*"four calling birds, three French hens, two turtle doves, and a partridge in a pear tree!"*) as one block—connected lines skip natural musical breaths and finish ~2s before the final chord. Synthesize **each gift/lyric line separately**, leave finale phrases un-crushed (`tighten_gaps=None`), relax target BPM slightly if needed (capped at `1.16x` pitch-preserving `atempo`), and anchor every line onto its exact `FluidSynth` sheet-music MIDI downbeat (`/usr/share/sounds/sf2/FluidR3_GM.sf2`) so the final tonic `C5` resolution lands right on cue (`drift <= ±0.15s`, `SPOKEN_OK` verified). Carve `-2.8 dB @ 2.1 kHz` vocal-pocket EQ + `-3.5 dB` smooth dip during speech, and duck continuous BGM (`-34.0 dB`) across carol spans.
4. **Original Continuous Background Score (`lyria-3.5` or Procedural Celesta/Harp):**
   - Generate a cohesive ~3–4 minute background instrumental (using `lyria-3.5` for freeform mood scores or C-major MIDI/synthesized celesta+harp), loop cleanly with equal-power crossfade, carve a vocal-clarity EQ pocket (`-3.5 dB @ ~2.2 kHz`), and apply smooth 3-tier BGM ducking (`-14.5 dB` idle/pause, `-23.5 dB` speech, `-34.0 dB` carol/song spans). Note: `lyria-3.5` interactions require `http_options={"api_version": "v1beta"}` and `store=False`.
5. **Split-Line Cut Continuity & Flexible Foley SFX Anchoring:**
   - To run a character's explanation live across an establishing-to-top-down cut without re-calling TTS, split the locked multi-sentence clip at its inter-sentence silence gap with short `~8–10ms` linear edge tapers (`"Nobody needs cutting!"` on Scene A → fast `0.10s` visual cut → `"Watch what happens..."` synced to Scene B's animation).
   - Support three SFX anchor modes per line tuple `(sfx, line_idx, rel_t, vol)`: speech-onset (`line_idx >= 0, rel_t >= 0`), speech-end (`line_idx >= 0, rel_t < 0`, landing a crisp *CLICK!* right at `"yours!"`), and absolute scene-start (`line_idx == -1`, syncing clicks to procedural card flights or silent transformation beats).

---

## 5. Phase 4: Printable Picture-Book PDF (`Option A1 Gold`) & Video Mastering

### A. Printable Picture-Book Standard (`11×8.5in` Landscape PDF via Headless Chrome)
When the user wants a printable storybook companion alongside or before the video:
- **Framing (`Option A1 Gold`):** Warm radial parchment (`#FEFBF3 → #F6ECD6`), single antique gold (`#D4A143`) perimeter rule (`inset: 0.24in`), four bell-and-holly watercolor corner vignettes, `16:9` art (`9.40 × 5.29 in` for ages 8+ or `9.60 × 5.40 in` for younger readers), and a delicate horizontal red/green/gold divider above the prose.
- **Bookstore Hardcover Typography (Ages 8+ Default):** Use a crisp 3-tier hierarchy—**`Fraunces`** (display titles & folios), **`Vollkorn`** literary serif (**`12.8pt`**, `1.48` line-height, `font-variant-numeric: lining-nums;`, regular `400` with `#962D30` bold-italic emphasis) inside a **centered `8.15in` measure** (`~68–78` chars/line), and **`Nunito`** strictly for compact UI labels, pause pills, and footer math ribbons. *(Keep `14.2pt Nunito` as an option for early readers ages 4–6; keep body font size **100% uniform** across every story page—never shrink font on busy pages.)*
- **Formula Locking & Selective Math Ribbons:** Bind short inline equations (`3 × 3 = 9`, `6 × 6 = 36`, short tuples) with `&nbsp;` in `format_book_prose()` so formulas never split across a line break, and render footer math ribbons **selectively** on mathematical discovery/recap spreads (`KEY_MATH_SCENES`) so narrative and pause pages stay uncluttered.
- **Welcome, Activity Page & Duplex Cut-Out Hygiene:** Open the Welcome/Title page directly on parchment with a warm scene vignette (never a flat white character-turnaround sheet or heavy card box). For ages 8+, include a **"Spot the Trap!"** non-example puzzle + upside-down answer key on the Activity Sheet. Place detachable single-sided cut-out card sheets at the very back, each backed by an explicit blank white separator page so duplex printing works cleanly.
- **Mandatory Children's Book Editor Gate (Direct `view_file` PDF Audit):** Before finalizing any print PDF, inspect every rendered page directly via `view_file` (works even without `pdftoppm`) wearing a Children's Book Editor hat: verify (1) zero math-mystery spoilers, (2) one discovery per page + standalone sequel backstory/recap, (3) precision math phrasing (*"Day Six’s verse, 1 through 6"*, *"gift stacks"*, unambiguous *"Your Turn!"* prompts), (4) natural family banter across page turns, and (5) zero single-word widows or broken inline formulas.

### B. Crisp Sub-Pixel Video, Hybrid Motion, Procedural 2D Animations & 2-Pass VBR `< 20 MB` Mastering
Follow [scripts/render_storybook.py](./scripts/render_storybook.py) and `render_2d_card_animations.py` / `render_christmas_storybook_v2.py`:

1. **Zero-Jitter Sub-Pixel Camera Drift & Hybrid Animation Layering:**
   - **Static Scenes (`Tier 1 Invariant`):** Render at `1280x720`, `24 fps` in parallel worker processes using floating-point `PIL.Image.transform((1280, 720), Image.Transform.AFFINE, ..., resample=Image.Resampling.BICUBIC)` piped as raw RGB24 frames into `ffmpeg`. Never use `ffmpeg zoompan`.
   - **Omni AI Clips (`single` vs. `interp`):** Mute Omni audio tracks (retaining master dialogue + SFX + BGM); apply `1.000` scale-matched gentle breathing drift before/after `"single"` clips with `0.22s` blend-in / `0.35s` blend-out; recalculate every clip `start_sec` cue whenever carol or dialogue edits shorten scene lengths!
   - **Procedural 2D Diagram/Card Animations (`\$0`):** Pre-bake drop-shadow RGBA sprites once at inner-window size (`992×558`, ~3.75× faster than `1920×1080`), extract assets self-contained from permanent `assets/references/` files, animate smooth eased Bezier card flights and rigid centroid rotations (keeping card icons upright to prevent upside-down crossfade ghosting), and crossfade onto static book diagrams **only** when the static image matches the landed end state.
   - **Non-Occluding Overlays ([scripts/smart_layout.py](./scripts/smart_layout.py)) & Framing:** Default captions dynamically or dedicate an `Option A1 Gold` frame (`992×558` rounded window + top math/pause ribbon + bottom caption stage). Tighten cut fades (`0.10s`) across continuous dialogue splits (`scene_21 → scene_22`).
   - **Per-Scene Cache Hashing (`Tier 1 Invariant`):** Hash `FX_VERSION` + caption/timing JSON + overlay badges + scene image/WAV + Omni offsets/mtimes + 2D animation module mtimes in `.scene_cache_v2`—never clip duration alone!
   - **Stitch & Peaceful Finale Dissolve:** Apply `0.22s` ivory transitions per scene, close the final scene with a `~2.4s` tail, **`1.40s` cosine visual dissolve to ivory**, and **`2.40s` raised-cosine BGM fadeout**, and stitch instantaneously via `ffmpeg -f concat -safe 0 -c copy`.
2. **Deliver Both HQ Master & Crisp `< 20 MB` Shareable MP4 (`Tier 1 Invariant`):**
   - **Never** use tight single-pass VBV caps (`-maxrate 280k -bufsize 600k`) to hit `< 20 MB`—that starves scene-change keyframes (I-frames) and makes every scene start blurry for 1–2 seconds!
   - Always run **true 2-pass VBR** (`-c:v libx264 -preset medium/slow -tune animation -profile:v main -pix_fmt yuv420p -qcomp 0.85 -rc-lookahead 60 -b:v <calculated_kbps> -pass 1` then `-pass 2 -c:a aac -b:a 112k -movflags +faststart`, **without** tight `-maxrate`/`-bufsize` caps) sized to target `~18.3–18.5 MB` (`(18.3 * 8192 / duration_sec) - a_kbps` kbps).
   - **Direct-on-MP4 Visual Progression & Audio QA:** Confirm final file size `< 20.0 MB`, inspect multi-timestamp progression contact sheets (card flights, flip clearances, post-transform caption entry, end fade) directly extracted from the final MP4 via `view_file`, and run `gemini-3.8-flash` audio verification directly on slices extracted from the final rendered MP4 (carols, SFX clicks, split dialogue continuity, BGM fades).

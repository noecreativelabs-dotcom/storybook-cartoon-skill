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
   - True **2-pass VBR** (`-tune animation -qcomp 0.85 -rc-lookahead 60`, **no** tight single-pass `-maxrate`/`-bufsize` VBV choke) for `< 20 MB` `720p` videos so scene openings are razor-sharp from Frame 1.
   - Explicit `"language"` code in `gemini-3.8-flash-tts` `speech_config` + per-line silence-trimmed WPM normalization + `.env` secret protection.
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

1. **Confirm Visual Mode & Budget Upfront:**
   - **Illustrated Picture-Book Mode (Default, ~\$1–\$2.50 total):** High-craft 2D illustrations (`gemini-nano-banana-2.1`) + dense multi-shot cinematic coverage + sub-pixel camera drift + `gemini-3.8-flash-tts` + `lyria-3.5`.
   - **Hybrid AI Video Clip Mode (~\$5+):** Only add `gemini-omni-1.2-flash` (`~\$0.07/sec`) if the user explicitly wants AI-animated motion clips.
   - Remind users using Google AI Studio credits to enable **Prepay** with **Auto-Reload OFF** and set a **Monthly Spend Cap** so surprise charges are impossible.
2. **Self-Contained Zero-`sudo` Media Stack & API Key Hygiene:**
   - Install user-local dependencies if missing: `pip3 install --user google-genai imageio-ffmpeg Pillow numpy`. Use `imageio_ffmpeg.get_ffmpeg_exe()` when `ffmpeg` is not on system `PATH`.
   - Store `GEMINI_API_KEY` in `.env` (`chmod 600`) and ensure `.env` is listed in `.gitignore` before any `git` operation. Never echo the raw key.
   - Prefer direct Linux/workspace Python SDK execution over cross-OS browser automation tools when generating media. Even in cloud conversations, direct `google-genai` API calls (`gemini-nano-banana-2.1`) remain preferable to browser UIs like Google Flow because exact multi-image reference chaining, reproducible prompt scripts, automatic `< 1 MB` compression, and zero login/UI/anti-bot friction outweigh the minimal ~\$2 API cost (users can still drop manually created Flow images into `assets/scenes/` anytime).

---

## 2. Phase 1: Dense Multi-Shot Storyboard & Production Bible (Frontier Model)

Do **not** merely assign one static wide image per paragraph. Break the story down like a seasoned animation director:

1. **Extract Every Visual & Educational Beat (`storyboard.json` + `production_bible.md`):**
   - **Wide Establishing Shots:** Introduce each new location/time block once so the viewer understands the full spatial geography.
   - **Action & Head-Turn Sub-Shots (`scene_06a`, `scene_06b`, etc.):** Split rapid back-and-forth exchanges (e.g., a speaker facing Group A, then turning sharply toward an interruption in Group B, pointing left, spinning right) into dedicated sub-shots so visuals match the exact physical action in the narration.
   - **Expressive Reaction Close-Ups:** Cut in close when characters giggle, whisper, look puzzled, eat sticky fruit, or draw in the dust.
   - **Imagination & Off-Screen Cutaways:** Whenever characters talk about, calculate, or imagine something off-screen (e.g., rows of orchard trees, nocturnal animals eating fruit, harvest workers filling baskets), cut away to a vivid full-frame visualization (optionally framed with a soft vignette/cloud border) rather than holding a static wide talk-head shot for 45 seconds!
   - **On-Screen Educational / Story Cues:** Whenever the story discusses specific numbers, arithmetic equations, words, or map labels, plan explicit visual representation in *every* relevant beat:
     - Use **programmatic Pillow overlays** (e.g., a themed wooden-framed chalkboard *pati* or parchment badge) for crisp multi-step equations so text is 100% legible and timed to the exact spoken line.
     - Ensure any in-scene slates/chalkboards held by characters match the subject being discussed (e.g., arithmetic numbers rather than alphabet letters during a math scene!).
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
   - **Scale Anchors:** Always state eye-level camera perspective and concrete physical ratios (*"7-foot wooden doorways towering above 8-year-old child; 25-foot mature orchard trunks; 2.5-inch egg-sized chikoos; 6-inch palm squirrels; indoor bedroom anchored by 7-ft door and full-size wooden cupboard"*). When chaining shots at the same camera setup, state *"KEEP EXACT SAME CAMERA DISTANCE AND CHARACTER-TO-BACKGROUND SCALE AS ANCHOR IMAGE"*.
   - **Prevent Clone/Duplicate Characters on Movement:** When moving a character from their spot in an anchor image, state the exact total person count (*"EXACTLY THREE PEOPLE TOTAL — ONLY ONE Baba"*) and explicitly instruct removal from the old position.
   - **Natural Seating & Eye-Lines:** Seat characters on concrete props/stools rather than awkward hovering squats or cross-frame reaching behind lanterns, and explicitly direct facing (*"Aai turns LEFT toward Anandi so they make warm eye contact"*).
   - **Drawn vs. 3D Props:** Specify *"drawn in flat white chalk lines on the slate (NOT real 3D fruit)"* when characters sketch objects.
3. **Mandatory `< 1 MB` Save Optimization & Visual Self-Audit (`read_file`):**
   - Immediately resize/save every generated JPEG to `1920x1080`, `quality=88, optimize=True` (`~450–750 KB`) so it stays safely below the `2 MB` remote IDE viewer proxy limit (`Tier 1 Invariant`).
   - **Visually inspect every single generated image via `read_file`** before moving on: check cast count (no clones/photobombs), character-to-architecture scale, eye-lines, prop cleanliness, and slate/sign text accuracy. Regenerate defective frames immediately before presenting to the user.

---

## 4. Phase 3: Multi-Voice Narration & Music (`gemini-3.8-flash-tts` + `lyria-3.5`)

1. **Authentic Accent & Distinct Cast Voices (`gemini-3.8-flash-tts`):**
   - **Tier 1 Invariant:** Always pass `"language": "<BCP-47>"` (e.g., `"en-IN"` for Indian stories) explicitly inside `speech_config`—style prompts alone let voices like `Zephyr` drift back to `en-US`.
   - Assign distinct voices across characters (e.g., `Achird` warm narrator, `Leda` older child, `Aoede` playful younger child, `Kore` mother, `Charon` father, `Orus`/`Puck` teachers/classmates).
   - **Never** include `"fast pace"` in style instructions—generative TTS interprets `"fast pace"` literally (~280+ WPM!). Ask for *"natural warm storytelling pace"* instead.
2. **Per-Line Silence Trimming & Automatic WPM Calibration ([scripts/calibrate_narration_wpm.py](./scripts/calibrate_narration_wpm.py)):**
   - Generative TTS varies wildly across lines (~95 WPM on poetic openings vs ~220+ WPM on excited exclamations). Never apply a single blind speed multiplier to a whole file.
   - Trim dead leading/trailing silence (`silenceremove`), measure each spoken line's true WPM (`word_count / active_speech_minutes`), and apply pitch-preserving `atempo = clamp(TARGET_WPM / raw_wpm, 0.85, 1.24)` with `TARGET_WPM ≈ 158` so every single line sits in a comfortable, natural `150–165 WPM` storytelling groove.
   - Insert natural conversational pauses: `~0.65s` between different speakers, `~0.45s` scene lead-in, `~0.70s` scene tail. Audition 1–2 scenes early if pacing is critical.
3. **Continuous Background Score & Sidechain-Ducked Mixing (`lyria-3.5`):**
   - Generate a cohesive ~3-minute culturally matched instrumental track (`lyria-3.5`), loop cleanly with crossfade to full runtime, carve a `-3.5 dB` vocal-clarity EQ pocket at `2.2 kHz`, and apply `sidechaincompress` triggered by the narration track so music swells gently between scenes and ducks cleanly under dialogue.

---

## 5. Phase 4: Crisp Sub-Pixel Rendering & 2-Pass VBR `< 20 MB` Mastering

Follow [scripts/render_storybook.py](./scripts/render_storybook.py):

1. **Zero-Jitter Sub-Pixel Camera Drift (`Tier 1 Invariant`):**
   - Render each scene at `1280x720`, `24 fps` in parallel worker processes using floating-point `PIL.Image.transform((1280, 720), Image.Transform.AFFINE, ..., resample=Image.Resampling.BICUBIC)` piped as raw RGB24 frames into `ffmpeg`. Never use `ffmpeg zoompan`.
   - Composite non-occluding read-along captions, opening title card, sub-shot cross-dissolves (`Image.blend` over ~0.35s), and programmatic math/educational overlays directly in the Pillow frame loop.
   - **Per-Subshot Non-Occluding Overlay Placement ([scripts/smart_layout.py](./scripts/smart_layout.py) + `layout_zones.json`):** Use a multimodal semantic zone pass (with offline CV fallback) per subshot rather than hardcoding bottom captions: default captions to `top_center` over sky/canopy/rafters, automatically drop captions to `bottom_center` when character heads, opening titles, or upper dream clouds occupy the top, exchange math chalkboard badges into non-overlapping bottom or open-sky zones, and split subtitle/badge intervals cleanly across subshot cuts.
   - Apply `0.30s` video/audio fade-in and fade-out per scene, then stitch all scenes instantaneously via `ffmpeg -f concat -safe 0 -c copy`.
2. **Deliver Both HQ Master & Crisp `< 20 MB` Shareable MP4 (`Tier 1 Invariant`):**
   - **Never** use tight single-pass VBV caps (`-maxrate 280k -bufsize 600k`) to hit `< 20 MB`—that starves scene-change keyframes (I-frames) and makes every scene start blurry for 1–2 seconds!
   - Always run **true 2-pass VBR** (`-c:v libx264 -preset slow -tune animation -profile:v main -pix_fmt yuv420p -qcomp 0.85 -rc-lookahead 60 -b:v <calculated_kbps> -pass 1` then `-pass 2 -c:a aac -b:a 72k -movflags +faststart`, **without** tight `-maxrate`/`-bufsize` caps) sized to target `~18.5 MB` (`(18.5 * 8192 / duration_sec) - 72` kbps).
   - **Verify Output Quality Before Delivering:** Confirm final file size is `< 20.0 MB` AND verify frame sharpness at `t = scene_start + 0.2s` vs `t = scene_start + 3.0s` (scene start should retain >85% of mid-scene gradient sharpness, proving zero blurry keyframe starvation).

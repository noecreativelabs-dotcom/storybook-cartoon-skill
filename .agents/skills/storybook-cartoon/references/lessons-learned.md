# Lessons Learned — Illustrated Children's Storybook Video & Print Skill

Battle-tested engineering, continuity, audio, animation, and print-book lessons distilled into reusable guidance for the `storybook-cartoon` skill.

---

## 1. Visual & Continuity Rules

1. **Split Reference Sheets by Cast Group (Prevent Photobombing):**
   - Never combine unrelated cast groups (e.g., parents + teachers) on one reference sheet. Image models will accidentally pull extra characters from the sheet into scenes where they don't belong.
   - **Rule:** Generate/store separate reference sheets per group (`ref_children.jpg`, `ref_parents_only.jpg`, `ref_teachers_only.jpg`, plus individual setting sheets), AND keep setting reference sheets **completely free of temporary scene props** (like picnic mats, bags, or characters), otherwise those props will photobomb later scenes in that location.
2. **Chain Continuity from a Master Shot per Location/Time Block:**
   - When multiple consecutive scenes take place in the same location and time (e.g., a multi-scene classroom or living-room sequence), passing only the empty setting reference causes later shots to drop background characters or rearrange the room.
   - **Rule:** First generate and approve one **master establishing shot** for the location/time block (e.g., `scene_05.jpg`), then pass that **master scene image itself** as the primary visual anchor for all follow-up shots in that same location/time.
3. **Explicit Architectural & Eye-Level Scale Anchors:**
   - Compositing children onto a wide-angle outdoor or indoor reference can shrink background buildings to dollhouse scale.
   - **Rule:** Explicitly specify **eye-level camera perspective** and **concrete height anchors** in prompts (e.g., *"7-foot wooden doorways towering above an 8-year-old child; waist-to-chest garden wall; 25-foot mature trees where seated adults reach only the lower third of the trunk; indoor rooms anchored with a 7-foot door and full-height bookshelf"*).
4. **Watch for Literal Props vs. Drawn Props:**
   - When a prompt says a character is sketching objects on a board or page, specify *"drawn in flat white chalk lines on the slate (NOT real 3D objects sitting on the slate)"*.
5. **Prevent Character Duplication When Moving a Character in Continuity-Chained Edits:**
   - When chaining from a prior scene image and asking a character to move to a new spot, image-to-image models often keep a clone of the character in their original spot.
   - **Rule:** Explicitly state the exact cast count (e.g., *"EXACTLY THREE PEOPLE ONLY — ONLY ONE Father"*) and instruct the model to remove the character from their old position, AND always visually inspect every generated frame before rendering.
6. **Lock Character-to-Background Scale Across Chained Shots:**
   - Telling a continuity-chained edit to *"shift slightly closer"* often enlarges the characters while keeping background pillars/trees the exact same size (breaking perspective consistency).
   - **Rule:** Explicitly specify *"KEEP EXACT SAME CAMERA DISTANCE AND CHARACTER SCALE AS the anchor scene"* and anchor adult-vs-child and sibling height ratios (e.g., *"8-year-old reaches parent's chest; younger sibling is one head shorter"*).
7. **Check Character Eye-Lines & Blocking in Dialogue Sequences:**
   - If a character starts an establishing shot turned away from another character, chaining subsequent dialogue shots keeps their back turned awkwardly.
   - **Rule:** Explicitly direct character facing and eye-lines in dialogue beats (e.g., *"Parent turns LEFT to face Child directly"*) and verify eye-lines during visual inspection.
8. **Avoid Awkward Poses & Cross-Frame Reaching (Give Natural Seating):**
   - Prompting *"leaning forward with hands on knees"* or *"reaching across behind a foreground lantern/table"* causes awkward hovering squats and distorted arms.
   - **Rule:** Anchor seated characters on concrete furniture/props (e.g., *"seated comfortably on a low wooden stool or sofa"*) and keep hand gestures natural and close to the body.
9. **Dynamic Shot Variety (Wide Establish → Action Turns → Close-Ups → Imagination Cutaways):**
   - Holding the exact same wide establishing shot across 4–5 consecutive scenes makes a storybook video feel static and hides expressive comedy/story beats.
   - **Rule:** Use classic cinema coverage while preserving continuity:
     1. **Establish Wide** (show full spatial layout once).
     2. **Track Action & Head-Turns Beat-by-Beat** (split rapid back-and-forth exchanges—e.g., speaker facing Group A → turning sharply toward an interruption in Group B).
     3. **Cut to Expressive Close-Ups** for emotional/comedic reactions (giggles, puzzled stares, whispers, hands sketching or building props).
     4. **Use Imagination Cutaways** whenever characters describe or picture something off-screen (distant landscapes, imagined creatures, counting arrays, flashbacks) instead of tiny thought bubbles over a static wide shot.
     5. **Return Wide** to resolve the scene. Keep each visual on screen ~5–13 seconds on average.
10. **Render Educational Math / Text as Crisp Programmatic Overlays:**
    - When a story teaches numbers, equations, or vocabulary, do not rely on generative image models to render legible text in dirt, paper, or chalkboards. Instead, overlay a themed programmatic badge (e.g., a framed slate/card drawn with Pillow) timed cleanly to each beat in the narration.
11. **Content-Aware Non-Occluding Caption & Badge Placement:**
    - Never hardcode captions at the bottom of every frame (bottom captions cover floor mats, props, drawings, and tabletops).
    - Do not rely solely on RGB skin-tone thresholds in warm-toned storybooks (wood floors, clay roofs, and parchment backgrounds match warm skin RGB). Instead, perform a multimodal semantic zone pass (`scripts/smart_layout.py` + cached `assets/scenes/layout_zones.json`) per subshot: default captions to `top_center` over sky/canopy/ceilings, drop captions to `bottom_center` when character heads, opening titles, or upper dream clouds occupy the top, use compact corner zones (`top_left` / `top_right`) when both center strips carry focal art, place optional educational badges in non-overlapping opposite zones, and split intervals cleanly across subshot cuts.

---

## 2. File Size, Video Format & Performance

12. **Keep Reviewable Images Under 2 MB (~450–750 KB):**
    - Raw `2K` outputs from `gemini-nano-banana-2.1` (~3.4 MB) can exceed remote IDE viewer proxy limits (`2097152 bytes` / 2 MB).
    - **Rule:** Automatically resize/compress saved scene JPEGs to `1920x1080`, quality `88`, `optimize=True` (~450–750 KB) on write so every image opens instantaneously.
13. **Default to 720p (`1280x720`, 24 fps) + Use True 2-Pass VBR (Never Tight Single-Pass VBV Caps!) for `< 20 MB` Copies:**
    - Never use tight single-pass `-maxrate` / `-bufsize` VBV rate caps (e.g., `-maxrate 280k -bufsize 600k`) to squeeze under 20 MB—tiny VBV buffers starve scene-change keyframes (I-frames), causing every scene to open blurry for 1–2 seconds before sharpening.
    - **Rule:** Use **true 2-pass VBR** (`-b:v <calculated_kbps> -pass 1` then `-pass 2 -tune animation -qcomp 0.85 -rc-lookahead 60`, with **no tight `-maxrate`/`-bufsize` choke**, plus `-b:a 72k–112k` AAC) so `x264` allocates bits to scene-start keyframes (sharp from Frame 1!) while saving bits during slow low-motion drift, landing cleanly around ~18.3–18.6 MB.
14. **Self-Contained Local Media Stack (Zero `sudo` Required):**
    - `pip3 install --user imageio-ffmpeg Pillow numpy google-genai` gives a bundled `ffmpeg` binary plus image/audio/API tooling with zero root permissions.
15. **Avoid Giant 15+ Input `xfade` Chains in `ffmpeg`:**
    - Chaining 15+ `xfade` filters in one `ffmpeg` command decodes all clips simultaneously and can stall for several minutes. Instead, apply a smooth `0.22s–0.35s` fade-in/out per scene during per-scene render, then stitch with `ffmpeg -f concat -c copy` + stream-copy video while mixing BGM (~2 seconds total).
16. **NEVER Use `ffmpeg zoompan` for Slow Ken Burns Motion (Causes Severe Shaking!):**
    - `ffmpeg`'s `zoompan` filter rounds `x`/`y` crop coordinates to integer pixels on each frame, causing ugly stair-step shaking/jitter on slow zooms and pans.
    - **Rule:** Use **true floating-point sub-pixel affine interpolation** (`PIL.Image.transform(..., Image.Transform.AFFINE, resample=Image.Resampling.BICUBIC)` piped to `ffmpeg`) with gentle `1.00 → 1.055` motion for silky-smooth, zero-jitter camera drift.
17. **Per-Scene MP4 Cache Keying & Persistent `PROJECT_PLAN.md` Hygiene:**
    - **Rule (`Tier 1 Invariant`):** Never skip re-rendering cached per-scene `.mp4` files solely on matching duration—key caches on a digest of **`FX_VERSION` + caption text + overlay badges + scene image + scene WAV + AI clip offsets/mtimes + 2D animation module mtimes** so caption-only edits or polish passes rebuild only changed scenes cleanly (and allow instant stitch recovery if a full encode hits a timeout).
    - Maintain a living `PROJECT_PLAN.md` in `projects/<story-slug>/PROJECT_PLAN.md` tracking locked design/voice choices, verified deliverable sizes/audits, and open items so iterative projects survive conversation compactions cleanly.

---

## 3. Audio, Pacing, Narration & Music Rules

18. **Solo Per-Turn TTS (`Tier 1 Invariant` — Never Use Multi-Turn Silence-Gap Batch Splitting or `<short pause>` Markup):**
    - Batching multiple dialogue turns from the same speaker into one `gemini-3.8-flash-tts` call separated by `<short pause>` and slicing via silence-gap DP fails silently in three ways:
      1. Natural mid-line pauses (ellipses like *"One... plus two is three..."* or counting beats) score as inter-turn boundaries, cutting the tail of Speaker A's line and leaking it into a later slot.
      2. Gemini TTS can literally speak the string `"Short pause"` aloud.
      3. Minor script revisions inside a batch desync downstream turn indices.
    - **Rule:** Always synthesize **1 single spoken turn per Gemini TTS API call** (`~\$0.005/turn`) with zero XML/stage tags, include automatic per-turn `429` fallback to `gemini-3.8-flash-lite-tts`, tighten unusually long internal silence gaps gently, and run an automated `gemini-3.8-flash` transcript + completeness audit on **every assembled scene WAV** before video rendering.
19. **Explicit Language Anchoring & Auto-Calibrated Per-Line WPM:**
    - Never slow neural TTS down drastically or apply large synthetic pitch shifts—it sounds sluggish and robotic.
    - Always pass `"language": "<BCP-47>"` (e.g., `"en-US"`, `"en-GB"`, `"en-IN"`) explicitly inside `speech_config`—style prompts alone let voices drift accents.
    - **Never Apply a Blind Constant Speed Multiplier to Generative TTS:** LLM-based TTS (`gemini-3.8-flash-tts`) naturally varies from ~95 WPM (poetic intros/whispers) to ~280+ WPM (if prompted with *"fast pace"*). Never put *"fast pace"* in character prompts; instead, measure each generated line's actual WPM after trimming leading/trailing/mid-line dead silence and apply `atempo = clamp(158 / raw_wpm, 0.85, 1.24)` so every line lands smoothly in a natural `150–165 WPM` storytelling band.
20. **Young Children's Cast De-Nasaling & Print-vs-Audio Script Separation:**
    - Combining `Leda` with mild Praat (`1.05x` formant / `1.04x` pitch) + subtle denasal EQ (`-1.5 dB @ 1200 Hz`, `+0.8 dB @ 300 Hz`) removes vocal nasality while keeping a natural ~8–10-year-old girl sound; `en-us-zeno` with Praat (`1.08x` formant / `0.97x` pitch) pairs cleanly as a ~6–7-year-old boy alongside warm storyteller narrator `Aoede` or `Kore`.
    - Drop redundant print dialogue attribution tags (*"she said"*, *"he gasped"*) in full-cast voice scripts when actors express the beat directly, while keeping physical action narration.
21. **Natural Conversational Pauses & Runtime Estimation:**
    - Too-short gaps (`0.22s`) between speakers sound clipped. Use **`0.60s–0.70s`** between different speakers, **`0.45s`** scene lead-in, and **`0.65s–0.70s`** scene tail.
    - Rule of thumb: ~850–900 words of story ≈ **4.5–5.5 minutes** at natural storytelling pace with scene transitions.
22. **Clean Speech-Over-Music Mixing (Sidechain Ducking + Vocal-Pocket EQ):**
    - Generate original purely instrumental background music via `lyria-3.5` (note: requires `http_options={"api_version": "v1beta"}` and `store=False`), loop seamlessly with crossfades, keep BGM low (`volume=0.16` or `-23.5 dB` under speech), carve a gentle `-3.5 dB` dip around `2.2 kHz` (`equalizer=f=2200:t=q:w=1.2:g=-3.5`) so melodic instruments don't clash with vocal clarity, and apply `sidechaincompress` (or 3-tier gain ducking) so music swells naturally in pauses and dips smoothly under speech.
23. **Traditional Known Songs & Verses — FluidSynth + Atomic Beat-Locked Recitation (Optional):**
    - `gemini-3.8-flash-tts` prompted to sing a cappella drifts ~23–27 cents off pitch and wanders keys across verses, while `lyria-3-clip-preview` / `lyria-3.5` reject familiar traditional/copyrighted melodies with `400 recitation` blocks or compose a `DIFFERENT_MELODY`.
    - **Rule (`FluidSynth + Spoken Recitation`):** Install `fluidsynth` + `fluid-soundfont-gm` (`/usr/share/sounds/sf2/FluidR3_GM.sf2`), render the exact public-domain MIDI score in a warm acoustic ensemble, and mix **tempo-matched, phrase-locked cheerful spoken recitation**—verified by `gemini-3.8-flash` (`SPOKEN_OK`) to reject accidental singing, with `-2.8 dB @ 2.1 kHz` vocal-pocket EQ, `-3.5 dB` smooth dip under speech, and `-34.0 dB` deep BGM ducking during song spans.
    - **Atomic Per-Line Downbeat Locking (Brisk Full Verses > Mid-Verse Fades):** On familiar cumulative songs or rhymes, mid-verse fades feel abrupt—prefer brisk complete verses (`~145–152 BPM`). Never synthesize a multi-line countdown as one speech block (connected lines finish ~2s before the final chord); synthesize **each lyric line separately**, leave closing phrases un-crushed (`tighten_gaps=None`), cap speed adjustments gently (`atempo <= 1.16x`), and anchor every line onto its exact MIDI downbeat so the final word lands squarely on the tonic chord (`drift <= ±0.15s`).
24. **Non-Destructive Audio Preview Gating & Zero-Drift WAV Reuse:**
    - When adjusting song tempo, voice rhythm, or scene pacing mid-project, synthesize and mix isolated preview MP3s in a separate directory (`assets/audio/preview/`) without altering production WAVs. Once approved, load those exact verified preview WAVs straight into production rather than re-calling TTS—guaranteeing zero regeneration drift.
25. **Split-Line Continuity, Crisp Interjections, Flexible SFX & Peaceful Finale Dissolves:**
    - **Split-Line Cut Continuity:** When Scene A introduces a beat and Scene B animates the payoff, split a verified multi-sentence recording cleanly at its silent mid-line pause (with `8–10ms` linear edge tapers) and shorten the transition fade (`~0.10s`) across the cut so dialogue flows seamlessly over the cut without re-calling TTS.
    - **Crisp Interjections:** Generative child voices naturally elongate single-word dramatic callouts. Prompt explicitly (*"Say the callout cleanly and briskly in ONE quick crisp beat, do NOT stretch"*) when punchy comic timing is wanted.
    - **3 SFX Anchor Modes:** Support speech-onset (`line_idx >= 0, rel_t >= 0`), speech-end (`line_idx >= 0, rel_t < 0`, landing a click right on a closing syllable), and absolute scene-start (`line_idx == -1`) for syncing Foley directly to visual beats or animations.
    - **Peaceful Finale:** End the final scene with a generous tail (`~2.4s` audio hold), smooth `1.40s` raised-cosine visual dissolve, and `2.40s` raised-cosine BGM fadeout.

---

## 4. Hybrid Animation, Procedural Diagrams & Show-Don't-Tell Pacing

26. **Hybrid Animation Strategy — Pilot-First `gemini-omni-1.2-flash` + \$0 Procedural 2D Animations:**
    - Pure illustrated storybook (`gemini-nano-banana-2.1` + `gemini-3.8-flash-tts` + `lyria-3.5` + local sub-pixel drift) costs **~\$1–\$2.50** for a 5–6 minute video. Adding AI video clips (`gemini-omni-1.2-flash`) costs ~\$0.07/sec (~\$0.42 per 6s `720p` clip). Always render **1 pilot clip** first for user sign-off before generating a bundle.
    - Mute AI clip audio tracks (keeping master cast + Foley + BGM). Distinguish `"single"` clips (needing `1.000` scale-matched breathing drift before/after + `0.22s` blend-in / `0.35s` blend-out) from `"interp"` start-to-end transition clips—and always recalculate clip `start_sec` cues whenever audio edits change scene runtimes.
    - For structured math, counting, or geometric puzzle animations, prefer **procedural 24 fps Pillow animations (`\$0`)** over AI video: AI video scrambles item counts and symbols, whereas procedural sprites guarantee 100% accuracy. Pre-bake drop-shadow RGBA sprites once at inner-window size (`992×558`), extract assets self-contained from permanent `assets/references/` files, rotate rigid multi-item groups around their centroid while keeping individual artwork upright, and crossfade to static diagrams only when the landed end state matches.
27. **Show-Don't-Tell Video Tightening & Visual-First Reaction Timing:**
    - Print books often narrate physical beats and visual labels that viewers plainly see in animated video. Cut redundant narration that animations or on-screen diagrams already communicate clearly.
    - **Inspect Actual Animation Timestamps Before Setting Dialogue Lead-In:** Never start a verbal gag reaction before the animated punchline appears on screen. Extract a timestamped frame strip from the actual video clip, trigger synced Foley during the silent visual buildup, and start the character's spoken reaction strictly after the visual reveal lands.
28. **Programmatic Diagram Spacing, Perspective Compositing & 3-Layer Z-Depth Gags *(Optional — Educational/Puzzle Stories)*:**
    - **Square Units & Spoiler-Free Pauses:** On tile/card grids, enforce square tiles and strictly equal horizontal/vertical gaps so rectangular arrays never look misleadingly square. Keep interactive *"Your Turn!"* pause diagrams spoiler-free (neutral `?` badges/sparkles rather than directional solution arrows).
    - **Full-Bodied 3D Characters:** When objects leap out of game cards or illustrated pages, prompt for lively **full-bodied 3D illustrated characters** jumping out of the frame rather than flat card copies.
    - **Perspective Floor/Tabletop Compositing:** Never trust AI image models to draw dense exact custom grids in perspective. Generate the room and characters first, sample cleanly inside verified floor/rug pixels to erase scrambled AI items with matching texture, and composite exact sprite PNGs via `PIL.Image.Transform.PERSPECTIVE` (including painting an active piece into a character's hand).
    - **3-Layer Z-Depth Character Gags on Exact Holes:** When a comedic visual depends on an exact geometric gap, render the grid programmatically, generate separate matching **back** and **front** illustrated sprites on pure `#FFFFFF` (flood-fill alpha-masked), and composite in 3 Z-layers: (1) back sprite behind wall → (2) exact programmatic wall with dashed hole → (3) front sprite clipped along inner hole edges.
29. **Direct-on-MP4 Multi-Frame Progression & Audio Slice Verification (`Tier 1 Invariant`):**
    - Never verify an animated film from single mid-scene screenshots alone. Extract multi-timestamp progression contact sheets directly from the final `< 20 MB` `.mp4` (proving animated arrivals, flips/transitions, caption entry, and end-fade frames) + extract direct `.mp3` slices covering transitions, songs (if any), Foley clicks, and dialogue cuts for `gemini-3.8-flash` `VERDICT: OK` verification.

---

## 5. Printable Picture-Book Design & Editorial Quality

30. **Bookstore Hardcover Layout & Typography (`11×8.5in` Landscape PDF via Headless Chrome):**
    - **Canvas & Framing:** Warm radial parchment/cream canvas (`#FEFBF3 → #F6ECD6`), single accent perimeter rule, optional story-themed watercolor corner vignettes, `16:9` art (`9.40 × 5.29 in` for ages 8+ or `9.60 × 5.40 in` for younger readers), and a delicate divider above the prose.
    - **Ages 8+ 3-Tier Typography:** Display titles & folios in **`Fraunces`** (`Bold`); body prose in literary serif **`Vollkorn`** (`12.8pt`, `1.48` line-height, regular `400`, bold-italic accent emphasis) inside a **centered `8.15in` measure** (`~68–78` chars/line); compact **`Nunito`** (`9.4–10pt`) strictly for UI labels, pause pills, and optional selective concept ribbons. *(For ages 4–6 early readers, use uniform `14.2pt Nunito`.)* Never shrink body font size on busy pages.
    - **Lining Numerals & Equation Locking:** Set `font-variant-numeric: lining-nums;` globally so literary serif digits align uniformly, and bind short inline formulas/tuples with `&nbsp;` so they never break mid-formula across lines.
    - **Welcome Page & Duplex Hygiene:** Open the Welcome Page directly on paper with a warm story vignette (never a raw white character turnaround sheet or heavy box border), and precede every detachable single-sided cut-out/activity page at the back with an explicit blank white separator page for clean duplex printing.
31. **Mandatory "Children's Book Editor" Review Gate & Direct `view_file` PDF QA:**
    - Before finalizing any print storybook PDF, perform a cold full-book read-through wearing a Children's Book Editor hat (inspecting every rendered PDF page directly via `view_file`, which works even when `pdftoppm` is absent):
      - **Protect the Mystery (Zero Spoilers):** Remove any early clue that short-circuits a puzzle or story reveal.
      - **One Beat Per Page + Standalone Sequel Backstory:** Avoid cramming two major discoveries onto one spread, and give sequels 2–3 pages of warm backstory/recap so first-time readers follow effortlessly.
      - **Precision Phrasing:** Verify every educational explanation and *"Your Turn!"* question has one crisp, unambiguous meaning.
      - **Page-Turn Flow & Back-Matter:** Check that dialogue bounces naturally across page turns, eliminate single-word widows, and for ages 8+ educational books include a **"Spot the Trap!"** non-example puzzle with an upside-down answer key on the Activity Sheet.

---

## 6. Workflow, Cost & Tooling Guardrails

32. **Use a Frontier Reasoning Model for Phase 1 Storyboarding & Shot Breakdown:**
    - Lightweight models produce sparse 1-shot-per-paragraph storyboards that miss rapid dialogue turns, reaction close-ups, imagination cutaways, eye-lines, and visual cues—causing expensive downstream rework.
    - **Rule:** Phase 1 (*Story Analysis, Production Bible, Spatial Blocking & Multi-Shot Storyboard*) **MUST** be executed by a frontier reasoning model (Pro tier).
33. **Principled Override + User-Verified Skill Self-Update Protocol:**
    - Separate hard technical invariants (Tier 1) from overridable creative/workflow heuristics (Tier 2).
    - Whenever an override or new technique is **verified by the user** as superior, immediately update `SKILL.md` and `references/lessons-learned.md`—and commit/push if stored in a Git repository—so future conversations inherit the improvement.
34. **Cloud Portability, Direct API Execution, Review Gates & Billing Safety:**
    - **Cloud Portability:** Store the skill at `.agents/skills/storybook-cartoon/` inside a Git repo so any remote/cloud conversation discovers it automatically.
    - **Direct API > Browser Automation:** Using `google-genai` directly in Python gives reproducible multi-image reference chaining, automatic `< 1 MB` compression, and zero login/UI/anti-bot friction.
    - **Human Review Gates:** Always gate reviews (**References → Batch 1 Scenes → Remaining Scenes → Audio Audition → Final Video / PDF**) to catch continuity or pacing issues early.
    - **Billing Safety:** Remind users to enable Google AI Studio **Prepay** with **Auto-Reload OFF** and a **Project Monthly Spend Cap** so surprise charges are impossible.
35. **Gemini API Raw-Key (`x-goog-api-key`) Auth & Google AI Ultra Credit Redemption (`Tier 1 Invariant`):**
    - Google AI Studio (`generativelanguage.googleapis.com`) **rejects `Authorization: Bearer`** proxy secrets (`HTTP 401: Expected OAuth 2 access token`). Always request/store Gemini API keys as **`kind="raw_secret"`** sent in the `x-goog-api-key` header.
    - For **Google AI Pro/Ultra** subscribers (`$10 / $40 / $100` monthly API grants), credits must be explicitly claimed once via **"Claim monthly credits" / "Redeem"** in the AI Studio left sidebar, linked to the same Cloud project as the API key, and backed by a paid Prepay balance strictly `> $0` (Google spends promotional credits first, but pauses them with `HTTP 402` if the paid Prepay balance reaches `$0.00`).
36. **Structured `speechMetadata` in Gemini TTS, Zero-Tofu Ribbons & Directional Omni Hold (`Tier 1 Invariant`):**
    - **Never** embed `"Style: ...\nSpeak this single line naturally:\n..."` inside `"text"` for `gemini-3.8-flash-tts`—the model intermittently speaks the style instructions aloud (`20–30s` bloated clips!). Always pass pure dialogue in `"text"` and place all direction strictly inside `"speechMetadata": {"style": ...}`, guarded by a per-line duration ceiling (`dur <= max(5.5, words * 0.68)`) plus full-scene `gemini-3.8-flash` audio QA.
    - **Zero-Tofu Overlay Glyphs & Directional Omni Frame Hold:** Some display/UI fonts (e.g., `Nunito-Bold.ttf`) lack certain Unicode arrows (`→`), rendering them as `□` boxes in video ribbons—always sanitize `→` to `—` (or draw a vector arrow) and visually audit direct-on-MP4 contact sheets. On directional Omni clips where characters/objects move from A to B (e.g., birds marching across a rug), cue the clip right onto the matching spoken line and **hold `omni_frames[-1]`** through fadeout instead of blending back to the pre-move start frame.
37. **Tight Educational Video Editing — Show-Don't-List Highlights, Action-Over-Line Motion, 2-Second Pause Rings & Exact-Boundary MP4 QA:**
    - **Show-Don't-List Visual Highlighting:** Never force a character to read long sequences aloud (e.g., reciting all 12 numbers in an odd/even split). Instead, keep dialogue concise (*"one gets the odd stacks, and the other gets the even stacks!"*) while a translucent foreground overlay diagram highlights each group in distinct colors with synchronized chimes (`t_odd_hl`, `t_even_hl`, computed from actual spoken line timings in `timings.json`)—keeping characters' faces and hands completely unobstructed.
    - **Action-Over-Line Motion Timing:** Place setup lines (*"Watch what happens when we flip the green one!"*) directly over the live 2D animation instead of on a preceding static page, and anchor the wood-lock/click foley (`t_flip_lock`) to `line_timings[0]["end"]` so momentum never stalls.
    - **Brisk Kid-Friendly Cadence & 2-Second Pause Rings:** For Ages 8+ educational videos, `~175–180 WPM` (clamped `0.95–1.22x` on lines `>= 5` words), `0.24s` inter-line breaths, and crisp `2.0s` *"Your Turn!"* pause countdowns (since viewers can hit pause themselves) cut bloat by ~25–30% while keeping energy warm and unhurried.
    - **Exact Cumulative-Boundary Direct-on-MP4 QA:** When slicing the final encoded MP4 for `gemini-3.8-flash` audio QA, always compute slice boundaries from cumulative `timings.json` scene durations (never guessed timestamps) so QA never cuts mid-word and catches real scene-boundary glitches.


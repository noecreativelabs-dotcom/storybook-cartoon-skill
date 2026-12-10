# Lessons Learned — Children's Storybook Video Skill Blueprint

Running log of practical lessons discovered while building *Under the Banyan, Between the Trees*, to be distilled into a reusable Antigravity skill (`SKILL.md`).

---

## 1. Visual & Continuity Rules
1. **Split Reference Sheets by Cast Group (Prevent Photobombing):**
   - Never combine unrelated cast groups (e.g., parents + schoolteachers) on one reference sheet. Image models will accidentally pull extra characters from the sheet into scenes where they don't belong (e.g., Aai & Baba appearing on Anandi's school mat).
   - **Rule:** Generate/store separate reference sheets per group (`ref_children.jpg`, `ref_parents.jpg`, `ref_teachers.jpg`, plus individual setting sheets), AND keep setting reference sheets **completely free of temporary scene props** (like picnic mats or tiffin boxes), otherwise those props will photobomb later harvest/walk scenes in that setting!
2. **Chain Continuity from a Master Shot per Location/Time Block:**
   - When multiple consecutive scenes take place in the same location and time (e.g., Scenes 5–9 under the banyan tree, or Scenes 13–17 on the evening veranda), passing only the empty setting reference causes later shots to drop background groups or rearrange the space (e.g., Scene 6 dropping Teacher Kulkarni and Group 1).
   - **Rule:** First generate and approve one **master establishing shot** for the location/time block (e.g., `scene_05.jpg`, `scene_13.jpg`), then pass that **master scene image itself** as the primary visual anchor for all follow-up shots in that same location/time!
3. **Explicit Architectural & Eye-Level Scale Anchors:**
   - Compositing children onto a wide-angle outdoor reference can shrink background buildings to dollhouse scale.
   - **Rule:** Explicitly specify **eye-level camera perspective** and **concrete height anchors** in prompts (e.g., *"7-foot wooden doorways towering well above 8-year-old Anandi; waist-to-chest stone wall; 25-foot mature chikoo trees where seated adults reach only the lower third of the trunk; indoor rooms anchored with a 7-foot wooden door and adult cupboard with floor bedding occupying only the center 40% of the floor"*).
4. **Watch for Literal Props vs. Drawn Props:**
   - When a prompt says "sketching round brown chikoos on their slates," specify *"drawn in white chalk lines on the black slate (NOT real 3D fruit sitting on the slate)"*.
5. **Prevent Character Duplication When Moving a Character in Continuity-Chained Edits:**
   - When chaining from a prior scene image (`scene_05.jpg` → `scene_09.jpg` or `scene_15.jpg` → `scene_17.jpg`) and asking a character to move to a new spot, image-to-image models often keep a clone of the character in their original spot (e.g., two Kuntis or two Babas).
   - **Rule:** Explicitly state exact cast count (e.g., *"EXACTLY THREE PEOPLE ONLY — ONLY ONE Baba"*) and explicitly instruct the model to remove the character from their old position, AND always visually inspect every generated frame before rendering.
6. **Lock Character-to-Background Scale Across Chained Shots:**
   - Telling a continuity-chained edit to *"shift slightly closer"* often enlarges the characters while keeping the background pillars/trees the exact same size (breaking perspective consistency).
   - **Rule:** Explicitly specify *"KEEP EXACT SAME CAMERA DISTANCE AND CHARACTER SCALE AS the anchor scene"* (and specify adult-vs-child height ratios, e.g., *"8-year-old reaches only to Aai's waist/chest"*).
7. **Check Character Eye-Lines & Blocking in Dialogue Sequences:**
   - If a character starts an establishing shot turned away from another character (e.g., Aai facing right toward Baba with her back to Anandi on the left), chaining subsequent dialogue shots keeps her back turned awkwardly!
   - **Rule:** Explicitly direct character facing/eye-lines in dialogue beats (e.g., *"BOTH Aai AND Baba turn LEFT to face Anandi directly"*) and verify eye-lines during visual inspection.
8. **Avoid Awkward Poses & Cross-Frame Reaching (Give Natural Seating):**
   - Prompting *"leaning forward with hands on knees"* or *"reaching across to trace dots behind the lantern"* causes awkward hovering squats and stretched/distorted arms.
   - **Rule:** Anchor seated characters on concrete furniture/props (e.g., *"seated comfortably on a low wooden veranda stool"*) and keep hand gestures natural and close to the body rather than stretching past foreground objects.
9. **Dynamic Shot Variety (Wide Establish → Action Turns → Close-Ups → Imagination Cutaways):**
   - Holding the exact same wide establishing shot across 4–5 consecutive scenes makes a storybook video feel static and hides expressive comedy/story beats.
   - **Rule:** Use classic cinema coverage while preserving continuity:
     1. **Establish Wide** (show full spatial layout & all groups/teachers once).
     2. **Track Action & Head-Turns Beat-by-Beat** (split rapid back-and-forth moments—e.g., teacher facing Group A → turning to interruption in Group B → snapping left → whipping back right).
     3. **Cut to Expressive Close-Ups** for emotional/comedic reactions (e.g., confused toddlers staring at slates; classmates drawing chalk chikoos while Bindi giggles; close-up of twig drawing 5×6 dots in the dust).
     4. **Use Imagination Cutaways** whenever characters describe or picture something off-screen (e.g., neat 5×6 orchard rows, cheeky bats & squirrels eying ripe fruit, 8 pickers filling 120 baskets) instead of tiny thought bubbles over a static wide shot!
     5. **Return Wide** to resolve the scene. Keep each visual on screen ~6–14 seconds max.
10. **Render Educational Math / Numbers as Crisp Programmatic Overlays:**
    - When a children's story teaches numbers, equations, or spelling, do not rely on generative image models to render legible text in dirt or chalkboards. Instead, overlay a themed programmatic badge (e.g., a wooden-framed chalkboard *pati* slate card drawn with Pillow) timed cleanly to each equation in the narration (`5 rows × 6 trees = 30 trees`, `30 × 4 = 120`, `8 × 15 = 120`).
11. **Content-Aware Non-Occluding Caption & Math Badge Placement:**
    - Never hardcode captions at the bottom of every frame (bottom captions cover floor mats, slates, dust-dot grids, and food).
    - Do not rely solely on RGB skin-tone thresholds in warm-ochre storybooks (terracotta roof tiles and earthen mud floors match warm skin RGB). Instead, perform a multimodal semantic zone pass (`scripts/smart_layout.py` + cached `assets/scenes/layout_zones.json`) per subshot: default captions to `top_center` over sky/canopy/rafters, automatically drop captions to `bottom_center` when character heads (`scene_12c`), opening titles (`scene_01`), or upper dream clouds (`scene_18`) occupy the top, use compact corner zones (`top_left` / `top_right`) when both top-center and bottom-center carry focal art (`scene_15a`, `scene_16`, `scene_16b`, `scene_17a`), exchange math chalkboard badges into non-overlapping bottom or open-sky zones, and split subtitle/badge intervals cleanly across subshot cuts.

---

## 2. File Size, Video Format & Performance
5. **Keep Reviewable Images Under 2 MB (~500–750 KB):**
   - Raw `2K` outputs from `gemini-nano-banana-2.1` (~3.4 MB) can exceed remote IDE viewer proxy limits (`2097152 bytes` / 2 MB).
   - **Rule:** Automatically resize/compress saved scene JPEGs to `1920x1080`, quality `88`, `optimize=True` (~550–750 KB) on write so every image opens instantaneously.
6. **Default to 720p (`1280x720`, 24 fps) + Use 2-Pass VBR (Never Tight Single-Pass VBV Caps!) for `< 20 MB` Copies:**
   - Never use tight single-pass `-maxrate` / `-bufsize` VBV rate caps (e.g., `-maxrate 280k -bufsize 600k`) to squeeze under 20 MB—tiny VBV buffers starve scene-change keyframes (I-frames), causing every scene to open blurry for 1–2 seconds before sharpening!
   - **Rule:** Use **true 2-pass VBR** (`-b:v 325k -pass 1` then `-pass 2 -tune animation -qcomp 0.85 -rc-lookahead 60`, with **no tight `-maxrate`/`-bufsize` choke**, plus `-b:a 64k` AAC) so `x264` pours bits into scene-start keyframes (sharp from Frame 1!) while saving bits during slow low-motion drift, landing cleanly around ~18.5 MB.
7. **Self-Contained Local Media Stack (Zero `sudo` Required):**
   - `pip3 install --user imageio-ffmpeg Pillow numpy google-genai` gives a bundled `ffmpeg` binary plus image/audio/API tooling with zero root permissions.
8. **Avoid Giant 18-Input `xfade` Chains in `ffmpeg`:**
   - Chaining 17 `xfade` filters in one `ffmpeg` command decodes all 18 clips simultaneously and can stall for several minutes. Instead, apply a smooth `0.35s` fade-in/out per scene during per-scene render, then stitch with `ffmpeg -f concat -c copy` + stream-copy video while mixing BGM (~2 seconds total!).
9. **NEVER Use `ffmpeg zoompan` for Slow Ken Burns Motion (Causes Severe Shaking!):**
   - `ffmpeg`'s `zoompan` filter rounds `x`/`y` crop coordinates to integer pixels on each frame, causing ugly stair-step shaking/jitter on slow zooms and pans.
   - **Rule:** Use **true floating-point sub-pixel affine interpolation** (`PIL.Image.transform(..., Image.Transform.AFFINE, resample=Image.Resampling.BICUBIC)` piped to `ffmpeg`) with gentle `1.00 → 1.05` motion for silky-smooth, zero-jitter camera drift—or use rock-steady static pages with gentle fades.

---

## 3. Audio, Pacing & Narration Rules
8. **Natural Speaking Pace & Silence Trimming:**
   - Never slow neural TTS down (`-6%` / `-8%`) or apply large synthetic pitch shifts (`±10–18 Hz`)—it sounds sluggish and robotic.
   - If using `edge-tts` (`en-IN-NeerjaExpressiveNeural`), note its slow ~120 wpm base speed and ~0.5s built-in sentence padding; trim dead silence (`silenceremove`) and apply pitch-preserving `atempo=1.22`.
   - For studio-grade Indian-English storytelling & character acting, prefer **`gemini-3.8-flash-tts`** with `speech_metadata` style/pace cues (~$0.15 for a 5-minute story).
   - **Always set `"language": "en-IN"` explicitly inside `speech_config`** (do not rely on `style` text alone—otherwise voices like `Zephyr` fall back to `en-US`!).
   - **Auto-Calibrate Per-Line WPM (Never Apply a Blind Constant Multiplier to Generative TTS!):** LLM-based TTS (`gemini-3.8-flash-tts`) naturally varies from ~95 WPM (poetic intros/whispers) to ~290 WPM (if prompted with *"fast pace"*). Never put *"fast pace"* in character prompts; instead, measure each generated line's actual WPM after trimming leading/trailing/mid-line dead silence and apply `atempo = clamp(158 / raw_wpm, 0.85, 1.22)` so every single line lands smoothly in a consistent `150–165 WPM` storytelling band!
9. **Natural Conversational Pauses Between Speakers:**
   - Too-short gaps (`0.22s`) between speakers sound clipped and unnatural. Use **`0.60s–0.70s`** between different speakers, **`0.45s`** scene lead-in, and **`0.70s`** scene tail.
10. **Word-Count to Runtime Check Early:**
    - ~850–900 words of story ≈ **4.5–5.0 minutes** at brisk natural storytelling speed (~175–185 wpm) with 0.6s scene crossfades.
11. **Clean Speech-Over-Music Mixing (Sidechain Ducking + Vocal-Pocket EQ):**
    - Keep background music low (`volume=0.16`), carve a gentle `-3.5 dB` dip around `2.2 kHz` on the BGM (`equalizer=f=2200:t=q:w=1.2:g=-3.5`) so plucked instruments (sitar/santoor) don't clash with vocal clarity, and apply `sidechaincompress` triggered by the narration so music naturally swells in pauses and dips smoothly whenever anyone speaks.

---

## 4. Workflow, Cost & Tooling Guardrails
11. **Use a Frontier Reasoning Model for Phase 1 Storyboarding & Shot Breakdown (Never Lightweight/Hydrogen):**
    - Lightweight models produce sparse 1-shot-per-paragraph storyboards that miss rapid dialogue turns, comedic reaction shots, imagination cutaways, spatial eye-lines, and on-screen educational math/text cues—causing expensive downstream rework.
    - **Rule:** Phase 1 (*Story Analysis, Production Bible, Spatial Blocking & Multi-Shot Storyboard*) **MUST** be executed by a frontier reasoning model (e.g., Pro / Carbon tier). If the active conversation is running on a lighter model, either delegate Phase 1 via `invoke_subagent(..., Model="pro")` or recommend switching to a frontier reasoning model before generating any images.
12. **Principled Override + User-Verified Skill Self-Update Protocol:**
    - Separate skill guidance into **Hard Technical Invariants** (platform/encoding constraints like `< 1 MB` preview JPEGs, sub-pixel `Pillow AFFINE`, 2-pass VBR without tight VBV choke, per-line WPM normalization) vs. **Overridable Creative/Workflow Heuristics**.
    - Explicitly empower frontier models to **override** any creative or workflow heuristic when they reason out a demonstrably better solution for a specific story—stating briefly what they are overriding and why.
    - **Mandatory Evolution Loop:** Whenever an override or new technique is **verified by the user** as superior (even in a separate future conversation), the agent **MUST** immediately update `SKILL.md` and `references/lessons-learned.md`—and commit/push the update if stored in a cloud Git repository—so all future conversations inherit the improvement.
13. **Cloud Portability for Remote Conversations (`.agents/skills/` in a Cloud Git Repo):**
    - Machine-local `~/.gemini/config/` does not automatically follow users into fresh remote/cloud sandboxes.
    - **Rule:** Store the skill in a **cloud Git repository** (e.g., GitHub) at `.agents/skills/storybook-cartoon/SKILL.md` (with `references/` and `scripts/`). Any remote/cloud conversation that clones or opens that repo automatically discovers the skill via Antigravity's native `.agents/skills/` workspace discovery AND can `git commit && git push` verified skill updates straight back to the cloud.
14. **Ask Upfront: Illustrated Storybook (< \$1) vs. Hybrid Animated Clips (~\$5+):**
    - Pure illustrated storybook (`gemini-nano-banana-2.1` + `gemini-3.8-flash-tts` + `lyria-3.5` + local `ffmpeg` sub-pixel drift) costs **~\$1–\$2** for a 5–6 minute video.
    - Adding AI video clips (`gemini-omni-1.2-flash`) costs ~\$0.07/sec (~\$4+ for 60s of clips). Default to offering the low-cost illustrated path first unless the user explicitly wants animated clips.
15. **Prefer Direct API Over Cross-OS Browser Automation:**
    - When the workspace runs on Linux and Chrome runs on Windows, browser file uploads (`browser_sandbox/uploads`) cannot see Linux files. Using the Gemini API directly on the workspace OS is faster, cleaner, and completely avoids cross-OS upload friction.
    - Even in cloud conversations, direct `google-genai` API calls (`gemini-nano-banana-2.1`) remain preferable to browser UIs like Google Flow because exact multi-image reference chaining, reproducible prompt scripts, automatic `< 1 MB` compression, and zero login/UI/anti-bot friction outweigh the minimal ~\$2 total API cost.
16. **Batch with Human Review Gates:**
    - Always review **References → Batch 1 (first 5 scenes) → Remaining Scenes → Audio Audition → Final Video** so visual continuity or pacing issues are caught before generating the entire set.
17. **Billing Safety Instructions for Users:**
    - Guide users to Google AI Studio **Prepay** with **Auto-Reload OFF** and a **Project Monthly Spend Cap** (e.g., \$8 when using Google AI Pro's \$10/month included credits) so surprise charges are impossible.

---

## 5. Additional Lessons — Printable Picture Books, Musical Carols, Hybrid Animation & Pacing Polish (*A Holiday Carol with Maya and Leo*)

18. **Solo Per-Turn TTS (`Tier 1 Invariant` — Never Use Multi-Turn Silence-Gap Batch Splitting or `<short pause>` Markup):**
    - Batching multiple dialogue turns from the same speaker into one `gemini-3.8-flash-tts` call separated by `<short pause>` and slicing via silence-gap DP (`split_batch_dp`) fails silently in three ways:
      1. Natural mid-line pauses (ellipses like *"One... plus two is three... plus three is six..."* or counting beats like *"one, two, three, four"*) score as inter-turn boundaries, cutting the tail of Speaker A's line and leaking it into Speaker A's *next* slot after Speaker B interrupts!
      2. Gemini TTS can literally speak the string `"Short pause"` aloud.
      3. Minor script revisions inside a batch desync every turn index downstream.
    - **Rule:** Always synthesize **1 single turn per Gemini TTS API call** (`solo_<key>.wav`, `~\$0.005/turn`) with zero XML/stage tags, keep automatic per-turn `429` fallback to `gemini-3.8-flash-lite-tts`, tighten unusually long internal silence gaps gently, and run an automated `gemini-3.8-flash` transcript + completeness audit on **every assembled scene WAV** before video rendering.

19. **Traditional Known Songs / Carols — Why AI Singing & Music Models Fail, and the Verified FluidSynth + Recitation Pattern:**
    - `gemini-3.8-flash-tts` prompted to sing a cappella drifts ~23–27 cents off integer MIDI pitches and wanders keys across verses.
    - `lyria-3-clip-preview` and `lyria-3.5` (which also require `http_options={"api_version": "v1beta"}` and `store=False`) block prompts referencing known traditional carol melodies or multi-verse lyrics with `400 recitation`, and compose an unrelated original melody (`DIFFERENT_MELODY`) even when single-verse lyrics succeed.
    - **Rule (`FluidSynth + Spoken Recitation`):** Install `fluidsynth` + `fluid-soundfont-gm` (`/usr/share/sounds/sf2/FluidR3_GM.sf2`), render the exact public-domain sheet music MIDI score in a warm acoustic ensemble (Celesta, Glockenspiel, rolled Nylon Guitar, Orchestral Harp, subtle Jingle Bells), and mix **tempo-matched, phrase-locked cheerful spoken recitation** in the approved child voice—verified by `gemini-3.8-flash` (`SPOKEN_OK`) to reject accidental singing, with `-2.8 dB @ 2.1 kHz` instrumental vocal-pocket EQ, `-3.5 dB` smooth dip under speech, and `-34.0 dB` deep BGM ducking during song spans.

20. **Young Children's Cast De-Nasaling & Print-vs-Audio Script Separation:**
    - Combining raw `Leda` with mild Praat (`1.05x` formant / `1.04x` pitch) + subtle denasal EQ (`-1.5 dB @ 1200 Hz`, `+0.8 dB @ 300 Hz`) removes vocal nasality while keeping a genuine ~9-year-old girl sound; `en-us-zeno` with Praat (`1.08x` formant / `0.97x` pitch) pairs cleanly as a ~7-year-old boy alongside warm young-woman narrator `Aoede`.
    - Drop redundant print dialogue attribution tags (*"he gasped"*, *"Maya said"*) in full-cast voice scripts when actors express the beat directly, while preserving physical action narration.

21. **Programmatic Diagram Spacing, Spoiler-Free Pauses & Full-Bodied 3D Characters:**
    - When generating card/tile grids (e.g., `6 × 7` or `12 × 13` staircase rectangles), enforce **square tiles and strictly equal horizontal/vertical gaps**—wider horizontal spacing makes rectangular arrays look confusingly square!
    - Keep interactive **"Your Turn!" pause diagrams spoiler-free** (floating neutral `?` badges/sparkles rather than directional solution arrows).
    - When characters leap out of game cards or illustrated pages, prompt for lively **full-bodied 3D characters** jumping out of the frame rather than flat card copies, and explicitly lock sibling height proportions across consecutive rug/sofa shots.

22. **Printable Picture-Book Design Standard (`Option A1 Gold`, Headless Chrome `11×8.5in`):**
    - Use a warm radial parchment canvas (`#FEFBF3 → #F6ECD6`), single antique gold outer perimeter rule, four bell-and-holly watercolor corners, full-width `16:9` artwork matching the exact text column width (`9.60in`), delicate divider, `Fraunces` display/carol typography paired with **100% uniform `14.2pt` `Nunito`** body prose across every story page (never shrink font per page!).
    - Open the Welcome Page gracefully on parchment with a warm story vignette (never a raw white character turnaround sheet or heavy box border), keep *"discovered it himself"* math-history attributions accurate, and precede every single-sided detachable cut-out card page at the back with an explicit blank white separator page for clean duplex printing.

23. **Per-Scene MP4 Cache Keying & Persistent `PROJECT_PLAN.md` Hygiene:**
    - **Rule (`Tier 1 Invariant`):** Never skip re-rendering cached per-scene `.mp4` files solely on matching duration—key caches on a digest of **`FX_VERSION` + caption text + overlay badges + scene image + scene WAV + Omni clip offsets/mtimes + 2D animation module mtimes** so caption-only edits or polish passes rebuild only changed scenes cleanly (and allow instant stitch recovery if a full encode hits a timeout).
    - Always maintain a living `PROJECT_PLAN.md` in `projects/<story-slug>/PROJECT_PLAN.md` tracking locked design/voice choices, verified deliverable sizes/audits, and open items so long iterative projects survive conversation compactions cleanly.

24. **Atomic Per-Line Downbeat-Locked Carol Recitation (Brisk Full Verses > Mid-Verse Fades):**
    - Mid-verse fadeouts feel abrupt on familiar cumulative carols—even with gradual cosine tapers—because listeners expect the cadence to resolve (*"and a partridge in a pear tree!"*). Playing full verses at a brisk, joyful tempo (`~145–152 BPM`) keeps runtime short without cutting the song short.
    - **Critical Alignment Bug Fixed:** Concatenating cumulative countdowns into one speech clip (e.g., *"Four calling birds, three French hens, two turtle doves, and a partridge in a pear tree!"*) removes natural musical breaths and makes the voice finish ~2s before the instrumental tonic chord.
    - **Rule:** Synthesize **each gift line as its own atomic clip** (`g4_calling`, `g3_hens`, `g2_doves`, `g1_and_pear`), leave closing phrases un-crushed (`tighten_gaps=None`), cap speed adjustments gently (`atempo <= 1.16x`, relaxing target BPM slightly if needed), and anchor every single line onto its exact 1909 Frederic Austin musical downbeat so the final word lands squarely on the tonic `C5` chord (`drift <= ±0.13s`).

25. **Non-Destructive Audio Preview Gating & Zero-Drift WAV Reuse:**
    - When adjusting song tempo, voice rhythm, or opening dialogue cadence mid-project, synthesize and mix isolated preview MP3s in an isolated directory (`assets/audio/v5_preview_brisk/`) without altering production scripts or WAVs.
    - Once the user signs off on the preview audio, load those exact verified stereo carol mixes and processed opening WAVs straight into production rather than re-calling TTS—guaranteeing zero random regeneration drift.

26. **Hybrid Animation Strategy — Pilot-First `gemini-omni-1.2-flash` + \$0 Procedural 2D Diagram Animations:**
    - Always render **1 pilot AI clip** first (`~\$0.42` per 6s `720p` clip) for user sign-off before generating an AI animation bundle.
    - Mute Omni clip audio tracks (keeping master cast + Foley + BGM). Distinguish `"single"` clips (which need `1.000` scale-matched breathing drift before/after plus `0.22s` blend-in / `0.35s` blend-out transitions) from `"interp"` start-to-end transition clips—and always recalculate Omni `start_sec` cues whenever brisker carols or script cuts shorten scene runtimes!
    - For structured math/card puzzles (building staircases, arcing cards between stacks, drawing progressive level lines, 180° staircase flips & locks), prefer **procedural 24 fps Pillow animations (`Option A`, `\$0`)** over AI video: AI models scramble card counts and animal icons, whereas procedural sprites guarantee 100% mathematical accuracy.
    - **Procedural Optimization & Clean Transitions:** Pre-bake drop-shadow RGBA sprites once per worker at inner-window resolution (`992×558`, ~3.75× faster than `1920×1080`), inline clean card extraction directly from permanent `assets/references/` files (never rely on temporary WIP renders), rotate rigid multi-card staircase polygons around their centroid while keeping individual card artwork right-side up (preventing upside-down crossfade ghosting), and hold the landed state cleanly whenever the static book illustration shows the pre-move diagram (`scene_19`).

27. **Show-Don't-Tell Video Tightening & Visual-First Reaction Timing:**
    - Print books often narrate physical beats and visual labels that viewers plainly see in animated video. Tightening video narration (*-71.5s* saved across a 5–7 minute movie while restoring complete Days 1–6 carols!) dramatically improves engagement without losing math clarity: remove redundant post-carol action recaps alongside Omni clips, drop *"Day Five—a staircase from one to five"* over labeled Pause diagrams, and let visual card flips replace *"Click! The two staircases locked together."*
    - **Inspect Actual Animation Timestamps Before Setting Dialogue Lead-In:** Never start a verbal gag reaction (e.g., *"Ooh la la—nice French touch with the beret and croissant!"*) before the animated punchline appears on screen. Extract a timestamped frame strip from the actual video clip, trigger synced Foley (`whoosh → click → wing`) during the silent visual buildup, and delay `lead` (`4.35s`) until right after the transformation and speech bubble land.

28. **Syncing Continuous Dialogue Across a Visual Cut (Split-Line Continuity):**
    - When Scene A introduces an idea and Scene B animates the top-down geometric payoff (e.g., *"Nobody needs cutting! Watch what happens when I flip my green staircase upside down and slide it onto yours!"*), split the verified multi-sentence recording cleanly at its silent mid-line pause (`1.25s..1.70s` → `1.475s` with `8ms` linear edge tapers), shorten the ivory transition fade (`0.10s`) across the cut, play the second half live over the `180°` flip animation, and end-anchor (`rel_t = -0.01s`, `1.65x`) the wooden *CLICK!* right onto the final word (`"yours!"`)—saving ~6s without re-calling TTS.

29. **Crisp Interjection Prompting, Absolute-Time SFX & Peaceful Finale Dissolves:**
    - Generative child voices naturally elongate dramatic callouts (*"Maaayaaa..."*). Explicitly instruct *"Say 'Maya!' cleanly and briskly in ONE quick crisp beat, do NOT stretch"* when punchy comic energy is wanted.
    - Support three SFX anchor modes in timeline builders: speech-onset (`rel_t >= 0`), speech-end (`rel_t < 0` for landing clicks right on a closing syllable), and absolute scene-start (`line_idx == -1`) for syncing clicks directly to procedural card arrivals or silent transformation hops.
    - End the final scene with a generous tail (`2.40s` audio hold), smooth `1.40s` raised-cosine visual dissolve to warm ivory, and `2.40s` raised-cosine BGM fadeout so the movie closes peacefully rather than cutting off abruptly.

30. **Direct-on-MP4 Multi-Frame Progression & Audio Slice Verification (`Tier 1 Invariant`):**
    - Never verify an animated film from single mid-scene screenshots alone. Extract multi-timestamp progression contact sheets directly from the final `< 20 MB` `.mp4` (proving animated arrivals, peak arcs, `90°`/`180°` mid-flip clearance, post-transform caption entry, and end-fade frames) + extract direct `.mp3` slices covering transitions, complete carols, Foley clicks, and dialogue cuts for `gemini-3.8-flash` `VERDICT: OK` verification.

31. **Bookstore Hardcover Typography for Ages 8+ (`Fraunces` + `Vollkorn` `lining-nums` + `Nunito`):**
    - Full-width (`9.60in`) `14.2pt Nunito` creates ~105-character lines that feel like a worksheet for older children (`8+`). Upgrading body prose to a **3-tier bookstore hierarchy** dramatically elevates neatness and readability:
      - **Display Titles & Folios:** `Fraunces` (`Bold`).
      - **Body Prose:** Literary serif `Vollkorn` (`12.8pt`, `1.48` line-height, regular `400`, bold-italic `#962D30` emphasis) inside a **centered `8.15in` measure** (`~68–78` chars/line). *(Retain `14.2pt Nunito` only as an option for early-reader ages `4–6`.)*
      - **UI Labels, Pause Notes & Math Ribbons:** Compact `Nunito` (`9.4–10pt`), displayed **selectively** (`KEY_MATH_SCENES` only) so narrative and pause pages breathe cleanly.
    - **Lining Numerals & Equation Locking (`Tier 1 Print Polish`):** Always set `font-variant-numeric: lining-nums;` globally so literary serif digits align uniformly in math prose, and bind short inline formulas (`3 × 3 = 9`, `6 × 6 = 36`, `1, 2, 6`) with `&nbsp;` in `format_book_prose()` so equations never split mid-formula across a line break. Eliminate single-word widows during final PDF audit.

32. **Hybrid AI-Scene + Programmatic Perspective Card Compositing:**
    - Even with strong reference sheets, AI image generators hallucinate generic Christmas-tree card faces or flip vertical staircase columns into horizontal rows on perspective rugs.
    - **Rule:** Generate the warm character & room illustration first (chained to `ref_cards_style.jpg` and prior-book reference scenes), sample strictly inside verified rug color pixels (`R - G > 28` for cranberry rugs, avoiding tan floor bleed) to erase scrambled AI cards with smooth woven grain, and composite exact `cards_cutout/` PNG sprites onto the floor via `PIL.Image.Transform.PERSPECTIVE`—including painting an active card cleanly onto a tilted card held in a character's hand.

33. **3-Layer Z-Depth Character Gags on Exact Mathematical Diagrams:**
    - When a comedic visual depends on an exact mathematical hole (e.g., an uneven `1, 2, 6 + 6, 2, 1 = 7, 4, 7` stack leaving an exact 3-card hole), never ask an AI model to draw the entire diagram + animal in one shot.
    - **Rule:** Render the exact card wall programmatically, generate separate matching **back** (tail/rump/feet) and **front** (head/neck) watercolor sprites on pure `#FFFFFF`, flood-fill alpha-mask both to clean transparent PNGs, and composite across **3 Z-layers**: (1) back sprite peeking out behind the wall, (2) exact programmatic card grid with dashed hole, and (3) front sprite clipped along the inner left/bottom hole edges so only the head & neck emerge out the front.

34. **Mandatory "Children's Book Editor" Review Gate & Direct `view_file` PDF QA:**
    - Before shipping or pushing any print storybook PDF, perform a cold full-book read-through wearing a Children's Book Editor hat (inspecting every rendered PDF page directly via `view_file`, which works even when `pdftoppm` is absent):
      - **Protect the Math Mystery (Zero Spoilers):** Remove any early clue that lets sharp `8+` readers short-circuit the discovery (e.g., stating *"even obviously gets 6 more"* alongside total `78` gives away `36` and `42` before building a single staircase).
      - **One Discovery Per Page + Standalone Sequel Backstory:** Split small tests (`2, 4, 6`) and scaled-up generalizations (`2..12`) onto separate pages, and give sequels 2–3 pages of backstory + visual recap so first-time readers follow effortlessly.
      - **Precision Math Phrasing:** Distinguish *"Day Six’s verse, 1 through 6"* from *"Days One through Six"* (which implies summing verses `1+3+6+10+15+21 = 56`), say *"twelve gift stacks"* instead of colliding *"twelve gifts"* with *"seventy-eight gifts"*, and ensure every *"Your Turn!"* question has one unambiguous target (*"how many cards are in one odd staircase?"*).
      - **Page-Turn Banter & Non-Example Puzzles:** Ensure dialogue bounces naturally across page turns (e.g., Mom's playful *"Any staircase?"* tease bridging Leo's boast into his rollercoaster counterexample), and include an Ages 8+ **"Spot the Trap!"** non-example challenge (e.g., `2 + 4 + 8 + 16`) with an upside-down answer key on the Activity Sheet.



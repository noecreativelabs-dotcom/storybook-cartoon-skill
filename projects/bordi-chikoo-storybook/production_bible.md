# Production Bible: *Under the Banyan, Between the Trees*
**Series:** Anandi & Chikoo Orchards (Episode 1)  
**Story Setting:** Bordi, coastal Maharashtra, India — late 1960s  
**Final Runtime:** `375.9s` (`6m 16s`) — 18 scenes / 28 active sub-shots  
**Format:** `1280x720` (16:9), `24 fps` Illustrated Storybook Cartoon (2-pass VBR `< 20 MB` `18.43 MB` shareable + `233.1 MB` HQ master for YouTube)

---

## 1. Visual Style & Art Direction
- **Style:** Warm hand-painted children's picture-book watercolor-and-gouache illustration with clean warm ink outlines, tropical sunlight, and nostalgic Studio-Ghibli warmth (no harsh neon or CGI gloss).
- **Color Palette:**
  - *Morning & School:* Terracotta red laterite earth, golden coastal sunlight, deep banyan emerald, warm cream cottons, chalk white.
  - *Orchard Lunch:* Glossy dark chikoo-leaf green, caramel chikoo brown, brass tiffin gold, bright lime-pickle and marigold accents.
  - *Evening Veranda & Dream Ending:* Indigo coastal dusk, amber kerosene-lantern glow, warm ochre dust, soft silver-blue moonlight.
- **Period Accuracy (Late 1960s Rural Coastal Maharashtra):**
  - Girls in simple cotton frocks or *parkar-polka* (traditional Maharashtrian skirt and blouse), oiled braided hair with cotton ribbons, barefoot, wooden framed *pati* (slate) with white chalk.
  - Aai in traditional cotton *lugda*/sari, small bindi, glass bangles, carrying a woven bamboo basket and stacked brass tiffin carrier (*dabba*).
  - Baba in simple off-white cotton kurta, tucked dhoti, striped woven cotton shoulder towel (*gamcha*).
  - Teachers in simple khadi cotton shirts/kurtas, dhotis; Teacher Kulkarni with round wire-rimmed glasses.

---

## 2. Character Cast & Reference Sheets (8 Total)

### Character Sheets
1. **`assets/references/ref_four_sisters.jpg`**
   - **Anandi (8 years old):** Tallest of the four. Single dark braid with red ribbon, mustard-yellow patterned *parkar-polka*, carries wooden-framed chalkboard slate.
   - **Bindi (6 years old):** Twin braids with blue ribbons, sky-blue cotton frock, mischievous smile.
   - **Chinti (4 years old):** Short hair with coral ribbon clip, soft coral-pink cotton frock, curious wide eyes.
   - **Kunti (2 years old):** Tiny toddler, curly top-knot with yellow thread, loose light-green sleeveless cotton *jhabla* frock.
2. **`assets/references/ref_adults_teachers.jpg`** *(original combined reference — kept for visual archive; do NOT pass directly into scenes to prevent cross-cast photobombing!)*
3. **`assets/references/ref_parents_only.jpg`** *(split sheet used for home/orchard scenes)*
   - **Aai (Mother, early 30s):** Low bun with white mogra flowers, maroon bindi, terracotta-and-gold-bordered cotton sari.
   - **Baba (Father, mid 30s):** Kind weathered face, mustache, off-white cotton short-sleeved kurta, white dhoti, striped *gamcha* towel on shoulder.
4. **`assets/references/ref_teachers_only.jpg`** *(split sheet used for school scenes)*
   - **Teacher Kulkarni (late 50s):** Silver hair, round wire-framed glasses, cream cotton shirt, white dhoti.
   - **Teacher Deshmukh (30s):** Neat mustache, expressive brows/hands, light-blue khadi kurta, white dhoti.

### Setting Reference Sheets
5. **`assets/references/ref_bordi_coastal_lane.jpg`:** Red laterite earth lane, feathery casuarina (*suru*) trees, sparkling Arabian Sea, low stone wall, chikoo orchard beyond.
6. **`assets/references/ref_banyan_school.jpg`:** Ancient banyan (*vad*) tree with hanging aerial roots, swept red earth, woven palm-leaf mats, village cottages in background.
7. **`assets/references/ref_chikoo_orchard.jpg`:** Prop-clean rows of mature glossy dark-green chikoo trees with small egg-sized brown chikoos in dappled shade.
8. **`assets/references/ref_evening_veranda.jpg`:** Wooden-pillared Konkan/Maharashtra village house veranda at twilight, tiled eaves, kerosene hurricane lantern, chikoo orchard silhouettes.

---

## 3. Finalized Production Pipeline & Gemini API Stack
- **Illustrations (`gemini-nano-banana-2.1`):** Direct `google-genai` Interactions API, `16:9`, saved at `1920x1080` JPEG q88 (`< 1 MB` per frame for IDE proxy compatibility). Strict master-shot continuity chaining (`scene_05.jpg` anchors school scenes; `scene_13/14/17.jpg` anchor evening veranda scenes).
- **Narration & Multi-Voice Cast (`gemini-3.8-flash-tts`, explicit `"language": "en-IN"`):**
  - `Narrator`: `Kore`
  - `Aai`: `Aoede`
  - `Bindi`: `Aoede`
  - `Baba`: `Charon`
  - `TeacherDeshmukh`: `Puck`
  - `Anandi`: `Leda`
  - `Boy` (school interruption): `Leda`
  - Per-line silence trimming and automatic WPM normalization via `scripts/calibrate_narration_wpm.py` (`TARGET_WPM = 158.0`, `0.65s` pauses between speakers).
- **Background Music (`lyria-3.5`):** Continuous gentle coastal morning raga (`assets/audio/bgm_morning_raga.mp3`), mixed at `volume=0.16` with `-3.5 dB` vocal-pocket EQ at `2.2 kHz` and automatic `sidechaincompress` ducking under narration.
- **Rendering & Overlays (`scripts/render_storybook.py` + `scripts/smart_layout.py`):**
  - Silky-smooth sub-pixel floating-point camera drift (`Pillow AFFINE + BICUBIC`, never `ffmpeg zoompan`).
  - Dynamic multi-shot coverage (28 active sub-shots across 18 scenes, including `scene_18a.jpg` veranda grin → soft dissolve into `scene_18.jpg` shared banyan/chikoo dream cloud).
  - Wooden-framed chalkboard (*pati*) `MATH_SLATE_CARDS` (`3 × 5 = ?`, `3 × 5 = 15`, `5 × 6 = 30`, `30 × 4 = 120`, `8 × 15 = 120`).
  - Per-subshot non-occluding caption & math placement via `assets/scenes/layout_zones.json` (defaults captions to `top_center`, drops to `bottom_center` on `scene_01` title, `scene_12c` Baba, and `scene_18` dream cloud; swaps math boards into open bottom/sky zones).
  - True 2-pass VBR (`-tune animation -qcomp 0.85 -rc-lookahead 60`, no tight VBV cap) delivering `18.43 MB` crisp Frame-1 video + `233.1 MB` HQ master.

---

## 4. Detailed Storyboard & Continuity Log
See [STORYBOARD.md](./STORYBOARD.md) and [storyboard.json](./storyboard.json) for the full 18-scene / 28-subshot table, timestamps, narration script, motion curves, math overlays, and caption placement zones.  
See [LESSONS_LEARNED.md](./LESSONS_LEARNED.md) for all 18 visual, audio, rendering, and cloud-workflow rules.

## 5. Key Quality Fixes Completed in Episode 1
- **Split cast sheets** (`ref_parents_only.jpg`, `ref_teachers_only.jpg`) to eliminate parents photobombing school mats.
- **Explicit scale anchors** across `scene_02`, `scene_04`, `scene_10`, `scene_12`, `scene_16b` (tiny palm squirrels & egg-sized chikoos), and `scene_18` (7-ft door + *almari* cupboard).
- **Natural poses & slate accuracy:** Baba seated on a low wooden stool (`scene_13–17`, `18a`), Aai facing left toward Anandi, and Anandi's slate showing white-chalk multiplication (`3×5=15`, `5×6=30`) instead of Marathi letters (`scene_14`, `scene_18a`).
- **Ending expansion:** Added `scene_18a.jpg` (Aai talking warmly to grinning Anandi on the veranda) dissolving into `scene_18.jpg` (all four sisters dreaming of the banyan school framed by chikoo branches).
- **2-pass VBR sharpness fix:** Eliminated blurry scene starts caused by tight single-pass VBV caps (Scene 2 opening sharpness jumped from `495.6` → `1694.8`).
- **Non-occluding overlays:** Replaced bottom-only captions with per-subshot `layout_zones.json` placement.

# PROJECT_PLAN — *Twelve Rows for Baby Maya* (Anandi & Chikoo Orchards, Episode 2)

**Status:** Phase 2, generating reference sheets (video first; printable book after the video)
**Target:** a 2:30–2:50 storybook video, 1280×720 at 24 fps, delivered as both a <20 MB file and an HQ master
**Story source:** approved video script (below) and the fuller book text in the conversation draft (`episode2_story_draft.md`)

## Locked decisions (user-approved 2026-12-18)
- Late-1960s setting. Cousins Leo, Maya, Rohan *dada* and Meera are city cousins who once visited Bordi; Leo and Maya taught Anandi the staircase trick.
- A bullock cart takes the family to the hospital in Dahanu, brings Aai and Maya back, and carries everything in the move.
- They count **saplings** (78). There's no years-later epilogue.
- **One method only:** flip the 1-to-12 staircase, which makes 12 equal rows of 13, then multiply (12 × 13 = 156) and take half (78). This ties back to Episode 1's "multiplication needs equal rows".
- **No "Your Turn" pauses.**
- Voices: Narrator `Kore` (also speaks Chinti's, Kunti's and the aunties' lines inside the narration), Aai/Bindi `Aoede`, Baba `Charon`, Anandi `Leda`, all `en-IN`. Baby Maya is sound effects only.
- Video first, book second.

## References
| File | Source |
|---|---|
| `ref_four_sisters.jpg`, `ref_parents_only.jpg`, `ref_bordi_coastal_lane.jpg`, `ref_chikoo_orchard.jpg`, `ref_evening_veranda.jpg` | Copied from Episode 1 |
| `ref_pregnant_aai.jpg` | NEW: Aai at 8 months, everyday sari plus green baby-shower sari |
| `ref_baby_maya.jpg` | NEW: newborn Maya, and Aai (postpartum) holding her |
| `ref_triangle_plot.jpg` | NEW: bare triangular plot (road / stream / stone wall), no props |
| `ref_bullock_cart.jpg` | NEW: 1960s bail-gaadi with two white bullocks and bells |

## Shot list (video)
V1 baby shower · V2 names · V3 Anandi suggests Maya · V4 knotted string · V5a night cart · V5b hello Maya · V6a loading the cart · V6b tent nights · V7 just in time · V8 the triangle · V9 planting and lost count · V10 Anandi explains · V11 flip animation (procedural) · V12 rectangle → 78 · V13 night ending

## Milestone log
- [x] Story and video script approved
- [x] Project folder created, Episode 1 references and scripts copied
- [x] New reference sheets generated → user sign-off (pregnant Aai, baby Maya, aerial triangle plot, bullock cart)
- [x] Scenes V1–V5 generated → reviewed ("Looks good"), then the remaining scenes (14 illustrated scenes total)
- [x] TTS (solo per-turn, ~158 WPM) → 145.0s total; Flash transcript audit passed (all lines complete, speaker order correct); BGM reuses Episode 1 morning raga
- [x] Procedural flip animation (`scripts/flip_animation.py`), render, 2-pass VBR → 18.30 MB, 720p, 2:25; contact-sheet QA passed
- [x] Drive upload: folder `1ziC2ymhTZ-T5W2PCuzEIsR0LnsZE2Hhb` (inside project folder). <20MB `1wCwOe855uROD4zNYNw8gU6IPor9NoDmO`, HQ master `1BNs13ZTdO_B3LUTrKZJlHie4vbIlU_v3`. Use `gdrive mutate update <ID>` for re-renders.
- [ ] User feedback on the video
- [ ] Printable picture book (11×8.5 landscape, fuller 16-spread STORY.md text; may need extra book-only illustrations)

## Rebuild ($0)
`python3 scripts/render_storybook.py --scenes all` (uses committed scene JPEGs, scene MP3s and timings.json; WAVs are gitignored, and the renderer falls back to the MP3s).
Audio QA: `python3 scripts/audit_audio_ep2.py`. Flip preview: `python3 scripts/flip_animation.py /tmp/flip`.

## Lessons (Episode 2)
- Triangle plot: a ground-level view reads as a road; use an aerial or elevated view.
- To show Aai changed (pregnant/postpartum) while the parents sheet contains her: "EXACTLY N people" + "use ONLY Baba from that sheet".
- Chain the planted-plot scenes to one anchor image (v09 → v10/v13, v10 → v12) for a consistent orchard.
- Math beat as a zero-cost Pillow animation on a blurred story background, with captions at the bottom so they never cover the panel.
- Short 2–3 min target: 15 shots at ~158 WPM gave 2:25.

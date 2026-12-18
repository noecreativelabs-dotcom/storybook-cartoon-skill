# Handoff Guide — *Anandi & Chikoo Orchards* (`bordi-chikoo-storybook`)

Pick up Episode 1 (*Under the Banyan, Between the Trees*) or create Episode 2 in any new local or cloud Antigravity conversation.

---

## 1. Status & Published Links
- **Episode 1 Status:** Complete & verified (`375.9s` / `6m 16s`, 18 scenes / 28 active sub-shots, `1280x720`, `24 fps`).
- **Total API Spend (Episode 1):** ~\$2.30 (well under a \$10/month Google AI Pro credit).
- **GitHub Repository (Skill + Project):** https://github.com/noecreativelabs-dotcom/storybook-cartoon-skill
  - Reusable skill: `.agents/skills/storybook-cartoon/SKILL.md`
  - This project: `projects/bordi-chikoo-storybook/`
- **Finished Episode 1 Videos on Google Drive (Anyone with link can view):**
  - Folder (both MP4s): https://drive.google.com/drive/folders/1mzeTxxZ56PaRa_wm37lN0n7H9tpUvb43
  - HQ Master for YouTube (`233.1 MB`): https://drive.google.com/file/d/1LrC3Imige0sHHw4Liyyk9ZlMWOvtAaIG/view?usp=drivesdk
  - Crisp `< 20 MB` Shareable Copy (`18.4 MB`): https://drive.google.com/file/d/1d-kgTCVr7twkcfEi1ycI3RfXJGpdojos/view?usp=drivesdk

---

## 2. Directory Map (`projects/bordi-chikoo-storybook/`)

| Path | Contents |
|---|---|
| `HANDOFF.md` | This guide — status, links, and quick-start commands |
| `STORYBOARD.md` | Human-readable 18-scene / 28-subshot table, timestamps, narration, math & caption zones |
| `storyboard.json` | Machine-readable storyboard consumed by audio/render scripts |
| `production_bible.md` | Visual style, period details, 8 reference sheets, cast voices, and revision log |
| `LESSONS_LEARNED.md` | Complete blueprint of visual, scale, audio WPM, 2-pass VBR, and cloud-workflow rules |
| `assets/references/` | All **8** character & setting reference sheets (`ref_four_sisters.jpg`, `ref_parents_only.jpg`, `ref_teachers_only.jpg`, `ref_adults_teachers.jpg`, `ref_bordi_coastal_lane.jpg`, `ref_banyan_school.jpg`, `ref_chikoo_orchard.jpg`, `ref_evening_veranda.jpg`) |
| `assets/scenes/` | All **28 active finalized scene JPEGs** (`< 750 KB` each) + `layout_zones.json` |
| `assets/audio/` | `timings.json`, calibrated `scene_01.mp3..scene_18.mp3` (`128k` MP3, ~158 WPM), and `bgm_morning_raga.mp3` (Lyria 3.5) |
| `scripts/` | `generate_scenes_gemini.py`, `generate_audio_gemini.py`, `calibrate_narration_wpm.py`, `smart_layout.py`, `render_storybook.py` |

*(Excluded from Git via `.gitignore`: `.env`, `output/`, bulky `.wav` masters, and `.mp4` renders.)*

---

## 3. Environment Setup in a New Conversation

```bash
pip3 install --user google-genai imageio-ffmpeg Pillow numpy
```

Create `.env` inside `projects/bordi-chikoo-storybook/` (only needed when regenerating images, voices, or music — **not** needed to re-render existing assets!):
```bash
GEMINI_API_KEY=<your-key-from-google-ai-studio>
chmod 600 .env
```

---

## 4. Quick-Start Workflows

### A. Re-render or Tweak Episode 1 (Works Immediately With Zero API Calls!)
`render_storybook.py` automatically falls back to the bundled `.mp3` narration tracks and loops `bgm_morning_raga.mp3` when `.wav` masters are absent:
```bash
cd projects/bordi-chikoo-storybook
python3 scripts/render_storybook.py --scenes all --out output/bordi_chikoo_storybook_under20mb_crisp_720p.mp4
```

### B. Regenerate a Specific Scene Illustration or Audio Line
```bash
# Regenerate one scene (auto-resizes to 1920x1080 JPEG < 1 MB)
python3 scripts/generate_scenes_gemini.py scene_14

# Regenerate audio & recalibrate WPM (~158 WPM across all speakers)
python3 scripts/generate_audio_gemini.py
python3 scripts/calibrate_narration_wpm.py
```

### C. Start Episode 2 (*Anandi & Chikoo Orchards*)
1. Use a **frontier reasoning model** (Pro / Carbon / Opus / Neon tier) for Phase 1 storyboarding — read `.agents/skills/storybook-cartoon/SKILL.md` first!
2. Create `projects/anandi-chikoo-ep2/` and copy `assets/references/` (always use split sheets `ref_parents_only.jpg` and `ref_teachers_only.jpg` — never `ref_adults_teachers.jpg` directly).
3. Reuse the exact same speaker voice assignments (`en-IN`): `Kore` (Narrator), `Aoede` (Aai/Bindi), `Charon` (Baba), `Puck` (TeacherDeshmukh), `Leda` (Anandi/Boy).
4. Once the user verifies any new technique or improvement, update `.agents/skills/storybook-cartoon/SKILL.md` and `references/lessons-learned.md` and push back to `main`.

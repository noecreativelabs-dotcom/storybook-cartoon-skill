# Storybook Cartoon Skill (`storybook-cartoon`)

A general-purpose, cloud-portable, self-evolving Antigravity skill for turning any children's story or script into:
- **An illustrated storybook cartoon video** (`720p`, crisp `< 20 MB` shareable MP4 + HQ master) with multi-shot visual continuity (`gemini-nano-banana-2.1`), expressive multi-voice character narration (`gemini-3.8-flash-tts`), custom instrumental background music (`lyria-3.5`), silky sub-pixel camera drift, optional hybrid AI motion clips (`gemini-omni-1.2-flash`), and optional procedural 2D diagram/card animations.
- **An optional printable picture-book PDF** (`11 × 8.5 in` landscape) with bookstore-grade typography, matching 16:9 illustrations, and clean duplex print layout.

Works for any theme, art style, cast, age group, or language/accent (`en-US`, `en-GB`, `en-IN`, etc.), with typical API spend around **\$1–\$2.50** for a 5–6 minute illustrated video.

## Quick Start in Antigravity

Antigravity automatically discovers skills located at `.agents/skills/<skill-name>/SKILL.md` inside any connected Git repository workspace:

1. **Attach or fork this repository** in your Antigravity project/workspace:
   - Connect `https://github.com/noecreativelabs-dotcom/storybook-cartoon-skill` (or your own fork) to an Antigravity project, **OR**
   - Copy `.agents/skills/storybook-cartoon/` into your own story repository (or add it as a `git submodule`).
2. **Add a Gemini API key** (via Antigravity credentials or a local `.env` file with `GEMINI_API_KEY=...`).
   - *Tip:* In Google AI Studio, enable **Prepay** with **Auto-Reload OFF** and set a **Monthly Spend Cap** so surprise charges are impossible.
3. **Start a conversation and share your story** (e.g., *"Turn this story into an illustrated storybook cartoon video and printable picture book"*). Antigravity will automatically load `storybook-cartoon` on Turn 1 and guide you through gated review checkpoints (**References → First Batch of Scenes → Remaining Scenes → Audio Audition → Final Video / PDF**).

## Repository Structure

```text
.agents/skills/storybook-cartoon/
├── SKILL.md                      # Main production workflow & Tier 1 / Tier 2 guidelines
├── references/
│   └── lessons-learned.md        # Battle-tested continuity, audio, animation & print lessons
└── scripts/                      # Reusable starter templates to adapt per story project
    ├── generate_scenes_gemini.py # Multi-reference scene generation (<1 MB 1920x1080 JPEGs)
    ├── generate_audio_gemini.py  # Solo per-turn multi-voice TTS + Lyria 3.5 BGM
    ├── calibrate_narration_wpm.py# Silence trimming & per-line WPM normalization
    ├── smart_layout.py           # Content-aware non-occluding caption & badge placement
    └── render_storybook.py       # Parallel sub-pixel 24fps renderer + 2-pass VBR <20 MB encode
```

## Self-Evolving Skill Design
- **Frontier Model Planning Mandate:** Phase 1 storyboarding and dense multi-shot breakdown use a frontier reasoning model (Pro tier) so pacing, eye-lines, and reaction cuts are planned cinematically.
- **Principled Override Authority:** Hard technical invariants (Tier 1) are separated from creative/workflow baselines (Tier 2), which the agent may override whenever a story benefits from a better approach.
- **Cross-Conversation Learning:** When you verify that a new technique or fix works better, the agent updates `SKILL.md` and `references/lessons-learned.md` (and can commit/push to your fork) so future stories inherit the upgrade automatically.

## Included Projects

### *Anandi & Chikoo Orchards* — Episode 1: *Under the Banyan, Between the Trees* (`projects/bordi-chikoo-storybook/`)
Complete, self-contained project package ready to tweak/re-render Episode 1 or launch Episode 2 from any local or cloud conversation:
- [HANDOFF.md](./projects/bordi-chikoo-storybook/HANDOFF.md) — Status, finished video links, and quick-start commands
- [STORYBOARD.md](./projects/bordi-chikoo-storybook/STORYBOARD.md) & [storyboard.json](./projects/bordi-chikoo-storybook/storyboard.json) — 18 scenes / 28 active sub-shots, narration, math overlays, and caption placement zones
- [production_bible.md](./projects/bordi-chikoo-storybook/production_bible.md) — Visual style, late-1960s Bordi details, cast voices, and revision log
- [LESSONS_LEARNED.md](./projects/bordi-chikoo-storybook/LESSONS_LEARNED.md) — Project-specific running lessons log
- `assets/references/` — All **8** character & setting reference sheets (including split `ref_parents_only.jpg` & `ref_teachers_only.jpg`)
- `assets/scenes/` — All **28** active finalized scene illustrations (`< 750 KB` each) + `layout_zones.json`
- `assets/audio/` — `timings.json`, calibrated `scene_01.mp3..scene_18.mp3` (~158 WPM, `en-IN`), and `bgm_morning_raga.mp3` (Lyria 3.5)
- `scripts/` — Ready-to-run project scripts (`render_storybook.py` works offline using the bundled `.mp3` files!)

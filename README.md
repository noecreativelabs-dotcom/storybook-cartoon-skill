# Storybook Cartoon Skill (`storybook-cartoon`)

Cloud-portable, self-evolving Antigravity skill for turning children's stories into illustrated cartoon videos (`< 20 MB`, `720p`) with multi-voice Indian/regional-accent narration (`gemini-3.8-flash-tts`), custom instrumental score (`lyria-3.5`), multi-shot visual continuity (`gemini-nano-banana-2.1`), programmatic math/educational chalkboard overlays, and crisp 2-pass VBR rendering.

## How to Use in Remote (Cloud) Antigravity Conversations

Antigravity automatically discovers any skill located at `.agents/skills/<skill-name>/SKILL.md` inside an active Git repository workspace:

1. **Push this repository to GitHub** (private or public), e.g. `https://github.com/<your-username>/storybook-cartoon-skill`:
   ```bash
   git remote add origin https://github.com/<your-username>/storybook-cartoon-skill.git
   git push -u origin main
   ```
2. **In any future Remote / Cloud Conversation:**
   - Open this GitHub repository as your cloud workspace (and create a subfolder like `projects/<new-story-name>/` for each new story), **OR**
   - Add `.agents/skills/storybook-cartoon` into any story repo (or via `git submodule`).
   - Antigravity will automatically load `storybook-cartoon` on Turn 1!

## Self-Evolving Skill Design
- **Frontier Model Planning Mandate:** Phase 1 storyboarding and dense shot-breakdown require a frontier reasoning model (Pro / Carbon tier).
- **Principled Override Authority:** Frontier models are explicitly authorized to override Tier 2 creative/workflow heuristics when they design a superior solution for a story.
- **Cross-Conversation Self-Updating:** Whenever an override or user-guided improvement is verified by the user, the cloud agent updates `.agents/skills/storybook-cartoon/SKILL.md` and `references/lessons-learned.md` directly and commits/pushes the improvement back to GitHub so every future cloud conversation inherits it.

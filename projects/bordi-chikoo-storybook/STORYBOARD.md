# Storyboard: *Under the Banyan, Between the Trees*

- **Setting:** Late-1960s Bordi, coastal Maharashtra, India
- **Final Runtime:** `375.93s` (`6m 16s`) — 18 scenes / 28 active sub-shots
- **Format:** `1280x720` (16:9), `24 fps`, sub-pixel `Pillow AFFINE + BICUBIC` motion, 2-pass VBR `< 20 MB` (`18.43 MB`) + HQ master (`233.1 MB`)
- **Audio:** `gemini-3.8-flash-tts` (`language="en-IN"`, calibrated ~158 WPM) + `lyria-3.5` morning raga (`bgm_morning_raga.mp3`, sidechain-ducked)

---

## Reference Sheets (8 Total)

| ID | File | Purpose |
|---|---|---|
| `ref_four_sisters` | `assets/references/ref_four_sisters.jpg` | Character lineup sheet: Anandi (8), Bindi (6), Chinti (4), Kunti (2) |
| `ref_adults_teachers` | `assets/references/ref_adults_teachers.jpg` | Character sheet: Aai, Baba, Teacher Kulkarni, Teacher Deshmukh |
| `ref_bordi_coastal_lane` | `assets/references/ref_bordi_coastal_lane.jpg` | Environment: Late-1960s Bordi red-earth lane, casuarina trees, Arabian Sea |
| `ref_banyan_school` | `assets/references/ref_banyan_school.jpg` | Environment: Giant banyan tree school with aerial roots and woven mats |
| `ref_chikoo_orchard` | `assets/references/ref_chikoo_orchard.jpg` | Environment: Shady chikoo orchard rows and picnic lunch mat |
| `ref_evening_veranda` | `assets/references/ref_evening_veranda.jpg` | Environment: Veranda at dusk lit by kerosene lantern, groundnuts, orchard silhouette |
| `ref_parents_only` | `assets/references/ref_parents_only.jpg` | Split character sheet: Aai & Baba only (prevents parents photobombing school scenes) |
| `ref_teachers_only` | `assets/references/ref_teachers_only.jpg` | Split character sheet: Teacher Kulkarni & Teacher Deshmukh only (prevents teachers photobombing home/orchard scenes) |

---

## Master Scene & Sub-Shot Breakdown

| Scene | Time | Dur | Active Shots & Motion | Caption / Math Placement | Math Overlay |
|---|---|---|---|---|---|
| `scene_01` | 0:00.0–0:14.6 | 14.6s | `scene_01.jpg` (100%, `zoom_in_slow`) | sub: `bottom_center` | — |
| `scene_02` | 0:14.6–0:35.7 | 21.1s | `scene_02.jpg` (100%, `pan_left_to_right`) | sub: `top_center` | — |
| `scene_03` | 0:35.7–0:52.3 | 16.7s | `scene_03.jpg` (100%, `zoom_in_slow`) | sub: `top_center` | — |
| `scene_04` | 0:52.3–1:16.6 | 24.3s | `scene_04.jpg` (100%, `pan_down_reveal`) | sub: `top_center` | — |
| `scene_05` | 1:16.6–1:43.1 | 26.6s | `scene_05.jpg` (100%, `pan_left_to_right`) | sub: `top_center` | — |
| `scene_06` | 1:43.1–1:49.4 | 6.3s | `scene_06a.jpg` (45%, `zoom_in_gentle`)<br>`scene_06b.jpg` (55%, `zoom_in_gentle`) | sub: `top_center`<br>sub: `top_center` | — |
| `scene_07` | 1:49.4–2:06.7 | 17.2s | `scene_07a.jpg` (48%, `zoom_in_gentle`)<br>`scene_07b.jpg` (52%, `zoom_in_gentle`) | sub: `top_center`, math: `bottom_center`<br>sub: `top_center`, math: `bottom_center` | `3 × 5 = ?` (*Middle Class Sum*, 30–92%) |
| `scene_08` | 2:06.7–2:32.5 | 25.8s | `scene_08a.jpg` (44%, `zoom_in_gentle`)<br>`scene_08b.jpg` (56%, `zoom_in_gentle`) | sub: `top_center`<br>sub: `top_center`, math: `bottom_left` | `3 × 5 = 15` (*Bindi's Row*, 52–95%) |
| `scene_09` | 2:32.5–2:52.6 | 20.1s | `scene_09.jpg` (100%, `zoom_out_warm`) | sub: `top_center` | — |
| `scene_10` | 2:52.6–3:14.9 | 22.4s | `scene_10.jpg` (100%, `pan_right`) | sub: `top_center` | — |
| `scene_11` | 3:14.9–3:30.1 | 15.2s | `scene_11.jpg` (100%, `pan_forward`) | sub: `top_center` | — |
| `scene_12` | 3:30.1–3:59.7 | 29.6s | `scene_12.jpg` (32%, `zoom_in_gentle`)<br>`scene_12b.jpg` (32%, `zoom_in_slow`)<br>`scene_12c.jpg` (36%, `zoom_in_gentle`) | sub: `top_center`<br>sub: `top_center`<br>sub: `bottom_center` | — |
| `scene_13` | 3:59.7–4:23.2 | 23.5s | `scene_13.jpg` (100%, `zoom_in_gentle`) | sub: `top_center` | — |
| `scene_14` | 4:23.2–4:43.6 | 20.4s | `scene_14.jpg` (100%, `zoom_in_slow`) | sub: `top_center` | — |
| `scene_15` | 4:43.6–5:07.7 | 24.1s | `scene_15.jpg` (28%, `zoom_in_gentle`)<br>`scene_15a.jpg` (36%, `zoom_in_slow`)<br>`scene_15b.jpg` (36%, `zoom_out_warm`) | sub: `top_center`<br>sub: `top_right`, math: `bottom_right`<br>sub: `top_center`, math: `bottom_left` | `5 rows × 6 trees = 30 trees` (*West Chikoo Plot*, 30–96%) |
| `scene_16` | 5:07.7–5:30.5 | 22.8s | `scene_16.jpg` (54%, `zoom_in_gentle`)<br>`scene_16b.jpg` (46%, `zoom_in_slow`) | sub: `top_left`, math: `upper_left_sky`<br>sub: `top_left`, math: `bottom_center` | `30 trees × 4 baskets = 120 baskets` (*Harvest Count*, 24–96%) |
| `scene_17` | 5:30.5–5:52.6 | 22.1s | `scene_17a.jpg` (48%, `pan_left_to_right`)<br>`scene_17.jpg` (52%, `zoom_in_gentle`) | sub: `top_right`, math: `bottom_center`<br>sub: `top_center`, math: `upper_left_sky` | `8 workers × 15 baskets = 120 baskets` (*One-Day Harvest*, 8–48%)<br>`5 × 6 = 30  •  30 × 4 = 120  •  8 × 15 = 120` (*Anandi's Orchard Math*, 52–96%) |
| `scene_18` | 5:52.6–6:15.9 | 23.3s | `scene_18a.jpg` (42%, `zoom_in_gentle`)<br>`scene_18.jpg` (58%, `zoom_in_slow`) | sub: `top_center`<br>sub: `bottom_center` | — |

---

## Full Narration & Visual Prompts by Scene

### scene_01 (0:00.0–0:14.6, 14.6s)
- **Visual Prompt:** Golden 1960s morning in coastal Bordi, Maharashtra. Tall feathery casuarina trees swaying gently in a sea breeze over a red laterite earth lane, sparkling Arabian Sea beyond. Warm hand-painted watercolor storybook cartoon style, soft sunlight.
- **Shots:** `assets/scenes/scene_01.jpg`
- **Narration:**
  - **Narrator:** In the late 1960s, on the golden coast of Bordi in Maharashtra, mornings always arrived with two kinds of music: the low, steady whoosh of the Arabian Sea just beyond the casuarina trees...

### scene_02 (0:14.6–0:35.7, 21.1s)
- **Visual Prompt:** Animated storybook shot of the four sisters from the reference sheet walking down the red-earth Bordi lane in morning sunlight: Anandi (8) leading with wooden slate under her arm holding little Kunti's (2) hand, Bindi (6) joyfully skipping behind, Chinti (4) crouching playfully to look at a pebble.
- **Shots:** `assets/scenes/scene_02.jpg`
- **Narration:**
  - **Narrator:** ...and the lively chatter of four sisters walking down a red-earth lane. Anandi, who was eight, led the way with her wooden slate tucked under one arm. Behind her came six-year-old Bindi, skipping over cracks, four-year-old Chinti inspecting every pebble, and two-year-old Kunti trotting along holding tight to Anandi's hand.

### scene_03 (0:35.7–0:52.3, 16.7s)
- **Visual Prompt:** Lush illustrated view of a 1960s Bordi chikoo orchard in warm morning sunlight: clusters of plump round brown chikoo fruits hanging among glossy dark-green leaves, dappled sea breeze light, hand-painted watercolor storybook style.
- **Shots:** `assets/scenes/scene_03.jpg`
- **Narration:**
  - **Narrator:** Bordi was famous for its cool coastal air and sprawling orchards of chikoo—round, brown-skinned fruits with sweet, grainy flesh that tasted like brown sugar and pears. Almost every family in the village tended chikoo trees, and Anandi's family was no exception.

### scene_04 (0:52.3–1:16.6, 24.3s)
- **Visual Prompt:** Wide majestic storybook illustration of the enormous ancient banyan tree in Bordi center, thick curtain-like grey aerial roots anchoring into swept red earth, woven palm mats arranged neatly beneath the emerald leaf canopy with children's wooden slates.
- **Shots:** `assets/scenes/scene_04.jpg`
- **Narration:**
  - **Narrator:** Before they could visit the orchard, though, there was school. In the center of Bordi stood an enormous banyan tree, so old that its thick grey roots hung down like curtains from its wide branches, anchoring into the ground like extra trunks. Beneath its cool, green roof lay the village school—no walls, no bells, just woven mats spread over swept earth.

### scene_05 (1:16.6–1:43.1, 26.6s)
- **Visual Prompt:** Lively wide view under the banyan tree school: Teacher Kulkarni with glasses teaching Anandi's older group by the main trunk on the left, Teacher Deshmukh moving between Bindi's middle mat and Chinti's little mat near the east roots on the right, subtle whimsical floating chalk-letters and dry leaves drifting in the dappled air.
- **Shots:** `assets/scenes/scene_05.jpg`
- **Narration:**
  - **Narrator:** Two teachers managed three classes at once in a whirlwind of cheerful chaos. Teacher Kulkarni stood near the main trunk with Anandi's oldest group, while Teacher Deshmukh moved between two mats by the east roots, teaching Bindi's middle group and Chinti's youngest beginners at the very same time. Because there were no walls, lessons floated through the air like dry leaves and tangled right into one another.

### scene_06 (1:43.1–1:49.4, 6.3s)
- **Visual Prompt:** Under the banyan tree mats, Teacher Deshmukh leans kindly over four-year-old Chinti's beginner mat holding up five fingers, when a boy on Bindi's middle mat behind him pops his hand high up in the air calling out. Expressive warm 2D cartoon animation.
- **Shots:** `assets/scenes/scene_06a.jpg`, `assets/scenes/scene_06b.jpg`
- **Narration:**
  - **TeacherDeshmukh:** Draw five—
  - **Boy:** Sir, what did you ask us to calculate again?

### scene_07 (1:49.4–2:06.7, 17.2s)
- **Visual Prompt:** Comedic animated cartoon shot: Teacher Deshmukh rubs his forehead with an exasperated sigh, points briskly toward Bindi's middle mat, then spins right back toward Chinti's tiny mat gesturing round fruit shapes while both mats freeze wide-eyed.
- **Shots:** `assets/scenes/scene_07a.jpg`, `assets/scenes/scene_07b.jpg`
- **Narration:**
  - **Narrator:** Teacher Deshmukh let out an exasperated sigh, rubbed his forehead, and snapped toward the middle mat,
  - **TeacherDeshmukh:** Three times five!
  - **Narrator:** Then, spinning right back to the littlest ones without taking a breath, he added,
  - **TeacherDeshmukh:** —round chikoos and color them!

### scene_08 (2:06.7–2:32.5, 25.8s)
- **Visual Prompt:** Split-focus comic storybook illustration on the woven mats: four-year-old Chinti staring in bewildered alarm at her tiny slate while kids on Bindi's row sketch lumpy brown chikoos, and Bindi bursts out giggling covering her mouth as she leans to whisper to her classmates.
- **Shots:** `assets/scenes/scene_08a.jpg`, `assets/scenes/scene_08b.jpg`
- **Narration:**
  - **Narrator:** For one hilarious second, the mats froze. Chinti's four-year-olds stared at their tiny slates in alarm, wondering how on earth to multiply three times five. Meanwhile, Bindi's middle group began sketching lumpy brown chikoos instead of doing sums! Then Bindi burst out giggling and whispered to her row,
  - **Bindi:** Silly! 'Three times five' was for us—the chikoos are for Chinti's mat!

### scene_09 (2:32.5–2:52.6, 20.1s)
- **Visual Prompt:** Joyful warm storybook scene under the banyan tree: Bindi's row laughing and writing numbers, Chinti's row happily drawing five round chikoos, Anandi studying attentively near Teacher Kulkarni, and right in the foreground two-year-old Kunti beaming proudly holding up a slate covered in wild white chalk squiggles while sparrows hop nearby.
- **Shots:** `assets/scenes/scene_09.jpg`
- **Narration:**
  - **Narrator:** With a chorus of 'Ohhh!' and stifled laughs, Bindi's group wiped their slates and solved three times five, Chinti's group happily drew five round chikoos, and Anandi's group turned back to Teacher Kulkarni—while toddler Kunti proudly held up a slate covered in chalk squiggles as if she had solved everything.

### scene_10 (2:52.6–3:14.9, 22.4s)
- **Visual Prompt:** Golden midday sunlight at the edge of the banyan courtyard: Aai in her earthy terracotta cotton sari smiling warmly, holding a cloth-covered woven basket and a gleaming stacked brass tiffin carrier, as the four sisters gather their slates excitedly to walk with her.
- **Shots:** `assets/scenes/scene_10.jpg`
- **Narration:**
  - **Narrator:** Just before the midday sun climbed high enough to warm the packed dirt, Aai, their mother, appeared at the edge of the courtyard. She carried a woven basket covered with a clean cotton cloth and a shiny brass tiffin box. On days when the orchard needed tending, Aai brought the girls straight out to meet Baba.

### scene_11 (3:14.9–3:30.1, 15.2s)
- **Visual Prompt:** Serene wide storybook illustration inside the chikoo orchard: neat straight rows of lush chikoo trees stretching into dappled coastal shade, glossy dark-green leaves, clusters of round brown chikoos tucked beneath the branches.
- **Shots:** `assets/scenes/scene_11.jpg`
- **Narration:**
  - **Narrator:** The orchard was a quiet, shady world. Rows of leafy chikoo trees stretched in neat, straight lines, their glossy dark-green leaves rustling in the sea breeze, with small round chikoos hanging in clusters beneath the branches.

### scene_12 (3:30.1–3:59.7, 29.6s)
- **Visual Prompt:** Heartwarming animated orchard picnic on a cloth mat between chikoo rows: Aai and Baba smiling with the brass tiffin open (bhakri, sabzi, steel tumblers), Baba splitting open ripe brown chikoos, toddler Kunti grinning happily with sticky brown chikoo smudges on both cheeks as Chinti laughs beside her steel tumbler.
- **Shots:** `assets/scenes/scene_12.jpg`, `assets/scenes/scene_12b.jpg`, `assets/scenes/scene_12c.jpg`
- **Narration:**
  - **Narrator:** Aai spread a large cloth mat between two rows of trees, and Baba joined them, wiping sweat from his forehead with his shoulder towel. They opened the tiffin to warm jowar bhakri, spicy potato sabzi, tangy lime pickle, and sweet buttermilk in steel tumblers. For dessert, Baba split ripe chikoos right off a low branch—and Kunti ended up with sticky chikoo smudges on both cheeks, making Chinti laugh so hard she nearly spilled her buttermilk.

### scene_13 (3:59.7–4:23.2, 23.5s)
- **Visual Prompt:** Cozy twilight storybook scene on the wooden-pillared village veranda: warm amber glow of a kerosene hurricane lantern illuminating Aai and Baba shelling groundnuts into a brass bowl, eight-year-old Anandi sitting beside them practicing numbers on her wooden slate, dark silhouettes of chikoo trees beyond.
- **Shots:** `assets/scenes/scene_13.jpg`
- **Narration:**
  - **Narrator:** Later that evening, after the lamps were lit on the front veranda and the sea breeze turned cool, Aai and Baba sat together shelling groundnuts while Anandi practiced on her slate. Neither Aai nor Baba had ever been able to attend school as children, though Baba knew every coastal wind and Aai knew just when a chikoo was ripe.

### scene_14 (4:23.2–4:43.6, 20.4s)
- **Visual Prompt:** Close warm evening veranda illustration lit by golden lantern light: Baba resting his hands kindly on his knees leaning toward Anandi, Anandi sitting up with bright excited eyes holding her slate, Aai smiling curiously over the groundnuts.
- **Shots:** `assets/scenes/scene_14.jpg`
- **Narration:**
  - **Baba:** Tell us, Anandi. What did you learn under the banyan today?
  - **Anandi:** We learned multiplication! It's a fast way to count when things are in equal groups, instead of counting one by one.
  - **Aai:** That sounds handy for chalk and slates. Could something like that help us out in the orchard?

### scene_15 (4:43.6–5:07.7, 24.1s)
- **Visual Prompt:** Animated close-up in warm lantern light on the veranda steps: Anandi kneels and uses a dry twig to draw 5 neat rows of 6 dots in the smooth ochre dust as Baba leans forward watching closely.
- **Shots:** `assets/scenes/scene_15.jpg`, `assets/scenes/scene_15a.jpg`, `assets/scenes/scene_15b.jpg`
- **Narration:**
  - **Narrator:** Anandi picked up a dry twig and smoothed a patch of dust near the veranda steps.
  - **Anandi:** Look, Baba. In our west plot, the chikoo trees are planted in 5 even rows, with 6 trees in every row. Instead of counting each tree one by one, you multiply 5 times 6, and you know right away there are 30 trees.

### scene_16 (5:07.7–5:30.5, 22.8s)
- **Visual Prompt:** Storybook illustration in warm golden lantern light: Anandi tapping her chin thoughtfully just like Teacher Kulkarni while explaining with a bright smile, Baba stroking his chin intrigued, Aai raising her eyebrows in delighted surprise, with a soft dreamy thought-bubble vignette of baskets of chikoos.
- **Shots:** `assets/scenes/scene_16.jpg`, `assets/scenes/scene_16b.jpg`
- **Narration:**
  - **Baba:** True enough. Now what about harvest time?
  - **Anandi:** Well, if each of those 30 trees gives about 4 baskets of chikoos, you multiply 30 times 4—around 120 baskets of fruit!
  - **Aai:** One hundred and twenty baskets! If we don't pick them quickly, the bats and squirrels will feast before we reach the market.

### scene_17 (5:30.5–5:52.6, 22.1s)
- **Visual Prompt:** Warm lantern-lit veranda illustration: Baba letting out an admiring smile and tracing the numbers '5 x 6 = 30', '30 x 4 = 120', '8 x 15 = 120' in the dust with his thumb while smiling proudly at Aai, as Anandi beams.
- **Shots:** `assets/scenes/scene_17a.jpg`, `assets/scenes/scene_17.jpg`
- **Narration:**
  - **Anandi:** One good picker fills about 15 baskets a day. If we hire 8 workers, 8 times 15 equals 120 baskets—so the whole plot gets picked in a single day!
  - **Baba:** Thirty trees, one hundred and twenty baskets, eight workers. No guessing, no running short of baskets, and no fruit left spoiling on the branches.

### scene_18 (5:52.6–6:15.9, 23.3s)
- **Visual Prompt:** Heartwarming animated ending: Aai tenderly pats Anandi's braid on the lantern-lit veranda, transitioning gently to cozy night inside the room where Anandi tucks her wooden slate beside her pillow with a peaceful smile, moonlight softly glowing over the chikoo trees outside the window.
- **Shots:** `assets/scenes/scene_18a.jpg`, `assets/scenes/scene_18.jpg`
- **Narration:**
  - **Aai:** Tomorrow, when you sit under that noisy banyan tree, listen extra closely. Your slate is already helping our orchard grow.
  - **Narrator:** Anandi grinned, tucking her slate safely beside her pillow that night. Under the banyan tree, the lessons might sound like a joyful jumble—but out between the rows of chikoo trees, every number had a place.

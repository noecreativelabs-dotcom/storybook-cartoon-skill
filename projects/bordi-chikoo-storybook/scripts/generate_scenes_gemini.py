#!/usr/bin/env python3
"""Generate or revise scene illustrations strictly enforcing ALL rules from LESSONS_LEARNED.md,
using Gemini Nano Banana 2.1 (gemini-nano-banana-2.1) via google-genai Interactions API."""

import base64
import os
import sys
from io import BytesIO
from pathlib import Path
from PIL import Image
from google import genai

PROJECT_DIR = Path(__file__).resolve().parent.parent
REF_DIR = PROJECT_DIR / "assets" / "references"
SCENES_DIR = PROJECT_DIR / "assets" / "scenes"
ENV_PATH = PROJECT_DIR / ".env"

# GLOBAL MANDATORY GUIDELINES ENFORCED ON EVERY SINGLE IMAGE (FROM LESSONS_LEARNED.MD)
STYLE_PREFIX = (
    "16:9 children's picture-book watercolor-and-gouache illustration with clean warm ink outlines, "
    "late-1960s rural coastal Bordi, Maharashtra, India. "
    "MANDATORY SKILL GUIDELINES (STRICTLY ENFORCE ALL): "
    "1) CHARACTER & OBJECT SCALE: Enforce realistic real-world proportions in every frame—8-year-old Anandi (~4 ft) reaches only to an adult's chest; "
    "6-year-old Bindi (~3.5 ft), 4-year-old Chinti (~3 ft), and 2-year-old toddler Kunti (~2.5 ft, adult knee height) scale down proportionally; "
    "village house doorways (~6.5-7 ft), veranda pillars, interior window sills (~3.5-4 ft off floor), and mature chikoo trees (20-30 ft tall with thick trunks—a seated adult reaches only the lower 2-3 ft of the trunk, well below the high leafy canopy!) tower realistically above people; "
    "chikoo fruits are SMALL egg/kiwi-sized (~2.5 inches across, smaller than a child's palm, 40-50 per harvest basket—NEVER coconut or melon sized!); "
    "Indian three-striped palm squirrels are TINY (~6 inches, smaller than a human hand). "
    "2) NO DUPLICATE CHARACTERS OR PROPS: Never draw the same character or carried prop (like Aai's brass tiffin) in two places in the same frame. "
    "3) CAST SEPARATION: Never include parents in school scenes or teachers in home/orchard scenes. "
    "4) NATURAL POSES & EYE-LINES: Characters speaking to each other face each other directly; seated adults sit naturally on mats or wooden stools (no hovering squats or stretched arms). "
    "5) CONTINUITY: Strictly match the exact character faces, hairstyles, outfits, setting details, and camera scale from the attached reference images. "
    "No text, no speech bubbles, no watermarks. "
)

SCENE_SPECS = {
    "scene_02": {
        "refs": ["ref:ref_four_sisters.jpg", "ref:ref_bordi_coastal_lane.jpg"],
        "prompt": (
            "Eye-level camera perspective down the sunlit red-earth Bordi coastal lane. "
            "The four sisters walk toward the viewer at realistic child scale relative to the full-height tiled village cottages (7-foot doorways towering well above 8-year-old Anandi), "
            "tall casuarina and coconut trees, waist-to-chest stone orchard wall with small egg-sized chikoos on trees behind it, and sparkling Arabian Sea beyond: "
            "Anandi (8, mustard parkar-polka, wooden slate under arm) holds toddler Kunti's (2, light-green frock) hand; Bindi (6, sky-blue frock) skips behind; Chinti (4, coral frock) crouches inspecting a pebble."
        ),
    },
    "scene_04": {
        "refs": ["ref:ref_banyan_school.jpg", "ref:ref_four_sisters.jpg"],
        "prompt": (
            "Wide majestic reveal of the enormous ancient banyan tree open-air school in Bordi matching ref_banyan_school.jpg. "
            "CRITICAL SCALE: The banyan tree is massive and ancient, and ALL children are drawn at the EXACT SAME small, realistic child scale relative to the banyan trunk, woven mats, and background cottages! "
            "On the right mats, three village children in simple 1960s cotton clothes sit cross-legged with slates. "
            "Walking into the dappled green shade on the left—at the exact same small realistic scale as the seated kids, NOT oversized in the foreground—are the four sisters: "
            "Anandi (8, mustard parkar-polka with slate) holding tiny Kunti's (2, light-green frock) hand, followed by Bindi (6, sky-blue frock) and Chinti (4, coral frock). Sparrows hop on the red earth."
        ),
    },
    "scene_05": {
        "refs": ["ref:ref_four_sisters.jpg", "ref:ref_teachers_only.jpg", "ref:ref_banyan_school.jpg"],
        "prompt": (
            "Wide establishing view of the open-air village school under the enormous ancient banyan tree. "
            "ONLY the two teachers and young village children (NO parents). "
            "THREE clearly separate groups of children on THREE distinct woven mats with clear red-earth space between them: "
            "1) LEFT MAT (by main trunk): elderly Teacher Kulkarni (round glasses, cream shirt, white dhoti) teaches Anandi's oldest group (Anandi in mustard parkar-polka writing on slate, two 8-year-old classmates, and toddler Kunti in green frock beside Anandi). "
            "2) CENTER-RIGHT MAT: Bindi's middle group of 6-year-olds (Bindi in sky-blue frock, an eager 6-year-old boy in cream shirt, and one classmate). "
            "3) FAR-RIGHT MAT: Chinti's youngest beginners of 4-year-olds (Chinti in coral frock plus two tiny 4-year-olds). "
            "Teacher Deshmukh (light-blue kurta, white dhoti, mustache) stands BETWEEN the Center-Right and Far-Right mats. Dry golden leaves drift gently."
        ),
    },
    "scene_06a": {
        "refs": ["scene:scene_05.jpg", "ref:ref_four_sisters.jpg", "ref:ref_teachers_only.jpg"],
        "prompt": (
            "CONTINUATION OF THE EXACT 3-MAT BANYAN SCHOOL LAYOUT IN scene_05.jpg (keep Left Mat with Teacher Kulkarni + Anandi's group visible on the left!). "
            "ACTION BEAT 1: Between the two right mats, Teacher Deshmukh turns his whole body and face clearly to the RIGHT, bending kindly toward the FAR-RIGHT beginner mat "
            "where 4-year-old Chinti (coral frock) and her two tiny classmates look up attentively as Deshmukh holds up five fingers to say 'Draw five—'. "
            "Behind Deshmukh's back on the CENTER-RIGHT middle mat, the eager 6-year-old boy sitting next to Bindi (sky-blue frock) is just beginning to raise his hand."
        ),
    },
    "scene_06b": {
        "refs": ["scene:scene_05.jpg", "ref:ref_four_sisters.jpg", "ref:ref_teachers_only.jpg"],
        "prompt": (
            "CONTINUATION OF THE EXACT 3-MAT BANYAN SCHOOL LAYOUT IN scene_05.jpg (keep Left Mat with Teacher Kulkarni + Anandi's group visible on the left!). "
            "ACTION BEAT 2 (THE INTERRUPTION): On the CENTER-RIGHT middle mat, the eager 6-year-old boy sitting beside Bindi (sky-blue frock) shoots his hand high up into the air calling out a question with an open mouth! "
            "Startled mid-sentence, Teacher Deshmukh (still standing between the Center-Right and Far-Right mats) whips his head and torso around to the LEFT to look at the interrupting boy, "
            "while Chinti's FAR-RIGHT mat watches waiting."
        ),
    },
    "scene_07a": {
        "refs": ["scene:scene_05.jpg", "ref:ref_four_sisters.jpg", "ref:ref_teachers_only.jpg"],
        "prompt": (
            "CONTINUATION OF THE EXACT 3-MAT BANYAN SCHOOL LAYOUT IN scene_05.jpg (keep Left Mat with Teacher Kulkarni + Anandi's group visible on the left!). "
            "ACTION BEAT 3 ('THREE TIMES FIVE!'): Standing between the two east mats, Teacher Deshmukh faces LEFT toward Bindi's CENTER-RIGHT middle mat looking comically exasperated—"
            "one hand rubbing his forehead with a big sigh while his other hand points briskly LEFT directly at the boy and Bindi's mat snapping 'Three times five!'. "
            "Chinti's FAR-RIGHT mat on the right watches wide-eyed."
        ),
    },
    "scene_07b": {
        "refs": ["scene:scene_05.jpg", "ref:ref_four_sisters.jpg", "ref:ref_teachers_only.jpg"],
        "prompt": (
            "CONTINUATION OF THE EXACT 3-MAT BANYAN SCHOOL LAYOUT IN scene_05.jpg (keep Left Mat with Teacher Kulkarni + Anandi's group visible on the left!). "
            "ACTION BEAT 4 ('—ROUND CHIKOOS AND COLOR THEM!'): CRITICAL FACING DIRECTION—Teacher Deshmukh has spun his ENTIRE BODY, SHOULDERS, AND FACE 180 DEGREES TO THE RIGHT so his back is to Bindi's middle mat and he is looking directly DOWN AND RIGHT at 4-year-old Chinti's FAR-RIGHT beginner mat, "
            "holding both hands out toward Chinti's mat shaped like small round chikoos! "
            "Both Bindi's CENTER-RIGHT mat behind his back and Chinti's FAR-RIGHT mat in front of him freeze wide-eyed in hilarious confusion!"
        ),
    },
    "scene_08a": {
        "refs": ["scene:scene_05.jpg", "ref:ref_four_sisters.jpg"],
        "prompt": (
            "Expressive medium close-up camera shot focusing on Chinti's FAR-RIGHT beginner mat under the banyan tree (with the hanging grey banyan roots and blurred background mats softly visible behind them for continuity). "
            "4-year-old Chinti (coral-pink frock, coral hair clip) and her two tiny 4-year-old classmates sit cross-legged staring down at their little black wooden slates in wide-eyed comedic alarm and bewilderment, "
            "clutching white chalk sticks, wondering how on earth to multiply three times five when they barely know how to write the number 5!"
        ),
    },
    "scene_08b": {
        "refs": ["scene:scene_05.jpg", "ref:ref_four_sisters.jpg"],
        "prompt": (
            "Expressive medium close-up camera shot focusing on Bindi's CENTER-RIGHT middle mat under the banyan tree (with the banyan trunk and Teacher Kulkarni's mat softly visible in the background-left for continuity). "
            "Sitting next to 6-year-old Bindi (sky-blue frock, twin blue-ribbon braids) are TWO 6-year-old classmates: the boy in a cream cotton shirt and a 6-year-old girl with a long braid wearing a soft lavender-purple frock (NO coral dress, do NOT draw 4-year-old Chinti on this mat!). "
            "Both classmates are earnestly drawing five small lumpy circles in white chalk lines on their black wooden slates (flat white chalk drawings, NOT real fruit!), "
            "while Bindi bursts out giggling joyfully with one hand near her mouth as she leans over to whisper to them!"
        ),
    },
    "scene_11": {
        "refs": ["ref:ref_four_sisters.jpg", "ref:ref_parents_only.jpg", "ref:ref_chikoo_orchard.jpg"],
        "prompt": (
            "Serene wide view inside the cool, shady chikoo orchard in Bordi. "
            "CRITICAL CONTINUITY & SCALE FIX: Mature chikoo trees are 20-30 feet tall with thick sturdy trunks soaring high overhead (standing Aai reaches well below the main canopy!). "
            "The ground between the tree rows is completely empty swept earth and grass—NO picnic mat, NO tiffin box, and NO tumblers on the ground yet (because Aai is still carrying them!). "
            "Chikoo fruits hanging in clusters among the glossy dark-green leaves are SMALL realistic egg/kiwi-sized brown fruits (~2.5 inches across, NOT coconut-sized!). "
            "Aai (terracotta cotton sari, carrying her cloth-covered woven basket in one hand and shiny stacked brass tiffin carrier in the other) walks peacefully down the shady aisle with the four properly-scaled sisters "
            "(Anandi reaches Aai's chest holding tiny knee-high Kunti's hand, alongside Bindi and Chinti)."
        ),
    },
    "scene_12": {
        "refs": ["ref:ref_four_sisters.jpg", "ref:ref_parents_only.jpg", "ref:ref_chikoo_orchard.jpg"],
        "prompt": (
            "Heartwarming wide-medium family picnic on a large woven cotton cloth mat spread on the shady earth between two rows of TOWERING MATURE 25-FOOT CHIKOO TREES. "
            "CRITICAL TREE-TO-HUMAN SCALE: Because the family is SITTING on the ground (~2.5-3 ft high when seated), their heads only reach the LOWER THIRD OF THE THICK BROWN TREE TRUNKS—the dense leafy green canopies soar high above them at the top of the frame (with just one graceful low-hanging branch laden with SMALL 2.5-inch egg-sized brown chikoos within standing reach). "
            "On the cloth mat: Baba (off-white kurta, white dhoti, striped gamcha towel) sits cross-legged splitting open a small egg-sized ripe brown chikoo; "
            "Aai (terracotta cotton sari) pours sweet buttermilk into shiny steel tumblers beside the open brass tiffin showing warm jowar bhakri, potato sabzi, and lime pickle. "
            "Anandi (mustard parkar-polka) and Bindi (sky-blue frock) smile eating small chikoo halves, toddler Kunti (light-green frock) grins adorably with sticky brown chikoo smudges on both cheeks, and Chinti (coral frock) laughs holding her steel tumbler."
        ),
    },
    "scene_12b": {
        "refs": ["scene:scene_12.jpg", "ref:ref_parents_only.jpg"],
        "prompt": (
            "Appetizing, warm storybook close-up shot looking down at the woven cotton picnic mat in the shady chikoo orchard (matching scene_12.jpg). "
            "Opened gleaming stacked brass tiffin tiers and steel plates neatly display a delicious 1960s Maharashtrian village lunch: "
            "warm round golden-brown flatbreads (jowar bhakri), a bowl of bright turmeric-spiced potato sabzi with mustard seeds and curry leaves, "
            "a small dish of rich red-orange tangy homemade lime pickle, and Aai's bangle-adorned hands pouring frothy white sweet buttermilk from a steel pitcher into shiny steel tumblers."
        ),
    },
    "scene_12c": {
        "refs": ["scene:scene_12.jpg", "ref:ref_four_sisters.jpg", "ref:ref_parents_only.jpg"],
        "prompt": (
            "Heartmelting, joyful storybook close-up shot on the orchard picnic mat (matching scene_12.jpg). "
            "On the left, Baba's kind weathered hands gently split open a small egg-sized soft ripe brown chikoo, revealing its warm caramel-brown grainy sweet flesh and shiny black seeds. "
            "Right in front of him, tiny 2-year-old toddler Kunti (sleeveless light-green frock, curly hair with yellow top-knot) beams with an enormous happy smile, "
            "holding a half-chikoo in sticky little fingers with adorable caramel-brown chikoo smudges all over both chubby cheeks! "
            "Right beside Kunti, 4-year-old Chinti (coral-pink frock, coral hair clip) laughs so hard with her head tilted back in delight that her shiny steel tumbler of white buttermilk tilts slightly."
        ),
    },
    "scene_14": {
        "refs": ["scene:scene_14.jpg"],
        "prompt": (
            "KEEP EVERYTHING IDENTICAL TO THE ATTACHED IMAGE scene_14.jpg (exact same veranda, pillars, lantern, groundnut basket, Baba seated on wooden stool, Aai facing left toward Anandi, and Anandi holding up her wooden chalkboard slate)—"
            "ONLY CHANGE THE CHALK WRITING ON ANANDI'S BLACK SLATE: erase the Marathi/Devanagari letters on her chalkboard slate and replace them with neat white hand-drawn chalk multiplication sums in standard numerals: '3 x 5 = 15' on the top line and '5 x 6 = 30' below it!"
        ),
    },
    "scene_15a": {
        "refs": ["scene:scene_14.jpg", "ref:ref_four_sisters.jpg"],
        "prompt": (
            "Warm lantern-lit over-the-shoulder close-up view by the veranda steps (matching the warm amber kerosene lantern light and ochre veranda dust of scene_14.jpg). "
            "8-year-old Anandi's hands (wearing red glass bangles and mustard sleeve) hold a small dry wooden twig, neatly drawing the final dot of a crisp, clearly countable grid of "
            "5 even horizontal rows with 6 neat dots in every row (30 dots total) in the smoothed ochre dust near the wooden veranda pillar base."
        ),
    },
    "scene_15b": {
        "refs": ["scene:scene_03.jpg"],
        "prompt": (
            "Full-screen storybook imagination cutaway illustration framed by a soft, dreamy hand-painted watercolor cloud vignette border. "
            "A clear, charming elevated bird's-eye / 3/4 view of the family's west chikoo orchard plot in golden Bordi coastal sunlight, "
            "showing mature lush dark-green chikoo trees planted in a crisp, unmistakable geometric grid of 5 EVEN ROWS with 6 CHIKOO TREES IN EVERY ROW (30 trees total), "
            "with clean swept red earth between the rows (NO people, NO picnic mat!), surrounded by a low rustic stone wall, casuarina trees, and the sparkling Arabian Sea beyond."
        ),
    },
    "scene_16b": {
        "refs": ["ref:ref_chikoo_orchard.jpg"],
        "prompt": (
            "Playful full-screen storybook imagination cutaway illustration framed by a soft, dreamy watercolor cloud vignette border (signaling Aai's imagination). "
            "Inside the Bordi chikoo orchard at twilight under a crescent moon: woven bamboo harvest baskets sit beneath the chikoo trees brimming with DOZENS of SMALL realistic egg/kiwi-sized round brown chikoos (~40-50 small chikoos per basket, NEVER giant melon-sized fruit!). "
            "Several TINY, realistic 6-inch three-striped Indian palm squirrels (much smaller than the baskets!) scamper playfully along branches and basket rims nibbling small chikoos, "
            "while small fruit bats swoop down from the starry dusk sky toward the ripe tree clusters. No people."
        ),
    },
    "scene_17a": {
        "refs": ["scene:scene_03.jpg"],
        "prompt": (
            "Cheerful full-screen storybook imagination cutaway illustration framed by a soft, dreamy watercolor cloud vignette border (signaling Anandi's harvest plan). "
            "Bright sunny harvest day in the Bordi chikoo orchard beneath towering 25-foot mature chikoo trees (NO picnic mat, NO tiffin box on the ground!): "
            "EXACTLY EIGHT smiling adult Maharashtrian village orchard workers (four men in 1960s white cotton kurtas/dhotis and Gandhi caps, and four women in tucked traditional cotton saris—8 workers total, clearly countable!) "
            "work cheerfully down the neat tree rows, plucking SMALL realistic 2.5-inch egg-sized brown chikoos from branches and ladders and filling neat stacks of woven bamboo harvest baskets (dozens of small chikoos per basket)."
        ),
    },
    "scene_18a": {
        "refs": ["scene:scene_14.jpg", "scene:scene_17.jpg"],
        "prompt": (
            "CONTINUATION OF THE EXACT LANTERN-LIT EVENING VERANDA SCENE IN scene_14.jpg AND scene_17.jpg: "
            "Warm, intimate medium veranda shot focusing on the loving exchange between Aai and 8-year-old Anandi. "
            "EXACTLY THREE PEOPLE TOTAL (NO duplicates!): "
            "On the center-right, Aai (rust-orange cotton sari, jasmine flowers in hairbun) leans forward warmly facing LEFT directly toward Anandi, gesturing gently and lovingly as she tells Anandi to listen closely under the banyan tree tomorrow (with Baba smiling proudly beside her on his low wooden stool on the right). "
            "On the left in the golden kerosene lantern glow, 8-year-old Anandi (mustard-yellow parkar-polka, red-ribbon braid) holds her wooden slate (showing neat white-chalk multiplication `5 x 6 = 30`) close to her chest, looking up at Aai and GRINNING EAR-TO-EAR WITH RADIANT JOY AND PRIDE! "
            "Keep the dark wooden veranda roof rafters across the top 16% clean and unobstructed."
        ),
    },
    "scene_18": {
        "refs": ["scene:scene_18_nodream.jpg", "scene:scene_05.jpg"],
        "prompt": (
            "KEEP THE EXACT SPACIOUS MOONLIT BEDROOM, 7-FOOT WOODEN DOOR ON THE LEFT, TALL WOODEN ALMARI CUPBOARD ON THE RIGHT, KEROSENE LANTERN, AND THE FOUR SMALL SLEEPING SISTERS HUDDLED PEACEFULLY UNDER THEIR PATCHWORK QUILT WITH ANANDI'S SLATE BESIDE HER PILLOW FROM scene_18_nodream.jpg "
            "(EXACTLY FOUR SLEEPING GIRLS ON THE MATTRESS—do NOT duplicate or resize any girl, and keep the empty earthen floor strip across the bottom 15% clean and unobstructed!). "
            "NEW DREAM ADDITION: Floating softly in the upper half of the dark bedroom air above the four sleeping sisters (with tiny delicate glowing watercolor dream-bubble wisps rising gently from all four sleeping girls up into one shared dream cloud), "
            "paint a soft, luminous golden-lit watercolor dream-cloud vision showing their cheerful open-air school beneath the giant hanging-root banyan tree framed by lush green chikoo branches heavy with clusters of small round brown chikoos!"
        ),
    },
}


def load_api_key() -> str:
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("GEMINI_API_KEY not found in env or .env")


def resolve_ref(ref_spec: str) -> Path:
    kind, name = ref_spec.split(":", 1)
    return (REF_DIR if kind == "ref" else SCENES_DIR) / name


def generate_one(client: genai.Client, sid: str):
    spec = SCENE_SPECS[sid]
    inputs = []
    for ref_spec in spec["refs"]:
        ref_path = resolve_ref(ref_spec)
        if not ref_path.exists():
            raise FileNotFoundError(f"Missing reference {ref_path} needed for {sid}")
        b64 = base64.b64encode(ref_path.read_bytes()).decode("ascii")
        inputs.append({"type": "image", "data": b64, "mime_type": "image/jpeg"})
    inputs.append({"type": "text", "text": STYLE_PREFIX + spec["prompt"]})

    print(f"[{sid}] Generating with {spec['refs']}...", flush=True)
    interaction = client.interactions.create(
        model="gemini-nano-banana-2.1",
        input=inputs,
        response_format={
            "type": "image",
            "aspect_ratio": "16:9",
            "image_size": "2K",
            "mime_type": "image/jpeg",
        },
    )
    if not interaction.output_image or not interaction.output_image.data:
        raise RuntimeError(f"[{sid}] No output_image returned!")

    out_path = SCENES_DIR / f"{sid}.jpg"
    raw_bytes = base64.b64decode(interaction.output_image.data)
    im = Image.open(BytesIO(raw_bytes)).convert("RGB")
    if im.width > 1920:
        im = im.resize((1920, int(round(im.height * 1920 / im.width))), Image.Resampling.LANCZOS)
    im.save(out_path, format="JPEG", quality=88, optimize=True)
    print(f"  -> Saved {out_path} ({im.width}x{im.height}, {out_path.stat().st_size // 1024} KB)", flush=True)


def main():
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    api_key = load_api_key()
    client = genai.Client(api_key=api_key)

    targets = sys.argv[1:] if len(sys.argv) > 1 else list(SCENE_SPECS.keys())
    for sid in targets:
        if sid not in SCENE_SPECS:
            print(f"Unknown scene id: {sid}", file=sys.stderr)
            continue
        generate_one(client, sid)


if __name__ == "__main__":
    main()

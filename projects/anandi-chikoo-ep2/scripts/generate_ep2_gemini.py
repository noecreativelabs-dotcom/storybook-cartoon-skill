#!/usr/bin/env python3
"""Episode 2 (*Twelve Rows for Baby Maya*) illustration generator.

Generates new reference sheets and scene illustrations with gemini-nano-banana-2.1
via the google-genai Interactions API. Saves 1920px-wide JPEG q88 (< 1 MB).

Usage:
  python3 scripts/generate_ep2_gemini.py ref_pregnant_aai ref_baby_maya ...
  python3 scripts/generate_ep2_gemini.py scene_v01 scene_v02 ...
Key: reads GEMINI_ULTRA_RAW_KEY (raw x-goog-api-key), then GEMINI_API_KEY, then .env.
"""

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

STYLE = (
    "16:9 children's picture-book watercolor-and-gouache illustration with clean warm ink outlines, "
    "nostalgic warm tropical light, late-1960s rural coastal Maharashtra, India (Bordi / Dahanu / Gholvad region). "
    "Strictly match the art style, faces, hairstyles and outfits of the attached reference images. "
    "No text, no letters, no speech bubbles, no watermarks. "
)

REF_SHEET_STYLE = (
    "CHARACTER/SETTING REFERENCE SHEET on a plain warm cream paper background (#FAF5EB-like), "
    "soft ground shadows only, no extra characters, no props unless listed. "
)

# ---------------------------------------------------------------- reference sheets
REF_SPECS = {
    "ref_pregnant_aai": {
        "refs": ["ref_parents_only.jpg"],
        "prompt": REF_SHEET_STYLE + (
            "Turnaround sheet of AAI ONLY (exact same face, low bun with white mogra flowers, maroon bindi, glass bangles as the reference) "
            "now about 8 months pregnant with a clearly round, gentle pregnant belly. Show THREE poses side by side: "
            "(1) front view standing in her everyday terracotta-and-gold-bordered cotton sari, one hand resting on her belly; "
            "(2) side profile in the same sari showing the round belly; "
            "(3) front view in a festive bright parrot-green silk sari with gold border and a fresh flower garland, for her baby shower. "
            "Exactly three figures of Aai, no Baba, no children, no basket, no tiffin."
        ),
    },
    "ref_baby_maya": {
        "refs": ["ref_parents_only.jpg", "ref_four_sisters.jpg"],
        "prompt": REF_SHEET_STYLE + (
            "Reference sheet for newborn BABY MAYA, the fifth sister. Show: "
            "(1) LEFT: Aai (exact face/bun/terracotta sari from reference, NOT pregnant anymore, flat tummy) standing and cradling the newborn in her arms, smiling down; "
            "(2) CENTER: close-up of the newborn alone lying on a soft folded white cotton cloth — tiny real-newborn proportions (about 50 cm long, smaller than toddler Kunti's torso), "
            "warm brown skin, button nose, soft fuzz of black hair, tiny curled fingers, wrapped loosely in a soft white cotton swaddle with a thin red thread on one wrist, eyes gently closed, peaceful; "
            "(3) RIGHT: the same baby awake, yawning, swaddled. Baby must look like a real tiny newborn, not a toddler. No other characters."
        ),
    },
    "ref_triangle_plot": {
        "refs": ["ref_bordi_coastal_lane.jpg", "ref_chikoo_orchard.jpg"],
        "prompt": REF_SHEET_STYLE.replace("on a plain warm cream paper background (#FAF5EB-like), soft ground shadows only, ", "") + (
            "SETTING REFERENCE, NO PEOPLE, NO ANIMALS, NO PROPS. CAMERA: HIGH BIRD'S-EYE AERIAL VIEW looking steeply down (about 60-70 degrees), like a hawk circling above, "
            "so the plot's TRIANGLE SHAPE is unmistakable as a flat triangle on the ground (NOT a long strip receding into perspective). "
            "A BARE, freshly cleared plot of red laterite earth shaped like a clear wide triangle (roughly equilateral): its POINTED TIP at the TOP-CENTER of the frame, its WIDE BASE across the BOTTOM of the frame. "
            "Its three edges: the LEFT edge is a dusty country road lined with small casuarina trees; the RIGHT edge is a small winding stream with reeds; "
            "the BOTTOM/base edge is a low grey laterite stone wall. OUTSIDE the triangle: neighbours' green chikoo orchards seen as round treetops from above, a few coconut palms, a small tiled-roof hut in a corner. "
            "INSIDE the triangle: completely bare tilled red earth with a few scattered rocks, no trees, no saplings. Warm morning watercolor light."
        ),
    },
    "ref_bullock_cart": {
        "refs": ["ref_bordi_coastal_lane.jpg"],
        "prompt": REF_SHEET_STYLE + (
            "PROP REFERENCE, NO PEOPLE: a traditional late-1960s Maharashtrian wooden bullock cart (bail-gaadi) shown in side view, "
            "with two large spoked wooden wheels with iron rims, a flat wooden bed with low side rails, a long wooden yoke pole, "
            "and a curved woven-bamboo/palm-mat canopy (chhappar) over the back half. Yoked to it: two white Indian bullocks with long curved painted horns "
            "(horn tips painted ochre), small brass bells on cords around their necks. Realistic scale: wheel about as tall as an adult's chest. "
            "Second smaller view on the right: the same cart from a three-quarter rear view, empty."
        ),
    },
}

# ---------------------------------------------------------------- scenes (filled in after reference sign-off)
SCALE = (
    "REALISTIC SCALE: 8-year-old Anandi (~4 ft) reaches an adult's chest; 6-year-old Bindi ~3.5 ft; 4-year-old Chinti ~3 ft; "
    "2-year-old Kunti ~2.5 ft (adult knee-to-hip height). 7-ft doorways and veranda pillars tower above the children. "
    "Never duplicate any character. Characters who talk to each other face each other. "
    "Sisters' outfits always: Anandi mustard parkar-polka + single braid with red ribbon; Bindi sky-blue frock + twin braids with blue ribbons; "
    "Chinti coral-pink frock + short hair with coral clip; Kunti light-green sleeveless frock + curly top-knot with yellow thread. "
)

POSTPARTUM = (
    "AFTER THE BIRTH: Aai is NO LONGER pregnant — flat, normal tummy, everyday terracotta-and-gold cotton sari, same face, low bun with white mogra flowers, maroon bindi. "
    "Baby Maya is a TINY newborn (smaller than toddler Kunti's torso) swaddled in soft white cotton with a fuzz of black hair. "
)

SCENE_SPECS: dict = {
    "scene_v01": {
        "refs": ["ref_pregnant_aai.jpg", "ref_four_sisters.jpg", "ref_evening_veranda.jpg"],
        "prompt": SCALE + (
            "DAYTIME BABY SHOWER (Dohale Jevan) on the wooden-pillared Konkan village veranda from ref_evening_veranda.jpg, now in warm late-morning sunlight. "
            "Strings of orange marigolds and green mango-leaf torans hang from the eaves. Aai, 8 months pregnant (round belly), wearing the festive parrot-green silk sari with gold border and white-and-orange flower garland "
            "from ref_pregnant_aai.jpg, sits on a wooden swing (jhula) hung by ropes from a beam and wound with marigolds and jasmine. "
            "In front of her on a low wooden stool is a brass plate; she has just lifted a cloth cover and is holding up one small square white barfi sweet with a delighted smile (a round brown pedha remains on the plate). "
            "Three smiling neighbour aunties in simple cotton saris (different colours: indigo, mustard, rose) sit on a mat to the left, clapping and singing. "
            "The four sisters stand to the right watching: Bindi (6, sky-blue frock) bounces up on her toes with arms raised in a happy squeal, Anandi smiling, Chinti and Kunti peeking. "
            "EXACTLY 8 people: Aai, 3 aunties, 4 sisters. No men."
        ),
    },
    "scene_v02": {
        "refs": ["ref_four_sisters.jpg", "ref_pregnant_aai.jpg", "ref_evening_veranda.jpg"],
        "prompt": SCALE + (
            "EVENING on the same veranda (ref_evening_veranda.jpg) lit by a warm kerosene hurricane lantern, indigo dusk sky, chikoo tree silhouettes beyond. "
            "Aai, 8 months pregnant, in her everyday terracotta-and-gold cotton sari (ref_pregnant_aai.jpg), sits on a low wooden stool smiling, both hands on her round belly. "
            "The four sisters lie and sit on a woven mat on the veranda floor around her, debating baby names: "
            "Bindi (6, sky-blue) laughing and holding up one small egg-sized brown chikoo fruit; Chinti (4, coral) counting rhymes on her fingers with a cheeky grin; "
            "toddler Kunti (2, light-green) standing beside Aai and gently patting Aai's belly with a very serious face; "
            "Anandi (8, mustard) lying on her tummy on the mat, chin in her hands, looking thoughtful. EXACTLY 5 people."
        ),
    },
    "scene_v03": {
        "refs": ["ref_four_sisters.jpg", "ref_cousins_maya_leo.jpg", "ref_evening_veranda.jpg"],
        "prompt": SCALE + (
            "Medium close-up of 8-year-old Anandi (mustard parkar-polka, single braid with red ribbon) sitting on the lantern-lit veranda edge at dusk, "
            "hugging her knees and smiling softly as she remembers. Above-right of her floats a soft, dreamy, round watercolor THOUGHT-CLOUD vignette with feathered edges showing a happy memory: "
            "on golden Bordi beach sand by the sea, her two city cousins from ref_cousins_maya_leo.jpg (keep their exact faces and hair: Maya, a girl about 8 with dark ponytail and burgundy ribbon; "
            "Leo, a younger boy about 6 with tousled light-brown hair) BUT dressed in simple late-1960s city cotton clothes (Maya in a pale green cotton frock, Leo in a red half-sleeve shirt and grey shorts, barefoot), "
            "kneeling with Anandi and drawing a little staircase of dots in the sand with a stick, all three laughing. "
            "Outside the cloud, only Anandi. Warm, nostalgic, gentle."
        ),
    },
    "scene_v04": {
        "refs": ["ref_pregnant_aai.jpg", "ref_four_sisters.jpg", "ref_parents_only.jpg"],
        "prompt": SCALE + (
            "Bright afternoon inside the simple village home's front room with a lime-washed wall, a wooden doorway and a window showing chikoo leaves. "
            "Aai, 8 months pregnant with a big round belly, in her everyday terracotta-and-gold sari (use ref_pregnant_aai.jpg for Aai), stands laughing. "
            "Chinti (4, coral frock) holds a long white cotton string with several small knots tied along it, stretching it around Aai's belly; "
            "toddler Kunti (2, light-green frock) hugs Aai's belly from the front with both short arms stretched wide — her arms clearly CANNOT reach all the way around. "
            "Baba (from ref_parents_only.jpg: mustache, off-white kurta, white dhoti, striped gamcha on shoulder — use ONLY Baba from that sheet, NOT the non-pregnant Aai) stands in the doorway on the right, laughing warmly with a hand on his chest. "
            "EXACTLY 4 people: Aai (pregnant, only once), Baba, Chinti, Kunti."
        ),
    },
    "scene_v05a": {
        "refs": ["ref_bullock_cart.jpg", "ref_bordi_coastal_lane.jpg", "ref_pregnant_aai.jpg"],
        "prompt": SCALE + (
            "NIGHT. Wide cinematic side view of the bullock cart from ref_bullock_cart.jpg (two white bullocks with ochre-tipped horns, woven canopy, spoked wheels) "
            "creaking along the red-earth Bordi coast road from ref_bordi_coastal_lane.jpg under a big full moon. Tall casuarina trees silhouetted, silver moonlight on the Arabian Sea in the distance. "
            "A glowing kerosene hurricane lantern swings from the front of the cart, casting warm amber light. Baba (off-white kurta, striped gamcha) sits at the front guiding the bullocks; "
            "under the canopy, Aai (pregnant, terracotta sari) rests on soft quilts, and the four small sisters peek out sleepily from behind her. "
            "Small figures in a big moonlit landscape, calm and tender, deep indigo and silver palette with warm lantern glow."
        ),
    },
    "scene_v05b": {
        "refs": ["ref_baby_maya.jpg", "ref_four_sisters.jpg"],
        "prompt": SCALE + POSTPARTUM + (
            "Soft MORNING light in a simple late-1960s small-town cottage hospital room: lime-washed walls, a tall wooden-shuttered window with sunlight streaming in, "
            "an iron-frame hospital bed with white sheets, a small enamel jug on a wooden side table. "
            "Aai sits up in the bed against pillows in her terracotta sari, tenderly holding newborn baby Maya (tiny swaddled newborn in white cloth, fuzz of black hair, red wrist thread, from ref_baby_maya.jpg). "
            "The four sisters crowd lovingly at the bedside leaning in, melting with wonder: Anandi and Bindi on the right side, Chinti (coral) gently laying a white knotted cotton string beside the baby to compare length, "
            "and toddler Kunti (light-green) standing on tiptoe at the bed edge pointing proudly at her own chest ('I'm the big sister now'). "
            "EXACTLY 6 people: Aai, baby Maya, 4 sisters. No doctors, no Baba."
        ),
    },
    "scene_v06a": {
        "refs": ["ref_bullock_cart.jpg", "ref_four_sisters.jpg", "ref_parents_only.jpg"],
        "prompt": SCALE + (
            "Bright busy late-morning in front of the family's Bordi village house (tiled roof, wooden pillars, red-earth yard, chikoo trees). "
            "The bullock cart from ref_bullock_cart.jpg is parked in the yard (bullocks resting under a tree), half-loaded with rolled cotton mattresses, brass pots, and a tall wooden almari cupboard tied with rope. "
            "Baba (ONLY Baba from ref_parents_only.jpg: mustache, off-white kurta, white dhoti, striped gamcha — do NOT draw Aai, she is at the hospital) lifts a wooden trunk onto the cart. "
            "Anandi (mustard) hands up a shiny brass pot; Bindi (sky-blue) drags a rolled mattress; Chinti (coral) carries Anandi's wooden-framed slate; "
            "toddler Kunti (light-green) solemnly carries a small knotted cloth bundle of pebbles with both hands. EXACTLY 5 people: Baba and 4 sisters."
        ),
    },
    "scene_v06b": {
        "refs": ["ref_four_sisters.jpg", "ref_chikoo_orchard.jpg"],
        "prompt": SCALE + (
            "NIGHT under a sky full of stars and the Milky Way. A simple canvas sheet is strung over a rope between two chikoo tree trunks in the family orchard to make a small A-frame tent, "
            "with a woven mat and quilts inside and a low kerosene lantern glowing warmly at the entrance. "
            "The four sisters lie inside on their tummies peeking out at the stars: Anandi pointing up and counting stars, Chinti looking up in wonder, Kunti cuddled between them, "
            "and Bindi (sky-blue) fast asleep with her head resting comically on Chinti's foot. EXACTLY 4 children, no adults. Cozy, calm, deep blue and amber palette."
        ),
    },
    "scene_v07": {
        "refs": ["ref_bullock_cart.jpg", "ref_baby_maya.jpg", "ref_four_sisters.jpg", "ref_parents_only.jpg"],
        "prompt": SCALE + POSTPARTUM + (
            "Golden early MORNING on the red-earth Bordi lane in front of the house. On the left, the family's bullock cart from ref_bullock_cart.jpg is fully loaded and tied with ropes (mattresses, almari, brass pots), "
            "with Baba (mustache, off-white kurta, striped gamcha) standing beside it pulling the last rope tight and turning to look, smiling broadly. "
            "On the right, a SECOND smaller bullock cart with one bullock jingles up the lane, driven by an old village man in a white cap; sitting on a quilt in the back is Aai (terracotta sari, not pregnant) holding swaddled newborn Maya and laughing. "
            "In the middle, the four sisters run joyfully toward Aai's cart with arms outstretched. "
            "EXACTLY ONE Aai (only in the second cart), ONE Baba, ONE baby, four sisters, one old cart driver."
        ),
    },
    "scene_v08": {
        "refs": ["ref_triangle_plot.jpg", "ref_four_sisters.jpg", "ref_baby_maya.jpg", "ref_parents_only.jpg"],
        "prompt": SCALE + POSTPARTUM + (
            "Mid-morning arrival at the NEW land. Camera slightly elevated behind the family, looking over the low grey laterite stone wall that forms the wide base of the bare red-earth triangular plot "
            "from ref_triangle_plot.jpg: the plot clearly NARROWS to a pointed tip in the distance, with the casuarina-lined road along its left edge and the small reed-lined stream along its right edge. "
            "Inside the triangle: completely bare red earth, a few rocks, and one curious black crow on a rock. "
            "In the foreground standing at the wall: Baba scratching his head looking puzzled; Aai (terracotta sari, not pregnant) holding swaddled baby Maya; "
            "Anandi (mustard) with one fist raised confidently, grinning ('We can do it!'); Bindi, Chinti and Kunti beside her raising fists too. "
            "The loaded bullock cart is parked on the road at the left edge of frame. EXACTLY ONE Aai, ONE Baba, ONE baby, four sisters."
        ),
    },
    "scene_v09": {
        "refs": ["ref_triangle_plot.jpg", "ref_four_sisters.jpg", "ref_baby_maya.jpg", "ref_parents_only.jpg"],
        "prompt": SCALE + POSTPARTUM + (
            "Early MONSOON planting day on the triangular plot from ref_triangle_plot.jpg, soft grey-gold clouds, damp dark-red earth, a light drizzle sparkle. "
            "Camera elevated three-quarter view so the triangle shape reads: near the pointed tip there is a single small chikoo sapling, then rows of knee-high young chikoo saplings (small, thin stems with a few glossy leaves, NOT big trees) "
            "get longer row by row as the plot widens toward the stone wall in the foreground; the last foreground row is still being planted. "
            "Baba digs a pit with a hoe; Aai (terracotta sari, not pregnant) passes a sapling while baby Maya is tied snugly in a cloth sling on her back; "
            "Anandi presses soil around a sapling; Chinti and Kunti stretch the white knotted cotton string between two saplings to measure the gap; "
            "Bindi (sky-blue) stands pointing at saplings counting on her fingers with a comically confused face, tongue out. "
            "EXACTLY ONE Aai, ONE Baba, ONE baby, four sisters."
        ),
    },
    "scene_v10": {
        "refs": ["scene:scene_v09.jpg", "ref_four_sisters.jpg", "ref_parents_only.jpg"],
        "prompt": SCALE + POSTPARTUM + (
            "Same planted triangle orchard as the anchor image scene_v09.jpg (rows of knee-high chikoo saplings behind), late afternoon after the rain, golden light. "
            "Eye-level medium shot: 8-year-old Anandi (mustard parkar-polka, red-ribbon braid) kneels at the edge of the plot holding a dry twig over a smoothed, flat, BLANK patch of reddish dust in the lower-center foreground "
            "(NOTHING drawn in the dust yet — keep that patch completely empty and evenly lit). She looks up and explains brightly to Baba, who crouches on his heels opposite her, interested, "
            "and Bindi, who leans over curiously. EXACTLY 3 people: Anandi, Baba, Bindi."
        ),
    },
    "scene_v12": {
        "refs": ["scene:scene_v10.jpg", "ref_baby_maya.jpg", "ref_four_sisters.jpg"],
        "prompt": SCALE + POSTPARTUM + (
            "Same place and light as anchor scene_v10.jpg, joyful celebration moment. Wider shot: Baba stands with both arms thrown wide in delighted amazement, laughing; "
            "Aai (terracotta sari, not pregnant) stands beside him gently rocking swaddled baby Maya and smiling proudly at Anandi; "
            "Anandi still kneels by the dust patch holding her twig, beaming; Bindi, Chinti and Kunti hop and cheer around her. "
            "The rows of young chikoo saplings stretch behind them to the triangle's tip. The dust patch shows only faint smoothed lines, no numbers or letters. "
            "EXACTLY ONE Aai, ONE Baba, ONE baby, four sisters."
        ),
    },
    "scene_v13": {
        "refs": ["scene:scene_v09.jpg", "ref_baby_maya.jpg", "ref_four_sisters.jpg"],
        "prompt": SCALE + POSTPARTUM + (
            "Peaceful NIGHT ending under a vast starry sky with a crescent moon. At the edge of the triangle orchard (rows of small young chikoo saplings silhouetted in silver moonlight stretching toward the pointed tip), "
            "the family lies together on woven mats and quilts on the ground. Aai lies on her side with swaddled baby Maya between her and Anandi; "
            "Anandi (mustard, red-ribbon braid) lies facing the baby, whispering to her with a tender smile, her wooden slate tucked beside her pillow. "
            "Bindi, Chinti and Kunti are asleep curled up nearby; Baba sits at the end of the mat, half-reclined, smiling up at the stars. A low lantern glows softly. "
            "EXACTLY ONE Aai, ONE Baba, ONE baby, four sisters. Deep indigo, silver and warm amber, very calm."
        ),
    },
}



def load_api_key() -> str:
    for var in ("GEMINI_ULTRA_RAW_KEY", "GEMINI_BOOKMAKER_RAW_KEY", "GEMINI_API_KEY"):
        if os.environ.get(var):
            return os.environ[var]
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("No Gemini API key found")


def resolve_ref(name: str) -> Path:
    if name.startswith("scene:"):
        return SCENES_DIR / name.split(":", 1)[1]
    return REF_DIR / name


def generate(client: genai.Client, sid: str):
    if sid in REF_SPECS:
        spec, out_dir, prefix = REF_SPECS[sid], REF_DIR, ""
    elif sid in SCENE_SPECS:
        spec, out_dir, prefix = SCENE_SPECS[sid], SCENES_DIR, ""
    else:
        print(f"Unknown id {sid}", file=sys.stderr)
        return
    inputs = []
    for r in spec["refs"]:
        p = resolve_ref(r)
        if not p.exists():
            raise FileNotFoundError(p)
        inputs.append({"type": "image", "data": base64.b64encode(p.read_bytes()).decode(), "mime_type": "image/jpeg"})
    inputs.append({"type": "text", "text": STYLE + prefix + spec["prompt"]})
    print(f"[{sid}] generating with {spec['refs']}", flush=True)
    it = client.interactions.create(
        model="gemini-nano-banana-2.1",
        input=inputs,
        response_format={"type": "image", "aspect_ratio": spec.get("aspect", "16:9"), "image_size": "2K", "mime_type": "image/jpeg"},
    )
    if not it.output_image or not it.output_image.data:
        raise RuntimeError(f"[{sid}] no image returned")
    im = Image.open(BytesIO(base64.b64decode(it.output_image.data))).convert("RGB")
    if im.width > 1920:
        im = im.resize((1920, round(im.height * 1920 / im.width)), Image.Resampling.LANCZOS)
    out = out_dir / f"{sid}.jpg"
    im.save(out, "JPEG", quality=88, optimize=True)
    print(f"  -> {out.name} {im.width}x{im.height} {out.stat().st_size // 1024} KB", flush=True)


def main():
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    client = genai.Client(api_key=load_api_key())
    for sid in sys.argv[1:]:
        generate(client, sid)


if __name__ == "__main__":
    main()

import concurrent.futures, os, subprocess, sys

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
OUT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final"
A4 = os.path.join(OUT, "A4_cloak_1.png")

STYLE = (
    "Vertical 9:16 grounded AAA dark-fantasy cinematic CG frame directly editing the EXACT reference image. "
    "KEEP PIXEL-IDENTICAL: the exact closed-for-the-night medieval dark-fantasy tavern fireside booth — exact crackling orange stone hearth fireplace on the left, "
    "exact tall arched rain-streaked blue-night tavern window in the back-right, exact stacked dark oak ale barrels, wine bottles, glowing amber hanging wall lanterns, "
    "exact tufted dark-brown leather bench, exact rustic oak table with the flickering tallow candle in the lower-left foreground, "
    "and the EXACT same silver-haired woman (same face, softly dried silver-white braided hair, diamond silver earring, dark-lace off-shoulder dress, and EXACT SAME deep-burgundy fur-trimmed velvet cloak wrapped around her shoulders!). "
    "NO text, NO UI, NO HUD, NO watermark."
)

JOBS = [
    (
        "A5_iced_fail",
        [A4],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Interactive Beat 3A - Playful Wrong Choice: Handed Freezing Iced Ale!): "
        "1) The viewer's hand (wearing a dark medieval sleeve cuff entering from lower-right foreground) sets down / holds out a heavily frosted, condensation-covered antique pewter tankard brimming with ice-cold foaming ale and visible clinking ice chunks on the oak table toward her. "
        "2) Wrapped in the exact same fur-trimmed burgundy cloak, she pulls back slightly with an adorably annoyed, pouting, shivering frown (puffed cheeks, cute furrowed brows, glaring playfully at the freezing cold tankard — charming comedic reaction!).",
    ),
    (
        "A6_mulled_wine",
        [A4],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Interactive Beat 3B - Instant Correction: Steaming Hot Spiced Mulled Wine!): "
        "1) The viewer's warm hand (entering from lower-right foreground) hands her an ornate antique brass-and-ceramic medieval goblet filled with hot spiced mulled wine, with rich curling wisps of warm white steam rising visibly in the golden hearth firelight. "
        "2) Wrapped snugly in the exact same fur-trimmed burgundy cloak, she cups both of her delicate hands warmly around the steaming goblet, eyes sparkling with delight and a soft, deeply charmed forgiving smile ('Okay, you're forgiven.').",
    ),
    (
        "A7_whisper",
        [A4],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Beat 4 - Warm Friendly Close-Up Finale by the Tavern Hearth): "
        "1) On the candlelit oak table below, the steaming brass goblet of mulled wine now rests neatly beside the flickering tallow candle. "
        "2) Wearing the exact same warm fur-trimmed burgundy velvet cloak snugly around her shoulders, she leans forward closer across the oak tavern table toward the viewer, silver-white braided hair framing her face, gazing warmly with a bright affectionate, grateful smile as she speaks softly by candlelight. "
        "Crackling orange firelight from the left stone hearth glows warmly across her face, blue midnight rain still streaming down the arched tavern window behind her, shallow cinematic depth of field.",
    ),
]

def run_one(item):
    prefix, refs, prompt = item
    cmd = [sys.executable, GEN, "--model", "gpt", "--num", "1", "--aspect", "9:16", "--prompt", prompt, "--out-dir", OUT, "--prefix", prefix]
    for r in refs:
        cmd += ["--ref", r]
    return prefix, subprocess.call(cmd)

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    print("TAVERN_A_STEP2_DONE:", list(ex.map(run_one, JOBS)))

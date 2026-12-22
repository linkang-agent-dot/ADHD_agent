import concurrent.futures, os, subprocess, sys

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
OUT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\carriage_v1"
C04 = os.path.join(OUT, "C04_cloak_1.png")

STYLE = (
    "Vertical 9:16 grounded AAA dark-fantasy cinematic CG frame directly editing the EXACT reference image. "
    "KEEP PIXEL-IDENTICAL: exact carved dark-oak medieval carriage cabin, exact glowing antique brass oil lantern on the right wall, "
    "exact deep tufted crimson-leather carriage seat, exact rain-streaked arched carriage window behind her showing blurred lantern-lit medieval tavern houses in pouring rain, "
    "and the EXACT same silver-haired woman (same face, softly dried silver-white braided hair, diamond silver earring, dark-lace off-shoulder dress, and EXACT SAME deep-burgundy fur-trimmed velvet cloak wrapped around her shoulders!). "
    "NO text, NO UI, NO HUD, NO watermark."
)

JOBS = [
    (
        "C05_iced_fail",
        [C04],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Interactive Beat 3A - Playful Wrong Choice: Handed Freezing Iced Ale!): "
        "1) The viewer's hand (wearing worn dark-brown medieval sleeve cuff entering from lower-right foreground) holds out a heavily frosted, condensation-covered antique pewter tankard brimming with ice-cold foaming ale and clinking ice chunks toward her. "
        "2) Wrapped in the exact same fur-trimmed burgundy cloak, she recoils slightly with an adorably annoyed, pouting, shivering frown (puffed cheeks, furrowed brows, staring reproachfully at the freezing cold drink — cute comedic reaction, NOT scary!).",
    ),
    (
        "C06_mulled_wine",
        [C04],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Interactive Beat 3B - Instant Correction: Steaming Hot Spiced Mulled Wine!): "
        "1) The viewer's warm hand (entering from lower-right foreground) hands her an ornate antique brass-and-ceramic medieval goblet filled with hot spiced mulled wine, with rich curling wisps of warm white steam rising visibly in the golden lantern light. "
        "2) Wrapped snugly in the exact same fur-trimmed burgundy cloak, she wraps both of her delicate hands warmly around the steaming goblet, eyes sparkling with delight and a soft, deeply charmed forgiving smile ('Okay, you're forgiven.').",
    ),
    (
        "C07_whisper",
        [C04],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Beat 4 - Intimate Whisper Finale arriving right outside the glowing X3 Medieval Tavern!): "
        "1) Through the rain-streaked arched carriage window behind her, the carriage has now pulled up right outside a warm glowing golden lantern-lit medieval timber tavern doorway ('Tavern Legend' sanctuary warmth). "
        "2) Wrapped in the exact same fur-trimmed burgundy cloak (now slipping slightly off one shoulder), she leans intimately forward VERY CLOSE toward the camera / viewer's side, her silver-white braided hair falling softly forward, gazing with irresistible warm allure, lips softly parted in an intimate whisper ('Don't take me home... take me to yours.'). "
        "Warm golden lantern light glows softly across her face and lips, shallow cinematic depth of field.",
    ),
]

def run_one(item):
    prefix, refs, prompt = item
    cmd = [sys.executable, GEN, "--model", "gpt", "--num", "1", "--aspect", "9:16", "--prompt", prompt, "--out-dir", OUT, "--prefix", prefix]
    for r in refs:
        cmd += ["--ref", r]
    return prefix, subprocess.call(cmd)

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    print("STEP3_DONE:", list(ex.map(run_one, JOBS)))

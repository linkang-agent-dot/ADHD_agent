import concurrent.futures, os, subprocess, sys

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
STUDY = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study"
OUT = os.path.join(STUDY, "tavern_A_final")
os.makedirs(OUT, exist_ok=True)

A2 = os.path.join(STUDY, "concepts_v1", "A2_tavern_fireside_booth_1.png")

STYLE = (
    "Vertical 9:16 grounded AAA dark-fantasy cinematic CG frame directly editing the EXACT reference image. "
    "KEEP PIXEL-IDENTICAL: the exact closed-for-the-night medieval dark-fantasy tavern fireside booth — exact crackling orange stone hearth fireplace on the left, "
    "exact tall arched rain-streaked blue-night tavern window in the back-right, exact stacked dark oak ale barrels, wine bottles, glowing amber hanging wall lanterns, "
    "exact tufted dark-brown leather bench behind her, exact rustic weathered oak table with the flickering tallow candle in the lower-left foreground, "
    "and the EXACT same silver-haired woman (same face, silver-white braided hair, diamond silver earring, dark-lace off-shoulder medieval gown). "
    "NO text, NO UI, NO HUD, NO watermark."
)

JOBS = [
    (
        "A3_towel",
        [A2],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Interactive Beat 1 - Drying her rain-wet silver hair with a warm tavern linen towel): "
        "1) A thick, clean cream-white woven medieval linen tavern towel is draped around her shoulders and she gently holds one end of the dry towel up beside her damp silver-white hair to dry off the rain (with the edge of a warm linen cloth also held out from the lower foreground). "
        "2) Her head tilts slightly with a gentle, relieved closed-eye smile as the warm fireplace light dries her off. "
        "3) Fewer raindrops on her face, cozy golden-orange hearth firelight from the left stone fireplace.",
    ),
    (
        "A4_cloak",
        [A2],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Interactive Beat 2 - Wrapped snugly in a warm fur-lined medieval tavern cloak by the fire): "
        "1) Her silver-white braided hair is now softly towel-dried (no longer dripping wet) and her skin is dry, warm, and softly rosy-flushed from the crackling hearth firelight on the left. "
        "2) Wrapped warmly and snugly around her shoulders and chest over her dark-lace dress is a heavy, plush deep-burgundy velvet medieval cloak with thick soft brown-grey fur collar trim — she holds the cozy fur collar gently together near her collarbone with her hands. "
        "3) Her expression has changed from shivering cold into a warm, cheerful, grateful smile gazing straight at the viewer.",
    ),
]

def run_one(item):
    prefix, refs, prompt = item
    cmd = [sys.executable, GEN, "--model", "gpt", "--num", "1", "--aspect", "9:16", "--prompt", prompt, "--out-dir", OUT, "--prefix", prefix]
    for r in refs:
        cmd += ["--ref", r]
    return prefix, subprocess.call(cmd)

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    print("TAVERN_A_STEP1_DONE:", list(ex.map(run_one, JOBS)))

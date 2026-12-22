import concurrent.futures, os, subprocess, sys

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
OUT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\carriage_v1"
C02 = os.path.join(OUT, "C02_master_drenched_1.png")

STYLE = (
    "Vertical 9:16 grounded AAA dark-fantasy cinematic CG frame directly editing the EXACT reference image. "
    "KEEP PIXEL-IDENTICAL: exact carved dark-oak medieval carriage cabin, exact glowing antique brass oil lantern on the right wall, "
    "exact deep tufted crimson-leather carriage seat, exact rain-streaked arched carriage window behind her showing blurred lantern-lit medieval tavern houses in pouring rain, "
    "and the EXACT same silver-haired woman (same face, silver-white braided hair, diamond silver earring, dark-lace off-shoulder medieval gown). "
    "NO text, NO UI, NO HUD, NO watermark."
)

JOBS = [
    (
        "C03_towel",
        [C02],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Interactive Caretaking Beat 1 - Drying her wet hair with a soft linen towel): "
        "1) A thick, soft cream-white woven medieval linen towel is draped gently around her damp silver hair and shoulders, with the viewer's warm hands (wearing worn dark-brown medieval leather cuffs/sleeves entering from the lower edges) gently patting and drying her wet silver strands. "
        "2) Her face tilts slightly up with eyes blissfully closed and lips parted in a soft, deeply relieved sigh of comfort as the warm towel dries her. "
        "3) Fewer water droplets on her cheeks, soft warm amber lantern glow across her face.",
    ),
    (
        "C04_cloak",
        [C02],
        STYLE + " "
        "MAKE ONLY THESE CHANGES (Interactive Caretaking Beat 2 - Wrapped snugly in a warm fur-trimmed cloak): "
        "1) Her silver-white braided hair is now softly dried (no longer dripping wet) and her skin is dry, warm, and softly rosy-flushed from the cozy amber lantern light. "
        "2) Wrapped warmly and snugly around her shoulders and chest over her dark-lace dress is a heavy, plush, weathered deep-burgundy velvet medieval cloak with thick soft brown-grey fur collar trim — she holds the cozy fur collar gently together with her hands. "
        "3) Her expression has melted completely from shivering cold into a radiant, shyly teasing, captivating warm smile gazing straight at the viewer ('Caught you.').",
    ),
]

def run_one(item):
    prefix, refs, prompt = item
    cmd = [sys.executable, GEN, "--model", "gpt", "--num", "1", "--aspect", "9:16", "--prompt", prompt, "--out-dir", OUT, "--prefix", prefix]
    for r in refs:
        cmd += ["--ref", r]
    return prefix, subprocess.call(cmd)

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    print("STEP2_DONE:", list(ex.map(run_one, JOBS)))

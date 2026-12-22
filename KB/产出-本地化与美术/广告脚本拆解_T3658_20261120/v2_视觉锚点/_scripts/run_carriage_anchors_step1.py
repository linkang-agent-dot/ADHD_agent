import concurrent.futures, os, subprocess, sys

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
STUDY = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study"
OUT = os.path.join(STUDY, "carriage_v1")
os.makedirs(OUT, exist_ok=True)

REF_B1 = os.path.join(STUDY, "concepts_v1", "B1_carriage_rain_interior_1.png")
REF_T3978_OPEN = os.path.join(STUDY, "t3978_0.jpg")

STYLE = (
    "Grounded, ultra-natural AAA dark-fantasy cinematic CG film realism matching reference 1's exact skin texture, glistening rain droplets, "
    "warm amber brass lantern light vs cold blue midnight storm rain, rich carved dark oak carriage interior, and shallow depth of field. "
    "Character MUST keep the EXACT same face, silver-white braided hair, diamond silver earring, and dark-lace off-shoulder medieval gown from reference 1 (F40). "
    "Modest tasteful cinematic framing (FB ad-safe, natural neckline). NO plastic doll skin, NO anime, NO text, NO UI, NO HUD, NO watermark."
)

JOBS = [
    (
        "C01_window_knock",
        [REF_B1, REF_T3978_OPEN],
        "Vertical 9:16 first-person POV from INSIDE the dark-oak medieval nobleman's carriage looking directly out through the rain-streaked arched carriage side window into a pouring midnight storm (echoing the exact dramatic window-knock composition of reference 2, translated 100% into a medieval dark-fantasy street!). "
        "Directly outside the wet rain-beaded glass window, the EXACT same drenched silver-haired woman from reference 1 (silver-white braided hair plastered by rain, wearing her rain-soaked dark-lace medieval gown) slams her right palm desperately against the wet carriage glass, "
        "BOTH eyes wide, tearful and pleading, mouth open calling out for help while glancing slightly back in fear at the dark rain-lashed medieval cobblestone street lined with glowing distant tavern lanterns. "
        "Inside foreground shows the dark carved oak window frame and warm amber lantern reflection on the wet glass. Dramatic cold storm blue outside vs warm sanctuary glow inside. " + STYLE,
    ),
    (
        "C02_master_drenched",
        [REF_B1],
        "Vertical 9:16 intimate first-person POV directly refining reference 1 as the MASTER CARRIAGE INTERIOR ANCHOR: "
        "KEEP PIXEL-CONSISTENT: exact carved dark-oak carriage cabin, exact glowing antique brass oil lantern on the right wall, exact deep tufted crimson-leather carriage seat, exact rain-streaked arched carriage window behind her showing blurred lantern-lit medieval tavern houses in pouring midnight rain, "
        "and the EXACT same silver-haired woman (silver-white braided hair dripping wet, diamond silver earring, dark-lace off-shoulder medieval gown). "
        "MAKE ONLY THESE 3 REFINEMENTS: "
        "1) Pull camera back slightly by ~15% to a comfortable waist-up medium close-up so there is clean natural framing room around her shoulders and lower chest (tasteful cinematic dark-lace neckline, naturally modest for broadcast ads). "
        "2) Make BOTH of her gorgeous blue-grey eyes evenly wide open, soft, glistening, and vulnerably pleading (fix any eye squint — completely natural symmetrical eyes gazing gently at the viewer!). "
        "3) She hugs her wet arms around herself shivering softly from the cold storm rain, raindrops sparkling naturally on her wet collarbone and wet silver strands clinging to her cheeks. " + STYLE,
    ),
]

def run_one(item):
    prefix, refs, prompt = item
    cmd = [
        sys.executable, GEN,
        "--model", "gpt",
        "--num", "1",
        "--aspect", "9:16",
        "--prompt", prompt,
        "--out-dir", OUT,
        "--prefix", prefix,
    ]
    for r in refs:
        cmd += ["--ref", r]
    return prefix, subprocess.call(cmd)

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    res = list(ex.map(run_one, JOBS))
print("C01_C02_DONE:", res)

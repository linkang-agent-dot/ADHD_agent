import concurrent.futures, os, subprocess, sys

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
STUDY = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study"
OUT = os.path.join(STUDY, "concepts_v1")
os.makedirs(OUT, exist_ok=True)

REF_F40 = os.path.join(STUDY, "f40_ref_1.jpg")
REF_T3658 = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs\ref_t3658_knight.jpg"

STYLE = (
    "Grounded, ultra-natural AAA dark-fantasy cinematic CG realism matching the second reference image's movie-grade skin texture, "
    "realistic rain droplets, warm golden firelight vs cold blue storm light, rich weathered oak wood grain, and shallow depth of field. "
    "Character MUST keep the EXACT face, silver-white braided hair, and dark-lace off-shoulder medieval corset gown silhouette of the first reference image (F40), "
    "upgraded from smooth 3D into authentic realistic cinematic skin with wet strands of silver hair clinging naturally to her cheeks and shoulders. "
    "NO plastic doll skin, NO anime, NO text, NO UI, NO HUD, NO watermark."
)

JOBS = [
    (
        "A1_tavern_rain_window",
        [REF_F40, REF_T3658],
        "Vertical 9:16 first-person POV from INSIDE a cozy, dimly lit medieval dark-fantasy tavern looking out through a rain-streaked leaded glass tavern door window into a torrential midnight storm. "
        "Directly outside the wet diamond-pane glass, the drenched silver-haired woman (EXACT face, braided silver-white hair, and dark-lace medieval gown from reference 1, now thoroughly rain-soaked and shivering) "
        "presses her right palm urgently against the wet glass pane, eyes tearful and pleading, glancing slightly back over her shoulder at the dark rain-lashed medieval cobblestone street lit by distant warm hanging tavern lanterns. "
        "Inside the foreground edge, dark weathered oak door frame and warm golden fireplace/candle glow softly reflect on the wet glass. Dramatic cold-storm blue outside vs warm honey-amber sanctuary light inside. " + STYLE,
    ),
    (
        "A2_tavern_fireside_booth",
        [REF_F40, REF_T3658],
        "Vertical 9:16 intimate first-person POV inside a quiet, closed-for-the-night medieval dark-fantasy tavern ('Tavern Legend' atmosphere), sitting directly opposite the drenched silver-haired woman at a rustic candlelit oak fireside booth. "
        "She sits huddled close on a worn leather-and-timber bench right beside a crackling stone hearth fireplace (warm orange firelight glowing richly from the left side across her wet cheekbones, glistening raindrops on her collarbones, and rain-dampened silver-white braids). "
        "She wears her rain-dampened dark-lace off-shoulder medieval bodice (from reference 1), hugging her arms softly as she shivers and looks up at the viewer with vulnerable, captivating eyes. "
        "Foreground lower edge shows the rustic weathered oak table with a flickering tallow candle. Background softly bokeh-blurred: rain pouring down a tall arched leaded-glass tavern window, stacked dark oak ale barrels, glowing amber wall lanterns, and wooden wine shelves. "
        "Unmatched cozy sanctuary atmosphere: blazing warm hearthfire amber vs cold blue midnight rain outside the window. " + STYLE,
    ),
    (
        "B1_carriage_rain_interior",
        [REF_F40, REF_T3658],
        "Vertical 9:16 intimate first-person POV sitting directly opposite the drenched silver-haired woman inside the tight, private, dimly lit interior of a medieval dark-wood and tufted crimson-velvet nobleman's carriage during a heavy midnight rainstorm. "
        "A small swaying antique brass oil lantern mounted on the carved dark oak wall casts rich honey-amber warm light across her glistening wet cheekbones, rain-soaked silver-white braided hair clinging to her neck, and damp dark-lace off-shoulder medieval gown (EXACT character from reference 1). "
        "She sits close on the plush worn burgundy leather carriage seat, shivering slightly with arms hugged around herself, gazing earnestly at the viewer with vulnerable, alluring eyes. "
        "Behind her, heavy rain streams down the arched wooden carriage window revealing blurred golden lantern-lit medieval cobblestone streets and tavern facades outside. Cozy, ultra-intimate enclosed space with warm lantern light vs cold rain outside. " + STYLE,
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
    rc = subprocess.call(cmd)
    return prefix, rc

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    res = list(ex.map(run_one, JOBS))
print("CONCEPTS_DONE:", res)

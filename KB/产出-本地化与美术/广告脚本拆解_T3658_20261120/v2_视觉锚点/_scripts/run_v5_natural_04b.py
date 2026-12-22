import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V5 = os.path.join(BASE, "v5_natural_test")
M01 = os.path.join(V5, "01_v5_自然漏手腕微鳞.png")

PROMPT_04B = (
    "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT same Noah's Ark boarding checkpoint, wide rain-misted dark grey-blue ocean bokeh, weathered oak counter, leather gloves, brass tray, dim red gate switch, and EXACT SAME woman in the EXACT SAME rain-soaked dark slate-charcoal oiled-wool hooded storm coat from the reference image — depicting VISITOR 02 rushing up in panic. "
    "KEEP IDENTICAL: grounded muted cinematic palette, shallow depth-of-field bokeh on the vast stormy ocean, natural rain lighting, modest realistic medieval seafarer coat. Close the wooden Ark cabin hatchway on the far back-left. "
    "NATURAL ACTION & DIFFERENT ORGANIC SIREN CLUE (NO NEON GLOW, NO COSPLAY SWAP!): "
    "- She wears the EXACT SAME practical dark storm coat (NOT swapped outfits!) — her wet sleeves naturally sit down covering her wrists so her hands look 100% ordinary pale human as one hand braces against the left timber post and the other slams a damp parchment pass onto the central brass tray. "
    "- She is wide-eyed with raw, realistic human terror, breathing heavily with parted lips. "
    "- Because she ran in the pouring rain and her wet coat collar has naturally fallen slightly open to one side as she gasps, tucked naturally in the shadow along the side of her pale neck below her ear are TWO SUBTLE, ORGANIC, REALISTICALLY INTEGRATED SLENDER WET GILL SLITS (pale dusky-mauve/flesh-shadowed organic slits, NOT bright red bloody knife cuts!) surrounded by faint, translucent, pearlescent pale grey-silver wet fish scales blending seamlessly into her damp skin under the dim lantern light (NO neon blue glow!). "
    "STRICT: Restrained, grounded film realism matching the reference image. Absolutely NO glowing neon cyan, NO bright red gore, NO text, NO UI, NO watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT_04B,
    "--ref", M01,
    "--out-dir", os.path.join(V5, "04b_candidates"),
    "--prefix", "v5_nat_04b",
]
sys.exit(subprocess.call(cmd))

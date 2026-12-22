import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
OUT = os.path.join(BASE, "v5_natural_test")

PROMPT_01 = (
    "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame matching the EXACT restrained realism, muted atmospheric color palette, shallow depth-of-field bokeh, rain lighting, and authentic weathered texture of the first and second reference images (the mud-stained silver-haired knight in pouring rain and the leather-gloved hands on the wooden counter). "
    "CRITICAL ANTI-AI-POSTER RULES: "
    "- Keep the entire frame NATURAL, RESTRAINED, GROUNDED, and CINEMATIC — NO neon glow, NO fantasy cosplay outfits, NO dramatic lightning bolts, NO sharp busy castles, NO overcrowded miniature boats, NO oversaturated red/blue color clashes. "
    "- Use natural cinematic shallow depth of field (85mm/50mm film lens bokeh) so the rainy sea background softly falls out of focus behind her. "
    "SETTING — REALISTIC WOODEN NOAH'S ARK BOARDING CHECKPOINT IN A RAINSTORM: "
    "- FOREGROUND (bottom third): First-person POV behind a damp weathered dark-timber boarding desk. Two worn dark-brown medieval leather-gloved hands (matching the second reference image) rest naturally on the wet wood. Recessed in the center is a muted tarnished-brass tray holding two worn silver coins and a folded damp parchment pass. On the right sits a simple weathered dark-brass gate-lock lever with a muted dim-red glass indicator lamp (NOT neon bright). "
    "- BACKGROUND (WIDE STORMY SEA + SUBTLE ARK STRUCTURE, SOFT CINEMATIC BOKEH): On the far back-left is the dim weathered timber bulkhead and open boarding hatchway of the wooden Ark glowing softly with a warm iron lantern inside. Stretching widely across the right two-thirds and background is a vast, cold, rain-misted dark grey-blue stormy ocean with heavy rolling swells and thick sea fog (occupying a large expanse of the frame!), with a weathered wet wooden boarding walkway railing extending out into the mist and only one or two faint blurred lantern lights of waiting refugees/boats far out in the rain fog. "
    "HEROINE (CENTER — GROUNDED, NATURAL, MODEST, AUTHENTIC LIKE THE FIRST REFERENCE IMAGE): "
    "- A strikingly beautiful, understated young woman (mid-20s, natural realistic skin texture with rain droplets, tired pleading eyes, wet dark-brown/ash-chestnut hair clinging naturally to her cheeks — grounded cinematic beauty like the knight in reference 1, NOT overly dolled up). "
    "- NATURAL PRACTICAL ATTIRE (NOT cosplay, NOT low-cut corset, NOT bulky blanket): She wears realistic, rain-soaked medieval seafarer/traveler clothing — a fitted, worn dark slate-charcoal oiled-wool hooded storm coat with modest leather lacing and turned-up collar over a simple damp linen shirt, looking completely authentic and natural for a freezing storm at sea. "
    "- SUBTLE, NATURAL, ORGANIC SIREN CLUE ON VISITOR 01 (NO NEON GLOW!!): Her right hand reaches forward placing the coins and parchment into the brass tray. Her wet coat sleeve has naturally pushed back slightly at the wrist, revealing a SUBTLE, ORGANIC patch of pale translucent pearlescent grey-silver fish scales blending naturally into her pale skin along the inner wrist — NOT glowing, NOT bright neon cyan, almost skin-toned with only a faint cold wet mother-of-pearl/fish-skin sheen where the dim lantern light catches the wet texture (just as subtle and natural as rain washing mud off silver armor in reference 1!). "
    "STRICT: Absolutely NO glowing neon cyan, NO sci-fi glow, NO text, NO UI overlays, NO HUD, NO watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT_01,
    "--ref", os.path.join(REFS, "ref_t3658_knight.jpg"),
    "--ref", os.path.join(REFS, "ref_t3658_hands.jpg"),
    "--ref", os.path.join(REFS, "ref_t3712_01_open.jpg"),
    "--out-dir", os.path.join(OUT, "01_candidates"),
    "--prefix", "v5_nat_01",
]
sys.exit(subprocess.call(cmd))

import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V5_01 = os.path.join(BASE, "v5_natural_test", "01_v5_自然漏手腕微鳞.png")
OUT = os.path.join(BASE, "v6_siren_final")

PROMPT_01 = (
    "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly refining the EXACT Noah's Ark boarding checkpoint, wide rain-misted dark grey-blue stormy ocean bokeh, distant glowing rescue ship, left warm-lit Ark doorway with blurred refugees, weathered oak counter, worn leather gloves, tarnished brass tray with silver coins & damp parchment pass, muted red glass gate switch, and the EXACT same realistic young woman from the reference image. "
    "KEEP 100% OF THE NATURAL, GROUNDED FILM REALISM & SHALLOW DEPTH OF FIELD (NO neon glow, NO cosplay cleavage, NO busy lightning castle!). "
    "TWO SPECIFIC UPGRADES: "
    "1) SIREN-HARMONIZED NATURAL ATTIRE (贴近海妖气质的自然深海穿搭): "
    "Replace the plain muddy-brown wool coat with grounded, authentic rain-drenched deep sea-slate / dark abyssal ocean-teal weathered maritime attire — a tailored dark wet sea-teal oiled-canvas & distressed slate-blue leather traveler's coat with subtle wet iridescent sheen, weathered dull-silver shell-shaped clasps, and a damp muted grey-blue linen under-tunic (still completely natural, modest, and realistic for a stormy sea voyage, NOT cosplay — yet its deep ocean-teal/slate-blue color and wet glistening texture visually echo a sea-born Siren seamlessly!). "
    "2) CLEAN, CLEAR SIREN SCALES AT THE CUFF ONLY (袖口处漏鳞片): "
    "As her right hand reaches forward placing the coins and parchment onto the brass tray, her damp deep-teal coat cuff slips back naturally at the wrist, clearly revealing organic, wet, pearlescent sea-silver & muted slate-blue fish scales blending naturally into her pale skin along the wrist right at the cuff edge — clearly readable yet 100% organic, wet, and realistic under the warm amber lantern light (NO artificial neon LED glow). "
    "Her face, eyes, and neck remain 100% natural human and pleading (NO scales or gills on neck or face here — ONLY at the wrist cuff!). "
    "STRICT: Grounded cinematic realism. Absolutely NO text, NO UI, NO HUD, NO watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT_01,
    "--ref", V5_01,
    "--out-dir", os.path.join(OUT, "01_candidates"),
    "--prefix", "v6_01",
]
sys.exit(subprocess.call(cmd))

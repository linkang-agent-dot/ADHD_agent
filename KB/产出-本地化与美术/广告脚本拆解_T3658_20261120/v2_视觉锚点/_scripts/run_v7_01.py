import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V6_01 = os.path.join(BASE, "v6_siren_final", "01_v6_深海穿搭_袖口露鳞.png")
OUT = os.path.join(BASE, "v7_barrier_final")

PROMPT = (
    "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT first reference image (keeping the exact same woman, face, deep ocean-teal shell-button maritime coat, rich natural wet ocean-blue/teal Siren scales peeking out at her right wrist cuff, wide foggy stormy ocean and glowing rescue boat, left warm-lit Ark doorway, weathered oak counter, leather gloves, brass tray with coins & parchment, and muted red gate switch PIXEL-IDENTICAL!). "
    "ADD ONLY ONE CRITICAL ARCHITECTURAL ELEMENT — A REALISTIC MEDIEVAL SHIP QUARANTINE GLASS PARTITION BARRIER (matching the functional barrier layout of the second reference image, translated completely into weathered Noah's Ark dark-fantasy wood & iron!): "
    "- Install a sturdy, weathered dark-oak and riveted-iron ship quarantine window frame stretching across the counter between the viewer and the woman, fitted with a thick, clear, rain-streaked vintage glass barrier pane (with fine raindrops, subtle condensation near the wooden frame corners, and faint warm amber lantern reflections on the glass — keeping the woman's face and the stormy sea behind her completely clear and sharp through the glass!). "
    "- Right along the bottom edge of the glass partition directly above the central brass tray is a realistic riveted-iron pass-through slot opening (just high enough for her hand and wrist to reach underneath the glass barrier to slide the coins and parchment pass into the brass tray, exactly like a real quarantine booth!). "
    "STRICT: Keep the woman, her deep ocean-teal coat, the natural wet blue-green Siren scales at her cuff, the foggy stormy ocean, and all foreground items 100% consistent with reference 1. Restrained grounded film realism, NO neon glow, NO modern steel/aluminum frame, NO text, NO UI, NO watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT,
    "--ref", V6_01,
    "--ref", os.path.join(REFS, "ref_t3712_01_open.jpg"),
    "--out-dir", os.path.join(OUT, "01_candidates"),
    "--prefix", "v7_01",
]
sys.exit(subprocess.call(cmd))

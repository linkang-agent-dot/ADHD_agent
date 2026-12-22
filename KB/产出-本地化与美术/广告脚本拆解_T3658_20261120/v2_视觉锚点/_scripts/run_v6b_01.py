import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V6 = os.path.join(BASE, "v6_siren_final")
REF = os.path.join(V6, "01_candidates", "v6_01_1.png")

PROMPT = (
    "Vertical 9:16 direct subtle edit of the EXACT reference image. "
    "KEEP 99% OF THE IMAGE PIXEL-IDENTICAL: exact same woman's face and wet hair, exact same rain-drenched deep ocean-teal coat with dull-silver shell buttons, exact same foggy stormy ocean and glowing rescue boat, exact same left warm-lit Ark cabin doorway with refugees, exact same weathered oak counter, leather gloves, brass tray with coins and parchment, and muted red gate switch. "
    "MAKE ONLY ONE PRECISE CHANGE — UPGRADE THE WRIST SCALES AT THE CUFF SO THEY LOOK UNMISTAKABLY LIKE REAL SIREN/MERMAID SCALES (NOT DULL GREY SNAKE SKIN, AND NOT ARTIFICIAL NEON LED GLOW): "
    "Recolor and refine the wet fish scales peeking out from her right coat cuff on her wrist/lower forearm into rich, natural, wet iridescent deep-ocean blue-green and sapphire-teal Siren scales (like real wet deep-sea mermaid scales with natural emerald-teal and ocean-blue pearlescent shimmer catching raindrops and warm lantern specular highlights, organically blending into her pale wet skin with realistic ambient shadow — NOT dull grey, and NOT glowing like a neon lamp!). "
    "STRICT: Keep everything else pixel-identical. No scales on face or neck. No text, no UI, no watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT,
    "--ref", REF,
    "--out-dir", os.path.join(V6, "01b_candidates"),
    "--prefix", "v6b_01",
]
sys.exit(subprocess.call(cmd))

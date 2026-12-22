import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
ANCHOR03 = os.path.join(BASE, "03_船内回眸_变身首帧.png")
OUT = os.path.join(BASE, "04_candidates")

PROMPT = (
    "Vertical 9:16 cinematic frame directly editing the EXACT reference image (same wooden Noah's Ark corridor, same wall oil lantern, same riveted oak door with engraved brass 'CREW ONLY' plaque, same wet plank floor, same exact camera angle and framing, same Western realistic dark fantasy CG art style). "
    "KEEP PIXEL-IDENTICAL: the entire corridor background, wooden door, 'CREW ONLY' plaque, wall lantern, wet plum hooded cloak, wet dark auburn hair, and the woman's exact body position and facial bone structure. "
    "ONLY TRANSFORM HER INTO HER SIREN REVEAL STATE (seamless end-frame of her turning into a Siren while looking back at the viewer): "
    "1) FACE & EYES: She looks directly back at the camera with an eerie, cold, predatory faint smirk; her eyes have transformed into luminous pale icy-cyan vertical-slit siren pupils glowing subtly in the dim corridor light. "
    "2) CHEEK & NECK: Wet iridescent deep-sea blue-teal fish scales have emerged from behind her ears and spread visibly across her outer cheek, jawline, and down the side of her neck, with two slender wet dark gill slits visibly parted and glistening along her neck. "
    "3) HAND ON THE DOOR: Her right hand resting against the oak wooden door stays in the exact same area (fingers slightly splayed/clawing against the wood), now transformed into pale sea-tinted Siren skin covered in fine wet shimmering blue-teal scales across the knuckles and wrist, with translucent pale-blue webbing stretched visibly between her elongated slender fingers. "
    "HIGH-APPEAL DARK FANTASY HORROR: Keep her unmistakably the EXACT same strikingly beautiful woman from the reference image seamlessly revealed as a deadly Siren — NOT ugly or grotesque, NOT changing her cloak or corridor or camera framing. "
    "STRICT: Absolutely NO UI overlays, NO HUD, NO extra text beyond the existing 'CREW ONLY' brass plaque, NO watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT,
    "--ref", ANCHOR03,
    "--out-dir", OUT,
    "--prefix", "anchor04_siren_end",
]
sys.exit(subprocess.call(cmd))

import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V5 = os.path.join(BASE, "v5_natural_test")
M01 = os.path.join(V5, "01_v5_自然漏手腕微鳞.png")
DOOR08 = os.path.join(BASE, "08_内舱紧闭门帧.png")

PROMPT_10 = (
    "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic horror CG frame combining the EXACT first-person 'CREW ONLY' wooden cabin doorway and leather-gloved foreground hands of the second reference image with the EXACT woman, face, wet dark hair, and rain-soaked dark slate-charcoal hooded storm coat of the first reference image — depicting the terrifying climax right after the 'CREW ONLY' door swings OPEN! "
    "COMPOSITION & SETTING: First-person POV inside the dim wooden Ark checkpoint office. The heavy riveted dark oak cabin door (with its aged brass 'CREW ONLY' plaque still clearly visible on the swinging open door leaf or doorframe header) has swung WIDE OPEN inward toward us, revealing the dark lantern-lit ship corridor behind it. The viewer's two worn dark-brown leather-gloved hands are raised slightly in defensive shock in the bottom foreground. "
    "THE TERRIFYING DOUBLE-SIREN REVEAL (NATURAL, GROUNDED, CHILLING — NO NEON LED GLOW!!): "
    "Standing side-by-side right inside the open 'CREW ONLY' doorway, stepping into our room together, are TWO IDENTICAL copies of the exact woman from the first reference image (same wet dark hair, same rain-soaked dark charcoal-slate storm coats, exact same face!). "
    "Both women have dropped their terrified human disguise completely and gaze directly into the camera with identical eerie, cold, quiet predatory smiles. "
    "Their Siren traits are NATURAL, ORGANIC, AND VISCERALLY REALISTIC (NOT bright neon cyan glow, NOT Halloween paint): "
    "- Pale cold silver-slate translucent wet fish scales organically creeping across their cheekbones, jawlines, and necks, catching the dim flickering amber wall lantern light with a cold wet mother-of-pearl sheen; "
    "- Slender organic wet gill slits visibly parted along their necks; "
    "- Eyes narrowed into chilling pale-silver/icy-grey vertical-slit Siren pupils catching the dim lantern glint; "
    "- One of their hands resting on the open wooden door edge is pale sea-tinted with fine organic wet grey-silver scales and translucent dark-veined webbing stretched between elongated slender fingers. "
    "STRICT: Grounded, restrained film-horror realism matching reference 1 and T3658 — deeply unsettling and believable. Absolutely NO glowing neon cyan, NO text beyond 'CREW ONLY', NO UI overlays, NO HUD, NO watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT_10,
    "--ref", M01,
    "--ref", DOOR08,
    "--out-dir", os.path.join(V5, "10_candidates"),
    "--prefix", "v5_nat_10_crew_open",
]
sys.exit(subprocess.call(cmd))

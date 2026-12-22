import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
REF_B1 = os.path.join(BASE, "v3_ark_candidates", "ark_v3_crimson_1.png")
OUT = os.path.join(BASE, "v3_final_frames", "01_candidates")

PROMPT = (
    "Vertical 9:16 sleek 3D dark-fantasy game CG frame refining the EXACT woman, face, hair, deep crimson-burgundy hooded cloak, antique-gold spiral clasp, worn leather gloves, brass tray with three silver coins and damp parchment pass, red glass gate switch, and art style of the reference image, with TWO SPECIFIC UPGRADES: "
    "UPGRADE 1 — WRAPPED TIGHTLY TO HIDE HER BODY (MUD-ARMOR CLUE CONCEPT): "
    "Keep her exact breathtakingly gorgeous dark-haired face and wet wavy dark-chestnut hair from the reference image, but wrap her upper body, shoulders, and neck MUCH MORE TIGHTLY AND MODESTLY — her heavy rain-drenched deep crimson-burgundy cloak and high layered dark wet collar/scarf are pulled snugly all the way up around her throat and collarbone, fully covering her chest and neck as if desperately trying to conceal her inhuman body. "
    "However, as she reaches her right hand forward to slide the coins and parchment onto the brass tray, her tight wet cuff slips back an inch, CLEARLY EXPOSING a vivid, unmistakable patch of wet iridescent glowing cyan-blue Siren fish scales on her pale wrist and lower forearm (the ONE trait she failed to cover!). Her face and eyes remain 100% human and pleading. "
    "UPGRADE 2 — MUCH WIDER STORMY OCEAN EXPANSE IN THE BACKGROUND: "
    "Pull back and open up the view outside the Ark boarding window so the dark, churning, rain-lashed FLOOD OCEAN occupies a much larger portion of the frame (roughly the entire right half and wide mid-background!). "
    "Keep the Ark's warm-lit timber cabin boarding entrance doorway narrower on the far back-left (~20% width, with warm lantern light and crates inside). "
    "Running diagonally along the ship's side into the dark sea is a narrower wet wooden boarding gangplank lined with storm lanterns and a short line of blurred hooded refugees waiting to board, surrounded by MASSIVE EXPANSIVE CHURNING BLACK OCEAN WAVES, sea spray, small rocking rescue boats with lanterns on the water, and distant half-submerged ruined city spires far across the vast dark sea under storm clouds. "
    "STRICT: Keep the exact sleek 3D dark-fantasy game CG style of the reference image. Absolutely NO text, NO letters, NO UI overlays, NO HUD, NO watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT,
    "--ref", REF_B1,
    "--out-dir", OUT,
    "--prefix", "v3_b1_01",
]
sys.exit(subprocess.call(cmd))

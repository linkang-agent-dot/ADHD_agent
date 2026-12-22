import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V3_01 = os.path.join(BASE, "v3_final_frames", "01_B1_开场裹严漏手腕鳞.png")
B1_ORIG = os.path.join(BASE, "v3_ark_candidates", "ark_v3_crimson_1.png")
OUT = os.path.join(BASE, "v4_fitted_frames")

PROMPT_01 = (
    "Vertical 9:16 sleek 3D dark-fantasy game CG frame keeping the EXACT wide stormy Noah's Ark flood-ocean background, narrow lantern-lit wooden boarding gangplank with refugees, three rocking rescue boats, lightning clouds, left warm-lit Ark cabin entrance, rough oak counter, worn dark-brown leather gloves, brass tray with three silver coins and damp parchment pass, and glowing red glass switch from the first reference image. "
    "KEEP THE EXACT SAME gorgeous dark-haired woman's face and wet wavy hair from both reference images, BUT REPLACE THE BULKY WRAPPED CLOAK WITH SLEEK, FITTED HUMAN TRAVELER ATTIRE DESIGNED TO BLEND IN NATURALLY (NOT bundled up in thick heavy cloth!): "
    "FITTED DISGUISE OUTFIT (VISITOR 01): "
    "- She wears a sleek, fitted medieval dark-fantasy harbor traveler's outfit: a tailored structured dark-leather and deep-crimson laced corset bodice over a damp fitted cream blouse, with a neat open deep-crimson shoulder capelet draped naturally back over her shoulders (fastened with the ornate gold spiral brooch) — showing a natural, attractive, high-appeal dark-fantasy game heroine silhouette like a normal human traveler trying to blend in! "
    "- Around her neck she wears a stylish fitted wide dark-velvet & leather medieval choker/high collar band that NATURALLY conceals her neck completely (looks like chic human fashion, NOT suspiciously bundled up). "
    "- EXPOSED SIREN CLUE ON WRIST: Her right forearm reaches forward sliding the coins and parchment onto the brass tray; her fitted damp linen sleeve cuff is pushed slightly back, CLEARLY EXPOSING a vivid, unmistakable patch of wet iridescent glowing cyan-blue Siren fish scales along her pale inner wrist and lower forearm! "
    "- Her face and eyes remain 100% breathtakingly human and pleading. "
    "STRICT: Sleek 3D dark-fantasy game CG style. Absolutely NO text, NO UI, NO HUD, NO watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT_01,
    "--ref", V3_01,
    "--ref", B1_ORIG,
    "--out-dir", os.path.join(OUT, "01_candidates"),
    "--prefix", "v4_01",
]
sys.exit(subprocess.call(cmd))

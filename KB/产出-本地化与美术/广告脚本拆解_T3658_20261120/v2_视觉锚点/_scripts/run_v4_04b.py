import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V4 = os.path.join(BASE, "v4_fitted_frames")
M01 = os.path.join(V4, "01_v4_贴身伪装_漏手腕鳞.png")

PROMPT_04B = (
    "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the EXACT same Noah's Ark boarding checkpoint, wide stormy flood ocean, and EXACT SAME gorgeous dark-haired woman in the exact same sleek fitted dark-leather & deep-crimson corset outfit and open crimson shoulder capelet from the reference image — depicting VISITOR 02 (identical woman wearing the SAME human outfit with a DIFFERENT disguise detail, leaking a DIFFERENT Siren trait!). "
    "KEEP IDENTICAL: oak counter, viewer's worn leather gloves tensed on counter, brass tray, glowing RED right switch, overhead oil lantern, wide churning black ocean with rescue boats and distant flooded city ruins. The far back-left Ark cabin wooden door is now SHUT CLOSED. "
    "VISITOR 02 — SAME FITTED OUTFIT, DIFFERENT DISGUISE DETAIL & NEW EXPOSED CLUE: "
    "- She rushes frantically to the wooden window in sheer human TERROR and panic — one hand gripping the left wooden window post, her other hand slamming a damp aged parchment pass onto the central brass tray, mouth open gasping for breath, eyes wide with genuine fear. "
    "- WRISTS NATURALLY CONCEALED: Unlike Visitor 01, she wears sleek fitted dark-brown leather buckled wrist bracers / long fitted cuffs covering BOTH of her wrists and forearms cleanly (looks like normal adventurer gear; ZERO scales visible on her hands/wrists!). "
    "- EXPOSED SIREN CLUE ON NECK & COLLARBONE: Unlike Visitor 01, she is NOT wearing the wide neck choker (or the dark choker has snapped loose and hangs crookedly) — CLEARLY EXPOSING a distinct patch of glistening iridescent glowing cyan-blue Siren fish scales and two slender wet dark-red gill slits visibly parted along the side of her pale neck and collarbone as she gasps! "
    "- Face and eyes remain 100% terrified human right now. "
    "STRICT: Sleek 3D dark-fantasy game CG style matching the reference image. No text, no UI, no HUD, no watermark."
)

cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT_04B,
    "--ref", M01,
    "--out-dir", os.path.join(V4, "04b_candidates"),
    "--prefix", "v4_04b",
]
sys.exit(subprocess.call(cmd))

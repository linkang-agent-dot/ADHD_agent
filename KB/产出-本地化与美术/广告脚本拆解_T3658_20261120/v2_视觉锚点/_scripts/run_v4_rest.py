import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V4 = os.path.join(BASE, "v4_fitted_frames")
M01 = os.path.join(V4, "01_v4_贴身伪装_漏手腕鳞.png")
M02 = os.path.join(V4, "02_v4_旅人凭证比对.png")
M03 = os.path.join(V4, "03_v4_船内回眸首帧.png")

TASKS = {
    "02": {
        "refs": [M01, os.path.join(REFS, "ref_t3712_02_id.jpg")],
        "prefix": "v4_02",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the EXACT same Noah's Ark boarding checkpoint, wide stormy flood ocean, and EXACT SAME gorgeous dark-haired woman in the sleek fitted dark-leather & crimson laced corset, damp cream blouse, open crimson shoulder capelet with gold spiral brooch, and fitted dark-crimson velvet neck choker from the first reference image. "
            "She stands calmly facing forward outside the window looking steadily at the viewer, 100% human face. "
            "Follow the foreground hand-and-card composition of the second reference image: the viewer's two worn dark-brown leather-gloved hands are raised in the lower foreground holding up a palm-sized horizontal aged-parchment traveler's boarding pass right below her face (central brass tray below holds only the three silver coins). "
            "THE PARCHMENT PASS: left side shows a hand-drawn sepia ink portrait matching THIS EXACT dark-haired woman's face; upper-right reads 'ELARA' in neat dark-brown calligraphy; lower-right has an embossed dark-crimson wax seal shaped like a notched conch shell. "
            "STRICT: No other text, no UI, no HUD, no watermark."
        ),
    },
    "03": {
        "refs": [M01, os.path.join(REFS, "ref_t3712_06_back.jpg")],
        "prefix": "v4_03",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame featuring the EXACT same gorgeous dark-haired woman in the sleek fitted crimson shoulder capelet with gold spiral brooch, dark-leather & crimson corset bodice, damp cream sleeves, and dark-crimson velvet neck choker from the first reference image. "
            "Follow the elevated corridor framing of the second reference image inside the dim damp wooden interior corridor of the giant Noah's Ark ship: wet dark oak plank floor, flickering amber wall oil lantern, wooden barrels in the back-left, heavy riveted dark oak cabin door ahead with an aged brass nameplate clearly engraved 'CREW ONLY'. "
            "She stands directly in front of the closed wooden door with her right hand resting on the oak door, beginning to turn her head back over her shoulder toward the elevated camera. "
            "START STATE: Still 100% HUMAN here (normal human eyes, smooth pale skin on face and hand, no visible scales or gills yet), expression eerily calm and cold. "
            "STRICT: Full-bleed dark wooden corridor frame, NO UI overlays, NO HUD, NO extra text beyond 'CREW ONLY', NO watermark."
        ),
    },
    "05": {
        "refs": [M01],
        "prefix": "v4_05",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the EXACT same Noah's Ark boarding checkpoint, wide stormy flood ocean, and sleek fitted dark-leather & crimson corset heroine from the reference image — depicting the chilling DOUBLE-SIREN FAILURE REVEAL right after the gate is unlocked! "
            "KEEP IDENTICAL: oak counter, viewer's worn dark-brown leather-gloved hands tensed on counter, central brass tray with coins and damp parchment, wide churning black ocean with rescue boats, lightning clouds, and flooded city ruins. "
            "KEY CHANGE 1: The right-side brass gate switch glass dome now glows eerie bright GREEN (unlocked!). "
            "KEY CHANGE 2 (CENTER — SIREN 2 REVEAL): The EXACT same gorgeous dark-haired woman in the fitted crimson corset & open shoulder capelet leans closer over the counter, fear completely gone, replaced by an eerie, cold, predatory smirk. Her eyes glow with luminous icy-cyan vertical-slit Siren pupils; shimmering wet iridescent cyan-blue fish scales spread visibly across her cheekbones, jawline, and neck with parted dark-red wet gill slits; her hand reaching onto the brass tray is pale sea-tinted with bright wet cyan-blue scales and translucent webbing between elongated clawed fingers. "
            "KEY CHANGE 3 (FAR BACK-LEFT CABIN DOORWAY — SIREN 1 EMERGES): From behind the open warm-lit wooden Ark cabin doorway on the back-left, an IDENTICAL second woman (exact same dark-haired face, fitted crimson capelet & corset, gold spiral clasp) leans half out from the doorway shadow, ALSO showing glowing icy-cyan vertical-slit Siren eyes, shimmering cyan scales along her cheek and neck, a scaled webbed hand gripping the wooden doorframe, and the exact same chilling smile directly at the viewer — revealing BOTH identical women are Sirens! "
            "HIGH-APPEAL 3D DARK FANTASY GAME CG: Keep both women breathtakingly alluring yet deeply unsettling and inhuman. "
            "STRICT: Absolutely NO text, NO UI, NO HUD, NO watermark."
        ),
    },
    "02b": {
        "refs": [M02],
        "prefix": "v4_02b",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the reference image. "
            "KEEP PIXEL-IDENTICAL: the entire foreground — the viewer's worn leather-gloved hands holding up the EXACT SAME aged parchment pass (same hand-drawn sepia portrait, exact word 'ELARA', exact crimson notched conch wax seal completely unchanged!), the oak counter, brass tray with three coins, glowing red right switch, and vast stormy flood ocean. "
            "MAKE ONLY THESE CHANGES: "
            "1) The far back-left Ark cabin wooden door is now SHUT CLOSED. "
            "2) Behind the held parchment pass, change the EXACT same dark-haired woman (same sleek fitted crimson corset & open shoulder capelet) into VISITOR 02 in sheer DESPERATE PANIC — eyes wide with human fear, mouth open urgently shouting a warning, both hands gripping the wooden window posts, with sleek fitted dark-brown leather wrist bracers covering BOTH wrists completely (ZERO scales on wrists!). "
            "3) DIFFERENT LEAKED SIREN CLUE ON NECK: Her dark neck choker is missing/unfastened, CLEARLY EXPOSING shimmering glowing cyan-blue fish scales and two slender wet dark-red gill slits on the side of her pale neck and collarbone! "
            "STRICT: Keep the parchment pass ('ELARA' + portrait + crimson conch seal) 100% identical and legible. No extra text, no UI, no HUD, no watermark."
        ),
    },
    "04": {
        "refs": [M03],
        "prefix": "v4_04",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the EXACT reference image (keeping corridor, wet planks, wall lantern, riveted oak door, brass 'CREW ONLY' plaque, fitted crimson capelet/corset, dark wet hair, and framing PIXEL-IDENTICAL!). "
            "ONLY TRANSFORM THE WOMAN INTO HER FULL SIREN REVEAL STATE: "
            "1) EYES & EXPRESSION: She gazes directly back at the camera with a chilling cold predatory smirk; eyes transformed into luminous icy-cyan vertical-slit Siren pupils. "
            "2) CHEEK & NECK: Shimmering wet iridescent cyan-blue fish scales erupt from behind her ears across her outer cheek, jawline, and down her neck, with two clear wet dark-red gill slits parted along her neck. "
            "3) HAND ON DOOR: Her right hand resting against the oak door (exact same position, fingers splayed slightly) turns pale sea-tinted with bright shimmering wet cyan-blue scales across the back of the hand and wrist, with translucent pale-blue webbing stretched clearly between elongated slender fingers. "
            "STRICT: Keep her unmistakably the exact same gorgeous woman in the same outfit and corridor. NO UI overlays, NO HUD, NO extra text beyond 'CREW ONLY', NO watermark."
        ),
    },
}

k = sys.argv[1]
t = TASKS[k]
cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "1",
    "--aspect", "9:16",
    "--prompt", t["prompt"],
    "--out-dir", os.path.join(V4, f"{k}_candidates"),
    "--prefix", t["prefix"],
]
for r in t["refs"]:
    cmd += ["--ref", r]
sys.exit(subprocess.call(cmd))

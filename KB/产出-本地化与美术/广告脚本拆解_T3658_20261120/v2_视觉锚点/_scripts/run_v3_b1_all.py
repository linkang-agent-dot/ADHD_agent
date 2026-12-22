import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V3 = os.path.join(BASE, "v3_final_frames")
M01 = os.path.join(V3, "01_B1_开场裹严漏手腕鳞.png")
M02 = os.path.join(V3, "02_B1_旅人凭证比对.png")
M03 = os.path.join(V3, "03_B1_船内回眸首帧.png")

TASKS = {
    "02": {
        "refs": [M01, os.path.join(REFS, "ref_t3712_02_id.jpg")],
        "prefix": "v3_b1_02",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame editing the EXACT same Noah's Ark boarding checkpoint scene, expanded stormy flood ocean, narrow boarding gangplank with refugees, left warm-lit cabin doorway, overhead lantern, weathered oak counter, brass tray (now holding only the three silver coins), and right-side glowing red glass gate switch from the first reference image. "
            "Keep the EXACT same woman (B1 dark wet wavy hair, deep crimson-burgundy cloak wrapped tightly up around her neck and shoulders with ornate gold spiral clasp), now standing still and calmly facing forward outside the window, looking steadily at the viewer, 100% human face. "
            "Follow the exact foreground hand-and-card composition of the second reference image: the viewer's two worn dark-brown leather-gloved hands are raised in the lower foreground holding up a palm-sized horizontal aged-parchment traveler's boarding pass right below her face. "
            "THE PARCHMENT PASS (medieval tavern/ark style, worn damp edges, NOT plastic): left side shows a hand-drawn sepia ink portrait matching THIS EXACT dark-haired woman's face; upper-right has neat dark-brown calligraphic ink reading 'ELARA'; lower-right has a distinct embossed dark-crimson wax seal shaped like a notched conch shell. "
            "STRICT: No other text, no UI overlays, no HUD, no watermark."
        ),
    },
    "03b": {
        "refs": [M01],
        "prefix": "v3_b1_03b",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the EXACT same Noah's Ark boarding checkpoint scene and wide stormy flood ocean from the reference image. "
            "KEEP PIXEL-IDENTICAL: rough oak counter, viewer's two worn leather-gloved hands resting on the counter, central brass tray, overhead warm oil lantern, vast churning dark flood ocean, rescue boats, distant flooded city spires, and the wooden gangplank with blurred waiting silhouettes. "
            "MAKE ONLY THESE 4 CHANGES: "
            "1) REMOVE the woman completely — the checkpoint window immediately in front of us is EMPTY. "
            "2) The wooden Ark cabin entrance door on the far back-left is now SHUT CLOSED (warm lantern light seeping through its plank cracks). "
            "3) The central brass tray is now EMPTY (only wet brass with raindrops, coins and parchment gone). "
            "4) The vintage brass gate switch glass dome on the right now glows bright GREEN instead of red. "
            "STRICT: No foreground person, no text, no UI, no HUD, no watermark."
        ),
    },
    "04b": {
        "refs": [M01],
        "prefix": "v3_b1_04b",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the EXACT same Noah's Ark boarding checkpoint, vast stormy dark flood ocean, and EXACT SAME dark-haired woman from the reference image — depicting VISITOR 02 (an identical woman who has wrapped herself in a DIFFERENT way, leaking a DIFFERENT Siren trait!). "
            "KEEP IDENTICAL: oak counter, viewer's worn leather gloves tensed on counter, brass tray, glowing RED right switch, overhead oil lantern, wide stormy black ocean with rescue boats and distant flooded ruins. The far back-left wooden Ark cabin door is now SHUT CLOSED. "
            "VISITOR 02 — DIFFERENT WRAPPING & DIFFERENT EXPOSED SIREN CLUE (CRITICAL!): "
            "She has the EXACT SAME face, wet dark wavy hair, and deep crimson-burgundy cloak as Visitor 01, rushing up to the window in sheer TERROR and panic — one hand gripping the left wooden window post, her other hand slamming a damp parchment pass onto the central brass tray, mouth open gasping for breath, eyes wide with human fear. "
            "DIFFERENT WRAPPING: Unlike Visitor 01, her long dark sleeves and heavy wet cloth wraps are pulled ALL THE WAY DOWN tightly covering BOTH of her wrists and forearms completely (ZERO scales visible on her wrists/hands — hands look 100% pale human!). "
            "NEW LEAKED SIREN CLUE ON NECK/COLLARBONE: Because she is running and gasping in panic, her hood has slipped back and her cloak's wrap around her neck/collar has come loose on one side — CLEARLY EXPOSING a distinct patch of glistening, iridescent glowing cyan-blue Siren fish scales and two slender wet dark-red gill slits visibly parted along the side of her pale neck and collarbone! "
            "Her eyes and face still look 100% terrified human right now — only the unmistakable glowing cyan-blue scales and wet gill slits leaking from her loosened collar on her neck! "
            "STRICT: No text, no UI overlays, no HUD, no watermark."
        ),
    },
    "03": {
        "refs": [M01, os.path.join(REFS, "ref_t3712_06_back.jpg")],
        "prefix": "v3_b1_03",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame in the EXACT same art style and featuring the EXACT same dark-haired woman in the tightly-wrapped deep crimson-burgundy hooded cloak with ornate gold spiral clasp from the first reference image. "
            "Follow the elevated surveillance-like corridor framing of the second reference image inside the dim damp wooden interior corridor of the giant Noah's Ark ship: dark wet oak plank floor, flickering amber wall oil lantern, wooden supply barrels in the background, heavy riveted dark oak cabin door directly ahead with an aged brass nameplate clearly engraved 'CREW ONLY'. "
            "Standing directly in front of the closed wooden door is the EXACT same dark-haired woman from the first reference image, her right hand resting on the oak door, beginning to turn her head back over her shoulder toward the elevated camera. "
            "START STATE: She is still 100% HUMAN here (normal eyes, smooth pale human skin on face and hand, no visible scales or gills yet), her expression turning eerily cold and calm. "
            "STRICT: Full-bleed dark wooden ship corridor frame, NO UI overlays, NO HUD, NO extra text beyond 'CREW ONLY', NO watermark."
        ),
    },
    "05": {
        "refs": [M01],
        "prefix": "v3_b1_05",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the EXACT same Noah's Ark boarding checkpoint and vast stormy flood ocean from the reference image, depicting the chilling DOUBLE-SIREN FAILURE REVEAL right after the gate is unlocked! "
            "KEEP IDENTICAL: oak counter, viewer's worn dark-brown leather-gloved hands tensed on the counter, central brass tray with coins and damp parchment, overhead warm oil lantern flickering dimly, wide churning dark flood ocean, rescue boats, and flooded city ruins. "
            "KEY CHANGE 1: The right-side brass gate switch glass dome now glows eerie bright GREEN (unlocked!). "
            "KEY CHANGE 2 (CENTER — SIREN 2 REVEAL): The EXACT same gorgeous dark-haired woman in the deep crimson cloak leans closer to the open window, fear completely gone, replaced by an eerie, cold, predatory smirk. Her eyes glow with luminous icy-cyan vertical-slit Siren pupils; shimmering wet iridescent cyan-blue fish scales spread visibly across her outer cheekbones, jawline, and neck with parted dark-red wet gill slits; her hand reaching onto the brass tray is pale sea-tinted with bright wet cyan-blue scales and translucent webbing between elongated clawed fingers. "
            "KEY CHANGE 3 (FAR BACK-LEFT CABIN DOORWAY — SIREN 1 EMERGES): From behind the open warm-lit wooden Ark cabin doorway on the back-left, an IDENTICAL second woman (exact same dark-haired face, crimson cloak, gold spiral clasp) leans half out from the doorway shadow, ALSO showing glowing icy-cyan vertical-slit Siren eyes, shimmering cyan scales along her cheek and neck, a scaled webbed hand gripping the wooden doorframe, and the exact same chilling smile directly at the viewer — revealing BOTH identical women are Sirens! "
            "HIGH-APPEAL DARK FANTASY 3D GAME CG: Keep both women unmistakably gorgeous yet deeply unsettling and inhuman. "
            "STRICT: Absolutely NO text, NO UI panels, NO HUD, NO watermark."
        ),
    },
    "02b": {
        "refs": [M02],
        "prefix": "v3_b1_02b",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the reference image. "
            "KEEP PIXEL-IDENTICAL: the entire foreground — the viewer's worn leather-gloved hands holding up the EXACT SAME aged parchment pass (same hand-drawn sepia portrait, exact word 'ELARA', exact crimson notched conch wax seal completely unchanged!), the oak counter, brass tray with three coins, glowing red right switch, overhead lantern, and vast stormy flood ocean. "
            "MAKE ONLY THESE CHANGES: "
            "1) The far back-left Ark cabin wooden door is now SHUT CLOSED. "
            "2) Behind the held parchment pass, change the EXACT same dark-haired woman into VISITOR 02 in sheer DESPERATE PANIC — eyes wide with human fear, mouth open urgently shouting a warning, both hands (wrists tightly wrapped/covered in dark sleeves with ZERO scales on wrists) gripping the wooden window posts. "
            "3) DIFFERENT LEAKED SIREN CLUE: Her crimson cloak collar is loosened/pulled aside on one side as she gasps, CLEARLY EXPOSING shimmering glowing cyan-blue fish scales and two slender wet gill slits on the side of her pale neck and collarbone! "
            "STRICT: Keep the parchment pass ('ELARA' + portrait + crimson conch seal) 100% identical and legible. No extra text, no UI, no HUD, no watermark."
        ),
    },
    "04": {
        "refs": [M03],
        "prefix": "v3_b1_04",
        "prompt": (
            "Vertical 9:16 sleek 3D dark-fantasy game CG frame directly editing the EXACT reference image (keeping the corridor, wet plank floor, wall lantern, riveted oak door, brass 'CREW ONLY' plaque, crimson hooded cloak, dark wet hair, and camera framing PIXEL-IDENTICAL!). "
            "ONLY TRANSFORM THE WOMAN INTO HER FULL SIREN REVEAL STATE: "
            "1) EYES & EXPRESSION: She turns her gaze fully toward the camera with a chilling cold predatory smirk; her eyes have transformed into luminous pale icy-cyan vertical-slit Siren pupils glowing in the dim corridor. "
            "2) CHEEK & NECK: Shimmering wet iridescent cyan-blue fish scales have erupted from behind her ears across her outer cheek, jawline, and down her neck, with two clear wet dark-red gill slits parted along her neck. "
            "3) HAND ON DOOR: Her right hand resting against the oak door (kept in the exact same position, fingers splayed slightly against the wood) is now pale sea-tinted with bright shimmering wet cyan-blue scales across the back of the hand and wrist, with translucent pale-blue webbing stretched clearly between elongated slender fingers. "
            "STRICT: Keep her unmistakably the same gorgeous woman in the same crimson cloak and exact same corridor. NO UI overlays, NO HUD, NO extra text beyond 'CREW ONLY', NO watermark."
        ),
    },
}

k = sys.argv[1]
t = TASKS[k]
out_dir = os.path.join(V3, f"{k}_candidates")
cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "1",
    "--aspect", "9:16",
    "--prompt", t["prompt"],
    "--out-dir", out_dir,
    "--prefix", t["prefix"],
]
for r in t["refs"]:
    cmd += ["--ref", r]
sys.exit(subprocess.call(cmd))

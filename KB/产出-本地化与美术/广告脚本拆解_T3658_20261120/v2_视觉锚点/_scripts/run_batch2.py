import subprocess, sys, os, shutil

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
MASTER01 = os.path.join(BASE, "01_检疫口首帧_女主定妆.png")

if not os.path.exists(MASTER01):
    shutil.copy2(os.path.join(BASE, "01_candidates", "anchor01_gpt_1.png"), MASTER01)

TASKS = {
    "02": {
        "out": os.path.join(BASE, "02_candidates"),
        "prefix": "anchor02_pass",
        "refs": [MASTER01, os.path.join(REFS, "ref_t3712_02_id.jpg")],
        "prompt": (
            "Vertical 9:16 cinematic frame in the EXACT same Western realistic dark fantasy CG art style, lighting, and wooden Noah's Ark boarding checkpoint scene as the first reference image. "
            "Keep the exact same wooden checkpoint frame, overhead glowing warm oil lantern, left warm-lit wooden tavern cabin doorway, stormy dark ocean with submerged Gothic clocktower in the rain behind her, weathered oak counter, recessed brass tray (now holding only the three silver coins), and right-side glowing red glass brass gate switch. "
            "Keep the EXACT same young woman from the first reference image (same face, wet dark auburn-chestnut hair, deep plum rain-soaked hooded cloak, ornate bronze spiral clasp, laced bodice), now standing still and calmly facing forward outside the window, her hands down out of frame, looking steadily at the viewer. "
            "Follow the exact foreground hand-and-card composition of the second reference image: the viewer's two dark-brown worn medieval leather-gloved hands are raised in the lower foreground, holding up a palm-sized horizontal aged-parchment traveler's boarding pass right below the woman's face so both the pass and her face are clearly visible together. "
            "THE AGED PARCHMENT PASS (medieval tavern style, slightly damp worn edges, NOT modern plastic): on the left side of the parchment is a detailed hand-drawn sepia ink portrait matching the exact woman's face and hair; on the upper-right is neat dark-brown calligraphic ink writing reading 'ELARA'; on the lower-right is a distinctive embossed dark-crimson wax seal shaped like a notched conch shell. "
            "STRICT: No other text, no UI overlays, no buttons, no HUD, no barcodes, no modern numbers, no plastic card, no watermark."
        ),
    },
    "03": {
        "out": os.path.join(BASE, "03_candidates"),
        "prefix": "anchor03_inside_start",
        "refs": [MASTER01, os.path.join(REFS, "ref_t3712_06_back.jpg")],
        "prompt": (
            "Vertical 9:16 cinematic frame in the EXACT same Western realistic dark fantasy CG art style and rain-slicked material rendering as the first reference image. "
            "Follow the slightly elevated surveillance-like corridor framing of the second reference image, translated completely into the dim wooden interior corridor of a medieval post-apocalyptic Noah's Ark tavern ship. "
            "SCENE: A narrow damp dark-oak timber corridor lit by a single dim flickering amber oil lantern mounted on the wooden wall; wet dark wood planks on the floor, iron-banded timber ribs along the walls. Directly ahead is a heavy iron-riveted oak cabin door with an aged brass handle and a weathered dark-bronze nameplate screwed above the door engraved with the words 'CREW ONLY'. "
            "SUBJECT: Standing right in front of the closed wooden door is the EXACT same woman from the first reference image (exact same face, wet dark auburn-chestnut hair, rain-drenched deep plum hooded cloak with the hood slightly down around her shoulders, weathered bronze spiral clasp at her throat, dark laced bodice). Her body faces the wooden door with her left hand resting against the oak door, while she begins turning her head halfway back over her right shoulder toward the elevated camera. "
            "EXPRESSION & STATE: She is still 100% HUMAN in this start frame — normal human eyes, smooth wet pale human skin, NO scales, NO gills, NO webbed fingers yet — only an eerily calm, cold, faintly knowing gaze directed back toward the viewer. "
            "STRICT: Full-bleed dark wooden ship corridor frame. Absolutely NO UI overlays, NO timestamps, NO security camera HUD, NO counter or foreground hands, NO yellow raincoat, NO modern elements, NO watermark."
        ),
    },
    "05": {
        "out": os.path.join(BASE, "05_candidates"),
        "prefix": "anchor05_double_siren",
        "refs": [MASTER01],
        "prompt": (
            "Vertical 9:16 cinematic frame editing the EXACT same wooden Noah's Ark boarding checkpoint scene and Western realistic dark fantasy CG art style from the reference image, capturing the terrifying climax failure reveal right after the gate is unlocked. "
            "KEEP IDENTICAL: The rough weathered oak counter, viewer's two dark-brown worn leather-gloved hands tensed on the counter, central hammered-brass tray, overhead warm oil lantern flickering dimly, pouring rain, and stormy ocean with submerged Gothic clocktower in the back-right. "
            "KEY CHANGE 1 (UNLOCKED): The vintage brass gate switch glass dome on the right side of the counter now glows eerie GREEN instead of red. "
            "KEY CHANGE 2 (CENTER WOMAN — SIREN 2 REVEAL): The EXACT same young woman from the reference image (same face structure, wet dark auburn-chestnut hair, deep plum wet cloak with bronze spiral clasp) leans forward closer to the open wooden window, her tears and fear completely vanished, replaced by a chilling, cold, predatory faint smirk. Her eyes have transformed into luminous pale icy-cyan vertical-slit siren pupils; iridescent wet deep-sea blue-teal fish scales creep from behind her ears down her jawline and neck, with two slender wet gill slits visibly parted on her neck; her pale fingers gripping the wooden sill show wet scales and faint translucent webbing between the fingers. "
            "KEY CHANGE 3 (BACK-LEFT DOORWAY — SIREN 1 EMERGES): Inside the open warm-lit wooden cabin doorway on the back-left, an IDENTICAL second woman (the exact same face, wet auburn hair, deep plum cloak and bronze clasp) leans half out from the shadowed tavern interior behind her, ALSO showing luminous pale-cyan vertical-slit siren eyes, shimmering neck scales, and the exact same chilling smile directly at the viewer — revealing BOTH identical women are Sirens. "
            "STRICT: High-appeal dark-fantasy horror CG, NOT ugly grotesque monster, keep her strikingly beautiful yet deeply unsettling and inhuman. Absolutely NO text, NO UI panels, NO HUD, NO buttons, NO watermark."
        ),
    },
}

k = sys.argv[1]
t = TASKS[k]
cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", t["prompt"],
    "--out-dir", t["out"],
    "--prefix", t["prefix"],
]
for r in t["refs"]:
    cmd += ["--ref", r]
sys.exit(subprocess.call(cmd))

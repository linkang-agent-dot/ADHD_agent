import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
A01 = os.path.join(BASE, "01_检疫口首帧_女主定妆.png")
A02 = os.path.join(BASE, "02_旅人凭证比对帧.png")
A03 = os.path.join(BASE, "03_船内回眸_变身首帧.png")

TASKS = {
    "03b": {
        "out": os.path.join(BASE, "support_candidates"),
        "prefix": "s03b_empty_green",
        "refs": [A01],
        "prompt": (
            "Vertical 9:16 cinematic frame directly editing the EXACT same wooden Noah's Ark boarding checkpoint scene and Western realistic dark fantasy CG art style from the reference image. "
            "KEEP PIXEL-IDENTICAL: the rough weathered oak counter, viewer's two worn dark-brown leather-gloved hands resting on the counter, central hammered-brass tray, overhead glowing warm oil lantern, pouring rain, and stormy dark ocean with the submerged ruined Gothic clocktower in the back-right. "
            "MAKE ONLY THESE 4 CHANGES: "
            "1) REMOVE the woman completely — the checkpoint window outside is now completely EMPTY, showing only heavy pouring rain over the dark churning ocean and distant clocktower. "
            "2) The wooden ark cabin entrance door on the back-left is now SHUT CLOSED, with warm golden tavern lantern light faintly seeping through the cracks around the closed wooden planks. "
            "3) The central recessed brass tray is now EMPTY (only wet dark brass with rain droplets, coins and parchment gone). "
            "4) The vintage brass gate switch glass dome on the right side of the counter now glows bright GREEN instead of red. "
            "STRICT: Absolutely NO people, NO text, NO UI panels, NO HUD, NO watermark."
        ),
    },
    "04b": {
        "out": os.path.join(BASE, "support_candidates"),
        "prefix": "s04b_woman2_panic",
        "refs": [A01],
        "prompt": (
            "Vertical 9:16 cinematic frame directly editing the EXACT same wooden Noah's Ark boarding checkpoint scene, same exact woman, and Western realistic dark fantasy CG art style from the reference image. "
            "KEEP PIXEL-IDENTICAL: the rough weathered oak counter, viewer's two worn dark-brown leather-gloved hands tensed on the counter, central hammered-brass tray, overhead warm oil lantern, right-side brass switch glowing RED, pouring rain, and stormy dark ocean with submerged ruined Gothic clocktower in the back-right. "
            "MAKE THESE SPECIFIC CHANGES: "
            "1) The wooden ark cabin doorway on the back-left is now CLOSED SHUT (warm light seeping around the closed wood planks). "
            "2) The EXACT same young woman from the reference image (identical face, wet dark auburn-chestnut hair, deep plum rain-drenched hooded cloak, weathered bronze spiral clasp, laced bodice) has rushed frantically up to the window in sheer TERROR and panic — she leans forward urgently, her left hand pressed desperately against the left wooden window post, her right hand slamming a damp aged parchment pass onto the central brass tray, her eyes wide with fear and mouth parted gasping for breath. "
            "3) She looks 100% HUMAN and genuinely terrified here (normal human eyes, NO scales, NO gills). "
            "STRICT: Absolutely NO text, NO UI panels, NO HUD, NO watermark."
        ),
    },
    "02b": {
        "out": os.path.join(BASE, "support_candidates"),
        "prefix": "s02b_woman2_pass_panic",
        "refs": [A02],
        "prompt": (
            "Vertical 9:16 cinematic frame directly editing the EXACT same image from the reference. "
            "KEEP PIXEL-IDENTICAL: the entire foreground — the viewer's two worn dark-brown leather-gloved hands holding up the EXACT SAME aged parchment boarding pass (keep the EXACT same sepia hand-drawn portrait, the exact word 'ELARA', and the exact embossed dark-crimson conch shell wax seal completely unchanged!), the weathered oak counter, recessed brass tray, glowing red glass switch on the right, overhead warm oil lantern, pouring rain, and stormy ocean with submerged clocktower. "
            "MAKE ONLY THESE 2 CHANGES: "
            "1) Behind the held parchment pass, change the EXACT same woman's expression and posture from calm to sheer DESPERATE PANIC — her eyes are wide with terror, eyebrows furrowed, mouth open urgently shouting a warning at the viewer, with both of her pale wet hands gripping/pressing desperately against the wooden window frame on either side of her. Still 100% HUMAN (no scales, no gills). "
            "2) Close the wooden cabin door on the back-left so it is shut. "
            "STRICT: Keep the parchment pass ('ELARA' + portrait + crimson conch wax seal) 100% identical and legible. No extra text, no UI, no HUD, no watermark."
        ),
    },
    "08": {
        "out": os.path.join(BASE, "support_candidates"),
        "prefix": "s08_crew_door_pov",
        "refs": [A03, A01],
        "prompt": (
            "Vertical 9:16 first-person POV cinematic frame in the EXACT same Western realistic dark fantasy CG art style and damp wooden Noah's Ark interior aesthetic as the reference images. "
            "COMPOSITION: Straight-on, eye-level first-person view standing inside the dim damp wooden ship corridor, facing directly head-on at the CLOSED heavy iron-riveted dark oak cabin door from the first reference image. "
            "DOOR DETAILS: Heavy vertical weathered dark oak planks reinforced with dark riveted iron straps, an aged bronze lever handle on the right side, and the exact weathered brass nameplate screwed horizontally near the top center of the door clearly engraved with 'CREW ONLY'. A dim warm flickering iron wall lantern just to the upper-left casts dramatic shadows across the wet wood grain. "
            "FOREGROUND (bottom third): The viewer's two worn dark-brown medieval leather-gloved hands with buckled leather cuffs (matching the exact gloves from the second reference image) are raised defensively in front of the camera, fingers slightly spread and tensed toward the closed door, as if bracing against whatever is knocking from the other side. "
            "STRICT: Nobody visible (door is shut). Absolutely NO UI overlays, NO HUD, NO subtitles, NO extra text beyond the 'CREW ONLY' brass plaque, NO modern door, NO watermark."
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
    "--out-dir", t["out"],
    "--prefix", t["prefix"],
]
for r in t["refs"]:
    cmd += ["--ref", r]
sys.exit(subprocess.call(cmd))

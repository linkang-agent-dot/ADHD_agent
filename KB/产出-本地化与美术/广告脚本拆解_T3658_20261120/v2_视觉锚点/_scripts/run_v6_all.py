import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V6 = os.path.join(BASE, "v6_siren_final")
M01 = os.path.join(V6, "01_v6_深海穿搭_袖口露鳞.png")
M02 = os.path.join(V6, "02_v6_旅人凭证比对.png")
M03 = os.path.join(V6, "03_v6_船内回眸首帧.png")
DOOR08 = os.path.join(BASE, "08_内舱紧闭门帧.png")

TASKS = {
    "02": {
        "refs": [M01, os.path.join(REFS, "ref_t3712_02_id.jpg")],
        "prefix": "v6_02",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT same Noah's Ark boarding checkpoint, wide rain-misted stormy ocean bokeh, left warm-lit Ark doorway, weathered oak counter, brass tray (now holding only the three antique silver coins), muted red glass switch, and EXACT SAME woman in the rain-drenched deep ocean-teal weathered maritime coat from the first reference image. "
            "She stands calmly facing forward outside the window looking steadily at the viewer, 100% natural human face. "
            "Follow the foreground hand-and-card composition of the second reference image: the viewer's two worn dark-brown leather-gloved hands are raised in the lower foreground holding up a palm-sized horizontal aged-parchment traveler's boarding pass right below her face. "
            "THE AGED PARCHMENT PASS: left side shows a hand-drawn sepia ink portrait matching THIS EXACT woman's face; upper-right reads 'ELARA' in neat dark-brown calligraphy; lower-right has an embossed dark-crimson wax seal shaped like a notched conch shell. "
            "STRICT: Natural grounded film realism. No other text, no UI, no HUD, no watermark."
        ),
    },
    "03b": {
        "refs": [M01],
        "prefix": "v6_03b",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT same Noah's Ark boarding checkpoint and wide rain-misted stormy ocean bokeh from the reference image. "
            "KEEP PIXEL-IDENTICAL: rough oak counter, viewer's worn dark-brown leather gloves resting on counter, central brass tray, distant glowing rescue ship in the heavy misty ocean swells, wet wooden boarding walkway railing. "
            "MAKE ONLY THESE 4 CHANGES: "
            "1) REMOVE the woman completely — the checkpoint window in front of us is EMPTY. "
            "2) The wooden Ark cabin doorway on the back-left is now SHUT CLOSED (warm lantern light seeping softly through the wood plank cracks). "
            "3) The central tarnished brass tray is now EMPTY (only wet brass with raindrops). "
            "4) The vintage brass gate-lock switch indicator lamp on the right now glows muted natural GREEN instead of red. "
            "STRICT: Natural film realism. No foreground people, no text, no UI, no HUD, no watermark."
        ),
    },
    "04b": {
        "refs": [M01],
        "prefix": "v6_04b",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT same Noah's Ark boarding checkpoint, wide rain-misted dark stormy ocean bokeh, weathered oak counter, worn leather gloves, muted red right switch, and EXACT SAME woman in the EXACT SAME rain-drenched deep ocean-teal weathered maritime coat from the reference image — depicting VISITOR 02 rushing up in raw human panic! "
            "MAKE THESE CHANGES: "
            "1) The wooden Ark doorway on the back-left is now SHUT CLOSED. "
            "2) The EXACT same woman rushes frantically up to the window in sheer terrified panic — wide fearful eyes, mouth open gasping for breath, her right hand gripping the left wooden window post while her left hand slams an identical damp aged parchment pass onto the central brass tray (water splashing slightly). "
            "3) CLEAN CUFF-ONLY CLUE CONSISTENCY: Keep her face and neck 100% natural human (NO gills or wounds on neck!); right at her cuff gripping the wooden post (or pressing the tray), the wet ocean-teal sleeve subtly slips back an inch revealing natural, wet, iridescent deep-ocean blue-green and sapphire-teal Siren scales blending organically into her pale wrist skin — rich ocean blue-green mermaid scale color catching natural rain highlights, NOT dull grey and NOT artificial neon glow! "
            "STRICT: Restrained grounded film realism matching the reference image. No neon glow, no text, no UI, no HUD, no watermark."
        ),
    },
    "03": {
        "refs": [M01, os.path.join(REFS, "ref_t3712_06_back.jpg")],
        "prefix": "v6_03",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame featuring the EXACT same realistic young woman in the rain-drenched deep ocean-teal & slate-blue weathered maritime hooded coat with dull-silver clasps from the first reference image. "
            "Follow the elevated corridor framing of the second reference image inside the dim damp wooden interior corridor of the giant Noah's Ark ship: wet dark oak plank floor, dim flickering warm iron wall lantern, wooden supply barrels in the background shadow, heavy riveted dark oak cabin door ahead with an aged brass nameplate clearly engraved 'CREW ONLY'. "
            "Standing directly in front of the closed wooden door is the EXACT same woman from the first reference image, her right hand resting on the oak door, beginning to turn her head back over her shoulder toward the elevated camera. "
            "START STATE: Still 100% natural HUMAN here (normal human eyes, smooth wet pale skin on face and hand, no visible gills yet), her expression turning eerily cold and calm. "
            "STRICT: Restrained film-horror realism. Full-bleed dark wooden ship corridor, NO UI overlays, NO HUD, NO extra text beyond 'CREW ONLY', NO watermark."
        ),
    },
    "10": {
        "refs": [M01, DOOR08],
        "prefix": "v6_10_crew_open",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic horror CG frame combining the EXACT first-person 'CREW ONLY' heavy riveted dark oak doorway and raised defensive leather-gloved hands of the second reference image with the EXACT woman, face, wet dark hair, and rain-drenched deep ocean-teal weathered maritime coat of the first reference image — depicting the chilling climax right after the 'CREW ONLY' door swings WIDE OPEN! "
            "COMPOSITION: The heavy riveted oak cabin door (with its aged brass 'CREW ONLY' plaque clearly visible on the swung-open door leaf on the right) has swung wide open inward toward the viewer, revealing the dark lantern-lit Ark corridor behind. The viewer's two worn dark-brown leather-gloved hands are raised defensively in the lower foreground. "
            "DOUBLE-SIREN CLIMAX REVEAL (GROUNDED FILM HORROR — NO NEON LED GLOW!!): "
            "Standing side-by-side stepping right into the open 'CREW ONLY' doorway are TWO IDENTICAL copies of the exact woman from the first reference image (exact same face, wet dark hair, rain-drenched deep ocean-teal weathered maritime coats!). Both look straight into the camera with identical chilling, quiet, cold predatory smiles. "
            "Their Siren transformation is VISCERALLY REALISTIC & ORGANIC (UNMISTAKABLY SIREN — NOT dull grey snake skin, and NOT artificial neon LED glow!): "
            "pale iridescent sea-aqua vertical-slit eyes catching the dim amber lantern light, rich wet iridescent deep-ocean blue-green and sapphire-teal mermaid/Siren fish scales organically creeping across their temples, cheekbones, and necks with wet pearlescent sheen, realistic dark wet gill slits visibly parted along their necks, and one pale scaled hand covered in wet deep ocean-teal scales with translucent dark-teal webbed clawed fingers actively pushing open the 'CREW ONLY' wooden door edge! "
            "STRICT: Grounded, restrained film-horror realism matching reference 1. NO bright neon cyan glow, NO extra text beyond 'CREW ONLY', NO UI, NO HUD, NO watermark."
        ),
    },
    "02b": {
        "refs": [M02],
        "prefix": "v6_02b",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the reference image. "
            "KEEP PIXEL-IDENTICAL: the entire foreground — the viewer's worn leather-gloved hands holding up the EXACT SAME aged parchment boarding pass (same hand-drawn sepia portrait, exact word 'ELARA', exact embossed dark-crimson notched conch wax seal completely unchanged!), the weathered oak counter, brass tray with coins, muted red switch, and wide rain-misted stormy ocean bokeh. "
            "MAKE ONLY THESE 2 CHANGES: "
            "1) The wooden Ark doorway on the back-left is now SHUT CLOSED. "
            "2) Behind the held parchment pass, change the EXACT same woman (in the exact same deep ocean-teal weathered maritime coat) into VISITOR 02 in raw desperate human PANIC — eyes wide with terror, mouth open urgently shouting a warning, hands gripping the wooden window posts on either side (natural human face and neck, subtle wet grey-silver scale texture peeking faintly right at the slipped cuff edge on her wrist). "
            "STRICT: Keep the parchment pass ('ELARA' + portrait + crimson conch seal) 100% identical and legible. Restrained film realism, no neon glow, no extra text, no UI, no HUD, no watermark."
        ),
    },
    "04": {
        "refs": [M03],
        "prefix": "v6_04",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic horror CG frame directly editing the EXACT reference image (keeping the corridor, wet planks, dim wall lantern, riveted oak door, brass 'CREW ONLY' plaque, deep ocean-teal weathered maritime coat, dark wet hair, and framing PIXEL-IDENTICAL!). "
            "ONLY TRANSFORM THE WOMAN INTO HER NATURALISTIC, UNMISTAKABLY SIREN REVEAL STATE (NOT dull grey snake skin, and NOT artificial neon LED glow!!): "
            "1) EYES & EXPRESSION: She gazes directly back at the camera with an eerie, cold, quiet predatory smirk; her eyes have transformed into pale sea-aqua/icy-blue vertical-slit Siren pupils catching the dim amber lantern light. "
            "2) FACE & NECK: Rich wet iridescent deep-ocean blue-green and sapphire-teal Siren fish scales organically creep from behind her ears across her temple, cheekbone, and down her neck, with two realistic dark wet gill slits visibly parted along the side of her neck. "
            "3) HAND ON DOOR: Her right hand resting against the oak door (kept in the exact same spot, fingers splayed against the wood) has transformed into pale sea-tinted skin covered in rich wet iridescent ocean-teal & sapphire-blue Siren scales emerging smoothly from the deep-teal coat cuff, with realistic translucent dark-teal webbing stretched between elongated slender clawed fingers. "
            "STRICT: Grounded film-horror realism — keep her unmistakably the same woman in the same coat and corridor. NO bright neon LED cyan glow, NO UI, NO HUD, NO extra text beyond 'CREW ONLY', NO watermark."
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
    "--out-dir", os.path.join(V6, f"{k}_candidates"),
    "--prefix", t["prefix"],
]
for r in t["refs"]:
    cmd += ["--ref", r]
sys.exit(subprocess.call(cmd))

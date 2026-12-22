import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
V7 = os.path.join(BASE, "v7_barrier_final")
M01 = os.path.join(V7, "01_v7_隔断窗_深海衣_袖口蓝绿鳞.png")
M02 = os.path.join(V7, "02_v7_隔断窗_旅人凭证.png")
M04B = os.path.join(V7, "04b_v7_隔断窗_第二人拍玻璃.png")
M02B = os.path.join(V7, "02b_v7_隔断窗_同证惊恐.png")

TASKS = {
    "02": {
        "refs": [M01, os.path.join(REFS, "ref_t3712_02_id.jpg")],
        "prefix": "v7_02",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT first reference image (keeping the exact weathered dark-oak & riveted-iron ship quarantine glass barrier pane with bottom pass-through slot, wide rain-misted stormy ocean bokeh, glowing distant rescue ship, left warm-lit Ark doorway, oak counter, brass tray now holding only the silver coins, muted red switch, and EXACT SAME woman in the deep ocean-teal shell-button coat PIXEL-IDENTICAL!). "
            "Behind the rain-streaked glass quarantine barrier, the woman stands still and calmly facing forward looking steadily through the glass at the viewer, 100% human face. "
            "On the viewer's INSIDE of the glass barrier (following the foreground hand-and-card composition of the second reference image), the viewer's two worn dark-brown leather-gloved hands are raised in the lower foreground holding up a palm-sized horizontal aged-parchment traveler's boarding pass right below her face. "
            "THE AGED PARCHMENT PASS: left side shows a hand-drawn sepia ink portrait matching THIS EXACT woman's face; upper-right reads 'ELARA' in neat dark-brown calligraphy; lower-right has an embossed dark-crimson wax seal shaped like a notched conch shell. "
            "STRICT: Natural grounded film realism. No other text, no UI, no HUD, no watermark."
        ),
    },
    "03b": {
        "refs": [M01],
        "prefix": "v7_03b",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT first reference image. "
            "KEEP PIXEL-IDENTICAL: the weathered oak & riveted-iron ship quarantine glass barrier pane with raindrops and bottom pass-through slot, rough oak counter, viewer's worn dark-brown leather gloves resting on counter, central brass tray, wide rain-misted dark stormy ocean bokeh, distant glowing rescue ship, and wooden walkway railing. "
            "MAKE ONLY THESE 4 CHANGES: "
            "1) REMOVE the woman completely — outside the rain-streaked quarantine glass window is now EMPTY. "
            "2) The wooden Ark cabin doorway on the back-left is now SHUT CLOSED (warm lantern light softly seeping through the wood cracks). "
            "3) The central tarnished brass tray is now EMPTY (only wet brass). "
            "4) The vintage brass gate-lock switch indicator lamp on the right now glows muted natural GREEN instead of red. "
            "STRICT: Natural film realism. No people, no text, no UI, no HUD, no watermark."
        ),
    },
    "04b": {
        "refs": [M01],
        "prefix": "v7_04b",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT first reference image — depicting VISITOR 02 rushing up in raw terrified human panic behind the quarantine glass barrier! "
            "KEEP PIXEL-IDENTICAL: the weathered oak & riveted-iron ship quarantine glass barrier pane with bottom pass-through slot, oak counter, viewer's worn leather gloves tensed on counter, muted red right switch, wide rain-misted stormy ocean bokeh, and distant glowing rescue ship. "
            "MAKE THESE CHANGES: "
            "1) The wooden Ark doorway on the back-left is now SHUT CLOSED. "
            "2) Directly outside the rain-streaked glass quarantine barrier, the EXACT same woman (same face, wet hair, deep ocean-teal shell-button coat) rushes frantically up in sheer terror — eyes wide with panic, mouth open gasping for breath! Her right palm is slammed desperately flat against the OUTSIDE of the wet glass quarantine pane (water streaks around her palm!), while her left hand reaches quickly through the bottom pass-through slot slamming an identical damp parchment pass onto the central brass tray! "
            "3) Right where her cuff slips slightly back at the wrist, a clear natural patch of wet iridescent deep-ocean blue-green and sapphire-teal Siren scales peeks out naturally against her pale wrist skin (NOT glowing neon, NOT dull grey — rich ocean blue-green mermaid scales catching natural rain light!). Face and neck remain 100% terrified human. "
            "STRICT: Grounded film realism matching reference 1. No neon glow, no text, no UI, no HUD, no watermark."
        ),
    },
    "02b": {
        "refs": [M02],
        "prefix": "v7_02b",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the reference image. "
            "KEEP PIXEL-IDENTICAL: the entire foreground inside the booth — the viewer's worn leather-gloved hands holding up the EXACT SAME aged parchment boarding pass (same hand-drawn sepia portrait, exact word 'ELARA', exact embossed dark-crimson notched conch wax seal completely unchanged!), the oak counter, brass tray with silver coins, muted red switch, the weathered oak & riveted-iron ship quarantine glass barrier frame, and the wide rain-misted stormy ocean bokeh. "
            "MAKE ONLY THESE 2 CHANGES: "
            "1) The wooden Ark doorway on the back-left is now SHUT CLOSED. "
            "2) Behind the rain-streaked glass quarantine barrier, change the EXACT same woman (in the deep ocean-teal shell-button coat) into VISITOR 02 in raw desperate human PANIC — eyes wide with terror, mouth open urgently shouting a warning through the glass, with BOTH of her pale wet palms pressed desperately flat against the outside of the rain-streaked glass barrier on either side of her (with subtle wet deep-ocean blue-green Siren scales peeking slightly right at the slipped edge of one coat cuff!). Natural human face and neck. "
            "STRICT: Keep the parchment pass ('ELARA' + portrait + crimson conch seal) 100% identical and legible. Restrained film realism, no neon glow, no extra text, no UI, no HUD, no watermark."
        ),
    },
    "04b_neck": {
        "refs": [M04B],
        "prefix": "v7_04b_neck",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT reference image. "
            "KEEP EVERYTHING PIXEL-IDENTICAL: exact weathered oak & riveted-iron ship quarantine glass barrier with raindrops and bottom pass-through slot, wide stormy ocean bokeh, glowing distant rescue ship, shut left Ark door, oak counter, brass tray with parchment & coin, red switch, viewer's leather gloves, and the EXACT same panicked woman (same face, terrified gasping expression, wet hair, deep ocean-teal shell-button coat, right palm slamming wet glass, left hand reaching into tray). "
            "MAKE ONLY THESE 2 SURGICAL CHANGES (moving her subtle Siren scale clue from her wrist to her NECK so Visitor 2 differs from Visitor 1): "
            "1) REMOVE ALL scales from her left wrist and sleeve cuff — her left wrist and forearm reaching through the pass-through slot are now 100% normal clean pale rain-wet human skin (and her forearm cleanly passes THROUGH the dark rectangular pass-through opening under the riveted wood frame, not overlapping in front of it). Both wrists and cuffs are 100% normal human skin with zero scales. "
            "2) ADD a clear, natural, organic patch of wet iridescent deep-ocean blue-green and sapphire-teal Siren fish scales along the SIDE OF HER NECK and upper collarbone, peeking naturally out of her slightly parted wet coat collar and inner shirt collar (same rich wet ocean blue-green scale texture and realistic film lighting as natural wet fish scales — NOT glowing neon, NOT dull grey, blending seamlessly into her wet pale neck skin so it is clearly noticeable through the rain-streaked glass!). "
            "STRICT: Grounded dark-fantasy film realism. Keep face 100% terrified human. No neon glow, no text, no UI, no HUD, no watermark."
        ),
    },
    "02b_neck": {
        "refs": [M02B],
        "prefix": "v7_02b_neck",
        "prompt": (
            "Vertical 9:16 grounded, naturalistic dark-fantasy cinematic CG frame directly editing the EXACT reference image. "
            "KEEP EVERYTHING PIXEL-IDENTICAL: the entire foreground inside the booth — viewer's worn leather-gloved hands holding the EXACT SAME aged parchment pass (identical sepia portrait, exact 'ELARA' calligraphy, exact dark-crimson notched conch wax seal completely unchanged!), oak counter, brass tray with coins, red switch, riveted oak & glass quarantine barrier, shut left Ark door, stormy ocean bokeh, and the EXACT same woman screaming behind the rain-streaked glass with both palms pressed flat against the wet glass in her deep ocean-teal shell-button coat. "
            "MAKE ONLY THESE 2 SURGICAL CHANGES (moving her subtle Siren scale clue from her wrist cuffs to her NECK to match Visitor 2): "
            "1) REMOVE ALL blue-green scales from inside both of her raised sleeve cuffs — both wrists and cuffs show only normal clean pale human skin and dark wet fabric lining, ZERO scales on wrists or cuffs. "
            "2) ADD a clear, natural, organic patch of wet iridescent deep-ocean blue-green and sapphire-teal Siren fish scales along the SIDE OF HER NECK and upper collarbone, peeking naturally out of her slightly parted wet coat collar and inner shirt collar (matching the exact rich wet ocean blue-green scale texture under rain light — NOT glowing neon, NOT dull grey, blending organically into her wet pale neck skin so it is clearly readable through the glass!). "
            "STRICT: Keep the 'ELARA' parchment pass 100% pixel-identical. Grounded film realism, face stays 100% panicked human. No neon glow, no extra text, no UI, no HUD, no watermark."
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
    "--out-dir", os.path.join(V7, f"{k}_candidates"),
    "--prefix", t["prefix"],
]
for r in t["refs"]:
    cmd += ["--ref", r]
sys.exit(subprocess.call(cmd))

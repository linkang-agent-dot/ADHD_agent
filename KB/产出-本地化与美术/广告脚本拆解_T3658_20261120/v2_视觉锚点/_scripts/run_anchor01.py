import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
OUT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\01_candidates"

PROMPT = (
    "Vertical 9:16 cinematic frame in the exact Western realistic dark fantasy CG art style, detailed skin rendering, rain-slicked materials, and warm-lantern-versus-cold-storm lighting of the first reference image (the silver-haired armored woman in the rain). "
    "Follow the exact first-person checkpoint camera angle and spatial layout of the second reference image (the night-shift window), replacing EVERY modern element with a medieval post-apocalyptic Noah's Ark wooden boarding checkpoint in dark-fantasy tavern style. "
    "FOREGROUND (bottom third): First-person POV looking out from behind a rough weathered oak timber checkpoint counter reinforced with riveted dark bronze trim. The viewer's two worn dark-brown medieval leather-gloved hands with leather cuffs rest on the left and right edges of the wooden counter. Recessed into the center of the counter is a shallow hammered-brass tray holding three wet antique silver coins and a folded damp aged-parchment boarding pass. On the right side of the counter sits a heavy vintage brass mechanical gate switch with a glowing red glass indicator bulb (completely blank, no text). "
    "MIDGROUND (center): Standing directly outside the open timber-framed boarding window in pouring rain is a strikingly beautiful original dark-fantasy young woman (mid-20s, expressive pleading hazel-green eyes, rain droplets on pale skin, long wet dark auburn-chestnut hair clinging to her cheeks and shoulders). She wears a fitted rain-drenched deep plum-purple waxed-canvas hooded traveler's cloak fastened at the collar with a distinctive ornate weathered-bronze spiral clasp over a medieval dark leather-laced corset and damp cream linen shirt, her cloak shoulders darkened by rain. Her right hand is just finishing sliding the coins and parchment into the brass tray while she looks urgently up at the viewer, begging to come aboard. "
    "BACKGROUND (through the window): A swaying weathered iron oil lantern hangs from the upper timber beam casting warm golden tavern light across the wooden sill and her wet face. To the back-left outside the window is a heavy wooden ark cabin entrance door glowing warmly from tavern light inside. To the back-right and distance stretches a terrifying post-apocalyptic flooded world: torrential rain slashing across dark churning ocean waves with the dark silhouette of a half-submerged ruined Gothic clocktower rising from the floodwaters under stormy night clouds. "
    "STRICT: Absolutely NO text, NO letters, NO words, NO UI panels, NO HUD, NO buttons, NO subtitles, NO modern security booth, NO modern stainless steel, NO yellow raincoat, NO watermark anywhere."
)

model = sys.argv[1]
cmd = [
    sys.executable, GEN,
    "--model", model,
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPT,
    "--ref", os.path.join(REFS, "ref_t3658_knight.jpg"),
    "--ref", os.path.join(REFS, "ref_t3712_01_open.jpg"),
    "--out-dir", OUT,
    "--prefix", f"anchor01_{model}",
]
sys.exit(subprocess.call(cmd))

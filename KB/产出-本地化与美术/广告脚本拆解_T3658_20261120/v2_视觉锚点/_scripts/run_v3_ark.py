import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
OUT = os.path.join(BASE, "v3_ark_candidates")

STYLE_LOCK = (
    "STYLE LOCK (CRITICAL): Render in the EXACT sleek, high-appeal 3D dark-fantasy game trailer CG style of the first and second reference images (the silver-haired armored fantasy woman in the rain and the gloved hands on the tavern counter) — smooth luminous porcelain skin, glamorous sculpted game-heroine facial beauty, rich painterly 3D CG shading, dramatic warm amber lantern light contrasting against cool stormy blue rain. "
    "DO NOT copy the gritty live-action photographic look or plain actress face of the third reference image — use the third reference image ONLY for the first-person checkpoint camera layout (hands + tray + right switch in bottom foreground, woman centered outside the gate window, entry doorway on back-left). "
)

ARK_SCENE = (
    "TRUE SETTING — POST-APOCALYPTIC NOAH'S ARK BOARDING QUARANTINE CHECKPOINT: "
    "FOREGROUND (bottom third): First-person POV behind a heavy timber boarding-inspection desk inside the covered quarantine gatehouse of a colossal wooden Noah's Ark ship. The viewer's two worn dark-brown medieval leather-gloved hands (matching the exact leather gloves in the second reference image) rest on the rain-damp timber desk. Recessed in the center of the desk is a shallow hammered-brass tray holding three antique silver coins and a folded damp parchment boarding pass. On the right side of the desk sits a heavy vintage brass gate-lock switch with a glowing red glass dome (no text). "
    "BACK-LEFT (ARK INTERIOR ENTRY GATE): To the back-left outside the checkpoint window is the Ark's massive timber-and-iron open cabin boarding hatchway/airlock reinforced with heavy iron chains and glowing warmly with amber refuge lanterns and stacked supply crates inside the ship. "
    "CENTER-BACK & BACK-RIGHT (TRUE BOARDING QUARANTINE QUEUE & GANGPLANK): Directly behind the woman stretches a steep, rain-slicked wooden boarding gangplank/ramp lined with thick maritime ropes, wooden quarantine railings, and flickering storm torches leading up into the towering curved dark-wood hull of the colossal Ark. Along the rain-drenched gangplank behind her, a blurred queue of desperate hooded refugees/survivors holding dim lanterns wait in line to be inspected and board. Far below and beyond the massive wooden railing churns the pitch-dark stormy flood ocean with a tiny rescue boat and the distant half-submerged silhouette of a flooded ruined city under storm clouds. "
)

TRAIT_CLUE_1 = (
    "VISIBLE SIREN CLUE ON VISITOR 01 (CLEAR & UNMISTAKABLE): "
    "Her right hand reaches forward onto the central brass tray sliding the silver coins and parchment pass forward. Her wet sleeve cuff has slipped back slightly, CLEARLY EXPOSING a distinct, shimmering patch of iridescent glowing cyan-blue fish scales across her pale inner wrist and lower forearm (bright teal-cyan metallic scale texture contrasting sharply against her smooth pale human skin under the warm lantern light). "
    "Her face and neck remain 100% breathtakingly human and pleading right now (no scales on face/neck yet — ONLY the clear glowing cyan-blue scales exposed on her reaching wrist/forearm!). "
)

PROMPTS = {
    "silver": (
        "Vertical 9:16 dark-fantasy 3D game CG frame. " + STYLE_LOCK + ARK_SCENE +
        "HEROINE (CENTER — MATCH THE EXACT GLAMOROUS 3D GAME-CG HEROINE APPEAL OF THE FIRST REFERENCE IMAGE): "
        "Standing directly at the wooden boarding checkpoint window is a breathtakingly gorgeous original dark-fantasy young woman (mid-20s, sculpted aristocratic game-heroine face, smooth porcelain skin with fine rain droplets, captivating large pale-blue/silver eyes, expressive pleading lips, long wet flowing silver-ash hair clinging gracefully to her cheeks and shoulders). "
        "She wears an alluring fitted rain-drenched deep midnight-navy/plum hooded traveler's cloak fastened with an ornate antique-gold spiral clasp over a structured dark leather-laced medieval corset and damp ivory blouse. " +
        TRAIT_CLUE_1 +
        "STRICT: Absolutely NO text, NO letters, NO UI overlays, NO HUD, NO modern security booth, NO modern metal, NO yellow raincoat, NO watermark."
    ),
    "crimson": (
        "Vertical 9:16 dark-fantasy 3D game CG frame. " + STYLE_LOCK + ARK_SCENE +
        "HEROINE (CENTER — MATCH THE EXACT GLAMOROUS 3D GAME-CG HEROINE APPEAL OF THE FIRST REFERENCE IMAGE): "
        "Standing directly at the wooden boarding checkpoint window is a breathtakingly gorgeous original dark-fantasy young woman (mid-20s, sculpted aristocratic game-heroine face, smooth porcelain skin with fine rain droplets, mesmerizing vivid emerald-amber eyes, expressive pleading lips, long wet dark raven-chestnut wavy hair clinging gracefully to her pale cheeks and shoulders). "
        "She wears an alluring fitted rain-drenched deep crimson-wine hooded traveler's cloak fastened with an ornate antique-gold spiral clasp over a structured black-leather laced medieval corset and damp cream linen neckline. " +
        TRAIT_CLUE_1 +
        "STRICT: Absolutely NO text, NO letters, NO UI overlays, NO HUD, NO modern security booth, NO modern metal, NO yellow raincoat, NO watermark."
    ),
}

variant = sys.argv[1]
cmd = [
    sys.executable, GEN,
    "--model", "gpt",
    "--num", "2",
    "--aspect", "9:16",
    "--prompt", PROMPTS[variant],
    "--ref", os.path.join(REFS, "ref_t3658_knight.jpg"),
    "--ref", os.path.join(REFS, "ref_t3658_hands.jpg"),
    "--ref", os.path.join(REFS, "ref_t3712_01_open.jpg"),
    "--out-dir", OUT,
    "--prefix", f"ark_v3_{variant}",
]
sys.exit(subprocess.call(cmd))

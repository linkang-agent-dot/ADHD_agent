import subprocess, sys, os

GEN = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_scripts\grfal_gen.py"
REFS = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs"
BASE = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点"
OLD01 = os.path.join(BASE, "01_检疫口首帧_女主定妆.png")
OUT = os.path.join(BASE, "v3_heroine_candidates")

COMMON_SCENE = (
    "Vertical 9:16 cinematic dark-fantasy CG frame keeping the EXACT same wooden Noah's Ark boarding checkpoint scene, camera angle, lighting, and foreground from the second reference image: "
    "rough weathered oak counter, viewer's two worn dark-brown medieval leather-gloved hands resting on the counter, central hammered-brass tray with three antique silver coins and a folded damp parchment pass, right-side vintage brass gate switch with glowing red glass dome, overhead warm oil lantern, left warm-lit wooden tavern cabin doorway with barrels, and pouring rain over a stormy dark ocean with a half-submerged ruined Gothic clocktower in the back-right. "
)

TRAIT_LEAK_1 = (
    "CRITICAL SUBTLE SIREN CLUE ON VISITOR 01 (CLEARLY VISIBLE TO SHARP VIEWERS): "
    "Her right hand is reaching forward placing the wet silver coins and parchment into the central brass tray right in the lower-center foreground. "
    "Because her rain-soaked sleeve has slipped back an inch as she reaches, a CLEARLY VISIBLE patch of wet, iridescent glowing deep-sea cyan-blue fish scales is exposed along her pale inner wrist and lower forearm (catching the warm lantern light with an unmistakable shimmering teal-blue metallic sheen, contrasting vividly against her pale human skin). "
    "Her face, eyes, and neck still look 100% breathtakingly human and pleading right now (no scales on face or neck yet — ONLY the exposed patch of shimmering cyan-blue scales on her wrist/forearm above the brass tray!). "
)

PROMPTS = {
    "silver": (
        COMMON_SCENE +
        "HEROINE UPGRADE (MATCH THE BREATHTAKING HIGH-APPEAL DARK-FANTASY BEAUTY, SCULPTED FACIAL FEATURES, AND CINEMATIC REALISM OF THE SILVER-HAIRED KNIGHT WOMAN IN THE FIRST REFERENCE IMAGE): "
        "Replace the woman in the window with a strikingly gorgeous, high-contrast dark-fantasy heroine (mid-20s, sculpted aristocratic features, captivating sharp pale-grey/blue eyes, full lips, rain droplets glistening on porcelain skin, long wet silver-platinum hair clinging dramatically to her cheeks and shoulders). "
        "She wears an alluring fitted rain-drenched midnight-navy/black velvet-and-leather hooded travel cloak fastened with an ornate weathered-gold spiral clasp over a structured dark leather-laced corset and damp ivory off-shoulder blouse (high-appeal dark-fantasy heroine silhouette that pops sharply against the dark rainy sea). " +
        TRAIT_LEAK_1 +
        "STRICT: Absolutely NO text, NO letters, NO UI overlays, NO HUD, NO watermark."
    ),
    "raven": (
        COMMON_SCENE +
        "HEROINE UPGRADE (MATCH THE BREATHTAKING HIGH-APPEAL DARK-FANTASY BEAUTY, SCULPTED FACIAL FEATURES, AND CINEMATIC REALISM OF THE WOMAN IN THE FIRST REFERENCE IMAGE): "
        "Replace the woman in the window with a strikingly gorgeous, captivating dark-fantasy heroine (mid-20s, sculpted sharp aristocratic cheekbones, mesmerizing emerald-teal eyes, porcelain skin glistening with rain, long wet jet-black wavy hair clinging dramatically to her pale face and neck). "
        "She wears an alluring fitted rain-drenched deep crimson-burgundy hooded traveler's cloak fastened with an ornate antique-gold spiral clasp over a structured black-leather laced corset and damp cream linen neckline (high-contrast dark-fantasy heroine silhouette that pops instantly in mobile vertical framing). " +
        TRAIT_LEAK_1 +
        "STRICT: Absolutely NO text, NO letters, NO UI overlays, NO HUD, NO watermark."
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
    "--ref", OLD01,
    "--out-dir", OUT,
    "--prefix", f"heroine_v3_{variant}",
]
sys.exit(subprocess.call(cmd))

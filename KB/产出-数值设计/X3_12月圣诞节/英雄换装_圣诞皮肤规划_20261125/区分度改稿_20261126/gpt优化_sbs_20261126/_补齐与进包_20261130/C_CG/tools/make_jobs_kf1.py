import json, os
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(os.path.dirname(C)), "_FINAL_圣诞双至尊资源整理")
S = os.path.join(SRC, "01_赛米拉_圣夜狂猎女王", "01_定稿主画_绿幕")
A = os.path.join(SRC, "02_爱莉希雅_永冬女神", "01_定稿主画_绿幕")
def f(d, pre): return os.path.join(d, [x for x in os.listdir(d) if x.startswith(pre)][0])
S_LEG, S_SUP = f(S, "01_101706"), f(S, "02_101707")
A_LEG, A_SUP = f(A, "01_104005"), f(A, "02_104006")
STYLE = ("STYLE LOCK: exactly the same art style as the reference painting — 2D game illustration, semi-painted anime-influenced rendering, "
         "clean outlines, soft painterly shading, vibrant colors. NOT photorealistic, NOT a 3D render, NOT live-action, no realistic skin texture. ")
CHAR = ("The character must be IDENTICAL to the reference image: same face, same hair color and hairstyle, same outfit pieces, colors, trims, "
        "armor and props, same body proportions. Do NOT redesign, add or remove any costume element. ")
NOTXT = "Absolutely NO text, NO letters, NO words, NO logo, NO watermark, NO UI anywhere. Vertical 9:16 full-screen cinematic game CG keyframe. "
SCN_S = ("Scene: Christmas Eve night in a deep snowy pine forest, huge full moon and soft green aurora in the sky, heavy snowfall, frosted pine trees "
         "lightly decorated with small glowing golden star ornaments and red ribbons, warm lantern lights of a distant snowy village far below, cold blue moonlight with warm gold accents. ")
SCN_A = ("Scene: a grand frozen crystal palace hall on Christmas night, an enormous ice Christmas tree glowing with gold ornaments and warm fairy lights behind her, "
         "tall arched windows showing aurora and falling snow, ice pillars, snowflakes drifting in the air, cold blue and silver light with warm gold and red Christmas accents. ")
jobs = []
def job(name, ref, prompt):
    jobs.append({"name": name, "tool": "generate_image", "timeout": 1200, "out_dir": os.path.join(C, "keyframes", name),
                 "params": {"prompt": prompt, "model": "gpt", "num_images": 2, "aspect_ratio": "portrait_16_9", "background": "opaque"},
                 "files": {"reference_images": [ref]}})
job("S_obtain_start", S_LEG, STYLE + CHAR + "Replace the green screen with a full painted environment. " + SCN_S +
    "She (pink wavy long hair, navy-and-silver armored corset outfit, crimson cloth, tall navy armored boots, holding her ice crystal sword) stands alone in a snowy forest clearing, "
    "full body visible head to toe, figure about 70% of frame height, centered, slight low camera angle, she looks calmly toward the viewer, snow on the ground at her feet. "
    "NO reindeer, NO spear in this image. " + NOTXT)
job("S_promo_start", S_SUP, STYLE + CHAR + "Replace the green screen with a full painted environment. " + SCN_S +
    "She rides her white reindeer with crystal ice antlers and navy-silver harness, charging along a snowy forest path toward the camera in three-quarter view, "
    "reindeer mid-gallop with snow spraying from its hooves, she holds the ice spear forward, pink hair and navy-crimson skirt streaming in the wind, "
    "dynamic low-angle shot, rider and reindeer fully in frame occupying about 75% of frame height, motion and energy. Reindeer has exactly four legs. " + NOTXT)
job("A_obtain_start", A_LEG, STYLE + CHAR + "Replace the green screen with a full painted environment. " + SCN_A +
    "She (silver-white long hair, small tiara, cream-white fur-trimmed ball gown with crimson bodice and gold snowflake embroidery, white gloves) stands alone in the center of the hall, "
    "full body visible head to toe, figure about 70% of frame height, gentle elegant pose with one hand at her chest, looking softly at the viewer. "
    "NO crystal orb, NO veil, NO tall crown in this image. " + NOTXT)
job("A_promo_start", A_SUP, STYLE + CHAR + "Replace the green screen with a full painted environment. " +
    "Scene: on top of a grand ice staircase outside a frozen crystal palace on Christmas night, an enormous glowing ice Christmas tree with gold ornaments beside the palace, "
    "sweeping aurora sky, heavy glittering snowfall. "
    "She (silver-white very long hair, tall ice crystal crown, sheer flowing veil, crimson and gold bodice, high slit, translucent ice-crystal layered train, holding a glowing golden-framed snowflake crystal orb raised in one hand) "
    "stands majestically at the top of the stairs, full body visible, figure about 60% of frame height, low camera angle looking up at her, veil and long hair flowing in the wind. " + NOTXT)
json.dump(jobs, open(os.path.join(C, "jobs", "kf1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(jobs), S_LEG, A_SUP)

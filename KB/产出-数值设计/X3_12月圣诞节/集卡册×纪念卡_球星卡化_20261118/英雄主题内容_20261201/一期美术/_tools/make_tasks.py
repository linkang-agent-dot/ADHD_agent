# -*- coding: utf-8 -*-
"""一期美术：写 x3-media task json（静态卡面原画，无框满版）。
用法：python -X utf8 make_tasks.py <tier,...> <hero,...> [--tag v2]
tier: common / rare / legend；hero: fletcher / frost / nightrose。打印 task_id 列表。
legend 需要先有稀有定稿原画（<英雄>/_稀有_art.png），当服装参考（ref3）。
"""
import json, sys, os, datetime, secrets, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFS = os.path.join(BASE, "_tools", "refs")
AIO = os.path.join(BASE, "AI原件")
TASKS = r"C:\Users\linkang\.claude\skills\x3-media\state\tasks"
CN = {"fletcher": "弗莱彻", "frost": "凌霜", "nightrose": "夜玫瑰"}
STYLE = {"fletcher": "style_frost_face1_noframe.png", "frost": "style_frost_face1_noframe.png",
         "nightrose": "style_nightrose_face1_noframe.png"}
ID = {
    "fletcher": "golden-blonde hair styled in long spiral drill ringlets on both sides of the face, soft fringe, blue-grey eyes, fair skin, red lips, confident sly look",
    "frost": "very long BLACK hair in a high ponytail, sharp jade-GREEN eyes, thick defined dark eyebrows, fair skin, red lips, lean athletic martial-artist build, cloth wraps on both forearms",
    "nightrose": "short BLACK bob hair, a pair of large curved black DEMON HORNS on her head, a WIDE BLACK BLINDFOLD-STYLE MASK covering both eyes (must always be worn, eyes never visible), deep red lips, pale porcelain skin, slender figure, a red rose tucked by one horn",
}
OUT = {
    "fletcher": {
        "common": "OUTFIT (new original design): a short dark pine-green wool capelet WITH A HOOD (hood down, white faux-fur trim), red-and-white tartan scarf, cream cable-knit high-neck sweater dress to mid-thigh, dark opaque thick tights, brown lace-up ankle boots, a leather holster on the hip with a flintlock pistol. POSE: three-quarter view, walking forward and glancing at the viewer with a playful smile, one hand holding a small brass lantern, the other arm hugging a kraft-paper wrapped gift tied with red ribbon. SCENE: a snowy night Christmas market, wooden stalls with string lights, pine garlands, steaming mulled-wine stand, warm bokeh, gentle snowfall.",
        "rare": "OUTFIT (new original design, NUTCRACKER TOY-SOLDIER GALA UNIFORM): a fitted white military tailcoat with crimson lapels and long tails, gold epaulettes with fringe, gold braided frogging and a double row of gold buttons, a short crimson pleated skirt, white over-the-knee boots with gold trim, white gloves, a short crimson hooded half-cape with gold edging on her back (hood down), and a small crimson shako hat with a white plume pinned at an angle. She holds exactly ONE ornate gilded flintlock long rifle. POSE: full body, dynamic heroic stance, rifle resting on one shoulder, the other hand on her hip, chin raised with a confident smile, cape flowing.",
    },
    "frost": {
        "common": "OUTFIT (new original design): an open cropped WHITE stand-collar puffer jacket with red lining, a fitted dark-green high-neck long-sleeve knit top (fully covering the torso), black athletic training trousers, white training shoes, a red knit headband, white cloth wraps on both forearms. POSE: knee-up, relaxed warm-up stance, one fist lightly pressed into the other palm in a martial salute, slight smile, breath visible in the cold air. SCENE: a snow-covered martial-arts dojo courtyard in the morning, holly wreaths and red paper lanterns hanging from the wooden gate eaves, a wooden training dummy with snow on it, pine trees, soft falling snow.",
        "rare": "OUTFIT (new original design, CHRISTMAS SNOW-PLUM MARTIAL ROBE): a long ivory-white and deep crimson colour-blocked martial-arts long coat with mandarin collar and knotted frog buttons, a soft white fur collar, gold-thread embroidery of holly leaves and plum blossoms, a wide red silk waist sash with long flowing ribbon tails, loose black wide-leg martial trousers, short black boots, red cloth forearm wraps with gold edges. POSE: full body, powerful high side kick, coat tails and sash ribbons flying, fierce focused expression.",
    },
    "nightrose": {
        "common": "OUTFIT (new original design): a long black double-breasted wool winter coat with deep crimson faux-fur collar and cuffs, a crimson knit scarf, black lace gloves, a knee-length black skirt, tall black lace-up boots, a red rose corsage pinned on the coat. POSE: three-quarter view, standing under a lamp post, one hand holding a bouquet of red roses and holly wrapped in kraft paper, the other hand lightly touching her scarf, calm mysterious smile. SCENE: a snowy night gothic Christmas street in front of a cathedral, wrought-iron street lamps wrapped with pine garlands and red bows, warm glowing shop windows, falling snow.",
        "rare": "OUTFIT (new original design, MIDNIGHT MASS GOTHIC CHRISTMAS GOWN): a long high-neck black velvet gown with long sleeves overlaid with silver frost-pattern lace, a side slit revealing a deep crimson silk inner lining, a small crown of holly leaves, berries and red roses sitting between her horns, and a long black cape embroidered with silver snowflakes draped from her shoulders. She holds exactly ONE slender silver candlestick with a lit candle. POSE: full body, elegant turning pose descending one step, cape sweeping behind her, composed faint smile.",
    },
}
SCENE_RARE = {
    "fletcher": "SCENE: a festive palace hall decorated for Christmas, a tall decorated Christmas tree with gold ornaments behind her, red velvet drapes, warm candle light, snow visible through tall windows.",
    "frost": "SCENE: a snowy temple courtyard at dusk, red lanterns and holly garlands, a decorated Christmas tree beside the stone steps, snow swirling around her kick.",
    "nightrose": "SCENE: a candle-lit gothic chapel staircase decorated for Christmas, black and crimson ornaments on a pine garland along the balustrade, tall arched windows with snowfall outside.",
}
SCENE_LEG = {
    "fletcher": "SCENE (grand and epic, much stronger than an ordinary room): a midnight TOY-KINGDOM PARADE SQUARE, a gigantic glowing Christmas tree towering behind her, fireworks bursting in the night sky, heavy magical snowfall, a distant candy-coloured castle with lit windows, golden light rays. Wider shot: she is full body and occupies about 60 percent of the image height, standing on a snowy stone plaza.",
    "frost": "SCENE (grand and epic, much stronger than an ordinary courtyard): on the snowy ROOFTOP of an ancient mountain temple under a huge full moon; far below in the valley a gigantic glowing Christmas tree and strings of red lanterns; snow whirling around her in a spiral. Wider shot: she is full body and occupies about 60 percent of the image height.",
    "nightrose": "SCENE (grand and epic, much stronger than an ordinary chapel): inside a vast GOTHIC CATHEDRAL at midnight, moonlight pouring through a huge rose window, rows of tall candles, a gigantic Christmas tree hung with black, crimson and silver ornaments, snow drifting in through a broken part of the rose window. Wider shot: she is full body and occupies about 60 percent of the image height.",
}
POSE_LEG = {
    "fletcher": "POSE (different from reference image 3): she stands front-facing with the rifle held diagonally across her body with both hands, cape and drill ringlets blowing in the wind, looking at the viewer with a proud smile.",
    "frost": "POSE (different from reference image 3): she stands poised in a calm one-leg crane stance on the roof ridge, one palm raised forward, the other hand drawn back, ponytail and sash ribbons flowing in the wind.",
    "nightrose": "POSE (different from reference image 3): she stands front-facing in the cathedral aisle, holding the silver candlestick up near her face, the other hand gathering her cape, the cape spreading behind her.",
}
# ---- 12-01 补：柳柳、哈妮；凌霜稀有 v2 换姿势（v1 高踢腿脚尖顶出卡框）----
CN.update({"liuliu": "柳柳", "hani": "哈妮"})
STYLE.update({"liuliu": "style_liuliu_face1_noframe.png", "hani": "style_liuliu_face1_noframe.png"})
ID.update({
    "liuliu": "long wavy SILVER-WHITE hair with a thin braided circlet, bright blue eyes with dark lashes, fair skin, red lips, elegant graceful lady",
    "hani": "long straight very pale BLONDE hair, a circlet of small leaves on her head, blue-green eyes, fair skin, gentle warm smile; her companion is exactly ONE small red squirrel",
})
OUT["liuliu"] = {
    "common": "OUTFIT (new original design): a burgundy chunky cable-knit high-neck long-sleeve sweater dress to the knee, a long cream knit cardigan, dark opaque thick tights, fluffy short boots. POSE: seated sideways in a cosy armchair by the window, legs tucked, both hands holding a mug of hot cocoa, warm soft smile. SCENE: a cosy wooden cabin living room at night, a fireplace hung with Christmas stockings, a decorated Christmas tree, falling snow outside the window, warm firelight.",
    "rare": "OUTFIT (new original design, SNOW-AND-GOLD CHRISTMAS BANQUET GOWN): a long ivory-white satin gown with long sleeves and gold-thread holly embroidery, a white fur stole over her shoulders, a delicate gold tiara set with small rubies, ruby drop earrings. She holds exactly ONE small golden bell. POSE: full body, gracefully twirling in a dance, the skirt flaring out, looking back over her shoulder at the viewer.",
}
OUT["hani"] = {
    "common": "OUTFIT (new original design): a short moss-green wool hooded capelet (hood down), a red high-neck knit sweater, a brown tartan knee-length skirt, dark opaque thick tights, brown leather boots, a chestnut knit beanie. Exactly ONE small red squirrel wearing a tiny red scarf sits on her shoulder. POSE: three-quarter view, walking out of a cabin door, one arm carrying a wicker basket of pinecones and gingerbread cookies, the other hand waving, cheerful smile. SCENE: a snowy forest cabin at dusk, string lights and a pine wreath on the eaves, snow-covered pine trees, gentle snowfall.",
    "rare": "OUTFIT (new original design, HOLLY SPRITE CHRISTMAS GOWN): a long deep crimson velvet gown with long sleeves, gold-thread holly and pine-branch embroidery, white fur trim on the hem and a short white fur shoulder cape, a circlet of holly leaves and red berries in her hair. Exactly ONE small red squirrel wearing a tiny Santa hat sits on her shoulder. POSE: full body, standing on tiptoe, one arm raised high holding exactly ONE glowing star-shaped lantern, the other hand lifting her skirt slightly, joyful smile.",
}
SCENE_RARE.update({
    "liuliu": "SCENE: a golden Christmas ballroom, a tall decorated Christmas tree, crystal chandeliers, warm candle light, snow outside tall arched windows.",
    "hani": "SCENE: a snowy forest clearing at night, pine trees decorated with ribbons and string lights, warm lantern glow on the snow.",
})
SCENE_LEG.update({
    "liuliu": "SCENE (grand and epic, much stronger than a ballroom): a crystal ice palace on a frozen lake at night under a vivid green-and-violet aurora, a gigantic glowing Christmas tree in the middle of the lake, reflections on the ice, heavy snowfall. Wider shot: she is full body and occupies about 60 percent of the image height.",
    "hani": "SCENE (grand and epic, much stronger than a clearing): a snowy enchanted forest at night, a gigantic ancient tree decorated as a Christmas tree hung with hundreds of glowing lanterns, floating golden light motes, an aurora in the sky. Wider shot: she is full body and occupies about 60 percent of the image height.",
})
POSE_LEG.update({
    "liuliu": "POSE (different from reference image 3): she stands front-facing on the ice, one hand raising the golden bell, the other gathering the fur stole, gentle smile, hair and stole drifting in the wind.",
    "hani": "POSE (different from reference image 3): she stands front-facing, holding the glowing star lantern in front of her with both hands, the squirrel on her shoulder, looking at the viewer with a warm smile.",
})
OUT_V2_FROST_RARE = OUT["frost"]["rare"].replace(
    "POSE: full body, powerful high side kick, coat tails and sash ribbons flying, fierce focused expression.",
    "POSE: full body, a low wide martial stance facing three-quarter, one palm thrust forward at shoulder height, the other fist drawn back at the waist, both feet planted on the ground, the whole body including hands and feet stays well inside the frame, coat tails and sash ribbons flying, fierce focused expression.")
if "--frost-v2" in sys.argv:
    OUT["frost"]["rare"] = OUT_V2_FROST_RARE

TAIL = ("Adult woman in her early-to-mid 20s, smooth skin, no wrinkles. Fully clothed and modestly covered. Exactly ONE of each prop mentioned, no extra weapons. "
        "Hands: exactly five fingers each, clear thumbs, no fused fingers. "
        "COMPOSITION: vertical 2:3 portrait, FULL-BLEED illustration, absolutely NO border, NO frame, NO card edge, NO ornamental frame; keep the face in the upper third; "
        "keep the outer 7 percent margin on every side free of important details (a decorative card frame will be overlaid later) and keep the bottom-center 12 percent area plain background (a nameplate will be overlaid). "
        "Absolutely NO text, NO letters, NO words, NO logos anywhere. No pumpkins.")
STYLE_HEAD = ("Same painting style as reference image 2: X3 memorial card illustration, semi-realistic painterly 2D game art, rich cinematic lighting, "
              "detailed fabric and material rendering, deep atmospheric background. ")


def prompt(h, tier):
    idp = "The woman's face, hairstyle, hair colour and identity must match reference image 1 exactly: " + ID[h] + ". "
    if tier == "common":
        return STYLE_HEAD + idp + "Do NOT copy the outfit, pose or scene of any reference image; reference image 2 is for painting style ONLY. " + OUT[h]["common"] + " " + TAIL
    if tier == "rare":
        return STYLE_HEAD + idp + "Do NOT copy the outfit, pose or scene of any reference image; reference image 2 is for painting style ONLY. " + OUT[h]["rare"] + " " + SCENE_RARE[h] + " " + TAIL
    outfit = OUT[h]["rare"].split("POSE:")[0].replace("OUTFIT (new original design, ", "OUTFIT (").strip()
    return (STYLE_HEAD + idp + "Reference image 3 shows HER OUTFIT: reproduce that outfit EXACTLY (same garments, colours, trims, accessories and prop) but do NOT copy its pose or background. Reference image 2 is for painting style ONLY. "
            + outfit + " " + POSE_LEG[h] + " " + SCENE_LEG[h] + " " + TAIL)


def write(h, tier, tag):
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    tid = f"{ts}-{secrets.token_hex(2)}"
    refs = [os.path.join(REFS, f"head_{h}.png"), os.path.join(REFS, STYLE[h])]
    if tier == "legend":
        refs.append(os.path.join(BASE, CN[h], "_稀有_art.png"))
    tn = {"common": "普通", "rare": "稀有", "legend": "传说"}[tier]
    task = {
        "schema_version": 1, "task_id": tid, "status": "pending", "type": "general",
        "user_prompt": f"X3 圣诞收藏卡英雄主题一期 {CN[h]} {tn}卡 卡面原画（无框满版，主 agent 本地套框）",
        "goal": "人物脸与身份和原英雄一致、服装为新原创圣诞设计、画风对齐现役纪念卡 face1；无框无字，可本地套框成 680x1024 卡面",
        "params": {
            "model": "muse", "aspect_ratio": "portrait_2_3", "prompt": prompt(h, tier), "reference_images": refs,
            "output_dir": AIO, "output_filename": f"{h}_{tier}{tag}.png", "postprocess": "none",
            "notes": ("Postprocess: NONE - do NOT run remove_background/verify_transparency (solid full-bleed illustration). "
                      "Generate with model muse, aspect_ratio portrait_2_3, all reference_images in order. Download ALL returned images into output_dir "
                      "(keep both if 2 are returned, second gets suffix _alt1). If rejected by the content gate, report the error text and stop; do NOT use rescue.suggested. "
                      "All temp files in scratchpad/<task_id>/ only, no fixed shared filenames; print first 120 chars of prompt + ref names before submit. "
                      "Write params._grfal_task_id immediately after submit; never submit twice. After submitting, hand back with TASK_DONE <id> pending_poll <grfal_id>; the main agent polls and downloads."),
        },
        "started_at": None, "finished_at": None,
        "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
        "error": None, "retry_count": 0, "created_by": "main-agent",
    }
    with open(os.path.join(TASKS, tid + ".json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(task, ensure_ascii=False, indent=2))
    print(tid, h, tier, tag)
    time.sleep(1.1)


if __name__ == "__main__":
    tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else ""
    tag = ("_" + tag) if tag else ""
    for t in sys.argv[1].split(","):
        for h in sys.argv[2].split(","):
            write(h, t, tag)

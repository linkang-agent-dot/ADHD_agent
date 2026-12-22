import json, datetime, secrets, pathlib, time

SKILL = pathlib.Path(r"C:\Users\linkang\.claude\skills\x3-media")
REF = SKILL / "state" / "tmp" / "bf_actv_20261026"
KB = pathlib.Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五活动图标背景_20261026\候选_raw")

def r(n):
    return str(REF / n)

THEME = ("Theme = Black Friday luxury shopping night (glossy black lacquer and black marble, polished gold trim, "
         "gold ribbons, blank gold price tags) COMBINED WITH Thanksgiving harvest (golden-orange pumpkins WITHOUT faces, "
         "amber and red maple leaves, golden wheat ears, cornucopia). "
         "STRICTLY NO Halloween elements: no jack-o-lantern faces, no bats, no ghosts, no witch hats, no spooky castle, no purple. ")
NOTEXT = "Absolutely NO text, NO letters, NO numbers, NO words anywhere; tags and signs are blank. "

ICON_STYLE = ("Mobile strategy game ACTIVITY ENTRY ICON. Match the rendering style of the reference icons exactly: "
              "semi-realistic hand-painted cartoon 3D look, chunky readable silhouette, a thin warm golden glowing outline around the whole object, "
              "rich but not candy-plastic colors, strong highlights. ONE SINGLE icon object, centered, filling about 90 percent of the frame, "
              "do NOT generate multiple icons or a grid. Background: plain solid flat magenta #FF00FF, NOT transparent, NOT checkerboard, "
              "no ground shadow, no magenta color used anywhere inside the object. ")

BG_STYLE = ("Mobile strategy game activity panel BACKGROUND illustration, opaque full-bleed painting (no transparency, no frame, no border). "
            "Match the painterly semi-realistic rendering, depth of field and lighting of the reference backgrounds; use the second reference "
            "only for its black-and-gold luxury palette and materials, do NOT copy its oval frame or layout. "
            "Keep all important subjects in the upper 70 percent of the image; the bottom 25 percent is a calmer darker ground area "
            "(it will be faded out by the UI). No people unless stated. ")

ICON_NOTES = ("ICON 类（透明件）。生图用品红幕 #FF00FF 实底；本批由主 agent 本地做品红抠图+去溢色+缩放，"
              "worker 只需提交生成并交回 grfal_task_id（若能直接完成下载也可，下载原图到 output_dir，保留全部返图 _alt1，不做 resize）。"
              "所有临时文件放 scratchpad\\<task_id>\\ 子目录、禁固定文件名；提交前打印 prompt 前 120 字 + 参考图名核对。")
BG_NOTES = ("实底背景图，禁跑 remove_background / verify_transparency。只提交生成并交回 grfal_task_id（若能直接完成就下载原图到 output_dir，"
            "保留全部返图 _alt1，不做 resize，后处理由主 agent 做）。"
            "所有临时文件放 scratchpad\\<task_id>\\ 子目录、禁固定文件名；提交前打印 prompt 前 120 字 + 参考图名核对。")

T = []
def icon(target, var, desc, anchor):
    T.append(dict(target=target, var=var, kind="icon", aspect="1:1",
                  refs=[r(f"img_Activity_halloween_{target}.png"), r(anchor), r("img_Activity_bf_box_elina_icon.png")],
                  prompt=ICON_STYLE + "The FIRST reference is the COMPOSITION reference: copy its object layout, angle and proportions, but replace its theme. "
                         "The second and third references are STYLE references for this festival (only style and black-gold palette, do not copy their objects). "
                         + THEME + desc + " " + NOTEXT))

def bg(target, var, desc, refs, aspect="1:1", style=BG_STYLE, kind="bg"):
    T.append(dict(target=target, var=var, kind=kind, aspect=aspect, refs=refs,
                  prompt=style + "The FIRST reference is the COMPOSITION reference: keep its camera angle, layout of foreground/midground/background and "
                         "where the main subject sits, but completely re-theme it. " + THEME + desc + " " + NOTEXT))

# ---- icons ----
icon("icon_6", "A", "Subject: copy the first reference layout - a festive object tilted at upper-right, and a pair of bright green left/right exchange arrows "
     "(one pointing left, one pointing right, stacked) at lower-left overlapping it. The festive object = a glossy black shopping bag with gold trim, "
     "gold rope handles, a blank gold price tag hanging from the handle, a red maple leaf and two wheat ears tucked into the bag.",
     "img_Activity_Thanksgiving_icon_6.png")
icon("icon_6", "B", "Subject: copy the first reference layout - a festive object tilted at upper-right, and a pair of bright green left/right exchange arrows "
     "at lower-left overlapping it. The festive object = a black lacquer gift box wrapped with a wide gold satin ribbon and a big gold bow, "
     "a small golden pumpkin and a maple leaf on its lid.",
     "img_Activity_Thanksgiving_icon_6.png")
icon("icon_1", "A", "Subject: copy the first reference - a big round golden-orange harvest pumpkin (smooth, NO face carved) sitting on top of an overflowing "
     "heap of shiny gold coins, coins spilling around its base, a glossy black gift box with gold ribbon leaning on its side, one sparkle highlight.",
     "img_Activity_Thanksgiving_icon_1.png")
icon("icon_1", "B", "Subject: a black lacquer treasure chest with heavy gold trim, lid half open with warm golden glow, sitting on an overflowing heap of gold coins, "
     "a golden-orange pumpkin (no face) and red maple leaves beside it, a blank gold price tag hanging on the chest. Overall silhouette round and compact like the first reference.",
     "img_Activity_Thanksgiving_icon_1.png")
icon("icon_4", "A", "Subject: copy the first reference - a golden trophy cup with two large handles standing on a stepped pedestal. The cup body is a ribbed golden "
     "pumpkin shape (no face) with a green-gold stem on top; the pedestal is glossy black lacquer with polished gold bands.",
     "img_Activity_Thanksgiving_icon_4.png")
icon("icon_4", "B", "Subject: a golden trophy cup with two large handles on a stepped pedestal; the cup has a black enamel band with a raised gold maple-leaf emblem, "
     "golden wheat ears wrapping around the stem, pedestal black marble with gold trim. Same upright proportions as the first reference.",
     "img_Activity_Thanksgiving_icon_4.png")
icon("voyage_bp_icon", "A", "Subject: copy the first reference - an eight-pointed compass-star medallion with long polished gold spikes; inner ring black enamel with gold rim; "
     "in the center a glowing golden-orange harvest pumpkin (NO face); on the left and right sides two wing-like fans made of amber and red maple leaves "
     "(replacing the bat wings of the reference).",
     "img_Activity_icon_Monopoly_blackfriday.png")
icon("voyage_bp_icon", "B", "Subject: an eight-pointed compass-star medallion with polished gold spikes and a black enamel inner ring; in the center a small black gift box "
     "with a gold bow, glowing; on the left and right sides two wing-like fans made of golden wheat sheaves. Same wide symmetric silhouette as the first reference.",
     "img_Activity_icon_Monopoly_blackfriday.png")
icon("icon_5", "A", "Subject: copy the first reference layout - a big golden-orange harvest pumpkin (NO face) with a green stem sitting on a tilted dark wooden board at upper-left, "
     "and a big glossy BLACK jigsaw puzzle piece with thick gold edging overlapping it at lower-right.",
     "img_Activity_Thanksgiving_icon_5.png")
icon("icon_5", "B", "Subject: copy the first reference layout - a golden cornucopia horn overflowing with small pumpkins, apples and wheat at upper-left on a tilted board, "
     "and a big polished GOLD jigsaw puzzle piece with a black enamel inlay overlapping it at lower-right.",
     "img_Activity_Thanksgiving_icon_5.png")

# ---- 540x500 backgrounds ----
BF = r("img_Activity_voyage_blackfriday_bg_elysia.png")
bg("bg_3", "A", "Scene: copy the first reference - stone balcony balustrade in the lower-left foreground; a table at center-right draped with a cloth; on it a large open "
   "treasure chest overflowing with gold coins and lit candles; a big glowing full moon at upper-center; a distant skyline on the left. Re-theme: the tablecloth is black velvet "
   "with gold embroidered hem, the chest is glossy black lacquer with gold trim, around it black shopping bags and black gift boxes with gold ribbons, golden pumpkins and maple leaves; "
   "deep navy night sky with a golden full moon, in the distance an elegant illuminated luxury shopping avenue with warm gold lights; drifting autumn leaves.",
   [r("img_Activity_halloween_bg_3.png"), BF, r("img_Activity_Thanksgiving_bg_3.png")])
bg("bg_3", "B", "Scene: copy the first reference - balcony balustrade lower-left foreground, a cloth-draped table at center-right with a big open treasure chest of gold coins, "
   "candles, moon at upper-center. Re-theme to a WARM harvest twilight: amber-and-rose dusk sky with a pale golden moon, a black-and-gold chest, tablecloth deep burgundy with gold fringe, "
   "harvest pumpkins, wheat sheaves, apples and black gift boxes with gold bows around the chest, autumn maple branches framing the top-left, distant warm lights of a harvest town.",
   [r("img_Activity_halloween_bg_3.png"), BF, r("img_Activity_Thanksgiving_bg_3.png")])
bg("bg_14", "A", "Scene: copy the first reference - a misty evening market village street seen from slightly above: rows of wooden stalls and tents receding to the left, "
   "candles and lanterns, an autumn tree framing the upper right, glowing moon at top. Re-theme: stalls with black-and-gold striped awnings and gold lantern strings, "
   "stalls stacked with pumpkins, wheat bundles, apples, black shopping bags and gift boxes with gold ribbons; sky deep blue fading to warm amber near the horizon; soft mist and depth of field.",
   [r("img_Activity_halloween_bg_14.png"), BF, r("img_Activity_Thanksgiving_bg_3.png")])
bg("bg_14", "B", "Scene: copy the first reference - a misty market village street with stalls receding to the left, an autumn maple tree upper right, moon at top. Re-theme: "
   "elegant boutique shopfronts with black marble facades and glowing gold windows, gold lantern strings, shopping bags and gift boxes piled at the doorsteps, harvest pumpkins "
   "and wheat at the stalls, red and amber maple leaves falling, navy night sky.",
   [r("img_Activity_halloween_bg_14.png"), BF, r("img_Activity_Thanksgiving_bg_3.png")])
bg("bg_17", "A", "Scene: copy the first reference - in the center a tall glowing PYRAMID stack sitting on a cloth-draped table in a festival street at night, a large tree trunk on the left, "
   "string lights, shopfronts on the right, fallen leaves on the ground. Re-theme: the pyramid is made of golden-orange harvest pumpkins (NO faces) mixed with black gift boxes "
   "with gold ribbons, glowing warm; the table cloth is black velvet with gold fringe; golden crescent moon in a navy sky; gold lantern strings; red maple leaves on the ground.",
   [r("img_Activity_halloween_bg_17.png"), BF, r("img_Activity_Thanksgiving_bg_3.png")])
bg("bg_17", "B", "Scene: copy the first reference - a tall glowing pyramid stack on a draped table in the center of a festival street, tree on the left, shopfronts on the right. "
   "Re-theme: the pyramid is a towering stack of black-and-gold gift boxes and shopping bags crowned with a big golden pumpkin, gold coins spilling at the base, "
   "table draped in deep burgundy with gold trim, wheat sheaves and pumpkins around the table, warm amber twilight sky, falling maple leaves.",
   [r("img_Activity_halloween_bg_17.png"), BF, r("img_Activity_Thanksgiving_bg_3.png")])
bg("bg_8", "A", "Scene: copy the first reference - a festive banquet hall: a long table with food and candles across the middle, blurred party guests and tall gothic windows "
   "in the background, and ONE woman standing at the RIGHT side of the frame, framed from head to upper thigh, turned slightly toward the viewer, smiling, holding a crystal glass of red "
   "wine in her raised right hand. The woman is the character in the THIRD reference: copy exactly her face, long silver-white hair, silver crescent diadem and her navy-blue-and-silver "
   "moon-goddess gown; fully clothed and modestly covered; NO bow, no weapon. Re-theme the hall as a Black Friday Thanksgiving gala: roast turkey, golden pumpkins, grapes, "
   "black-and-gold table decorations, gold candelabras, warm golden light.",
   [r("img_Activity_halloween_bg_8.png"), BF, r("Role_F_47_Skin03.png")],
   style=BG_STYLE.replace("No people unless stated. ", ""))
bg("bg_8", "B", "Scene: copy the first reference camera and layout but WITHOUT any foreground character: a festive banquet hall, long table across the middle with roast turkey, "
   "golden pumpkins, grapes, pies, gold candelabras and black-and-gold gift boxes; tall arched windows and blurred elegant guests in the background; on the RIGHT side "
   "a black velvet curtain with gold tassels and a golden goblet on a pedestal stand in sharp focus. Warm golden candlelight.",
   [r("img_Activity_halloween_bg_8.png"), BF, r("img_Activity_Thanksgiving_bg_7.png")])

# ---- preorder 984x672 cutout ----
PRE_STYLE = ("Mobile strategy game promotional CUTOUT illustration of a city skin building, semi-realistic hand-painted cartoon 3D style. "
             "Background: plain solid flat magenta #FF00FF everywhere around and above the building (it will be cut out), NOT transparent, NOT checkerboard, "
             "no magenta used inside the building. ")
bg("bg1", "A", "Subject: copy the first reference composition - one big building centered, filling the full height, seen from a slightly low front three-quarter angle, its windows glowing; "
   "large props in the lower-left and lower-right foreground corners. The building = the harvest temple from the SECOND reference (white-and-gold marble Greek temple, columns, triangular pediment "
   "with a golden wheat emblem, a golden harvest goddess statue holding a wheat sheaf at the entrance, stone stairs, braziers with flames, autumn trees) - keep its design, "
   "add Black Friday luxury touches: black marble stair accents, gold trim, gold lanterns, warm golden light pouring from the interior. "
   "Foreground corners: big piles of golden-orange pumpkins (NO faces), wheat bundles, red maple leaves and black gift boxes with gold bows. A few golden autumn leaves flying near the roof.",
   [r("img_Activity_halloween_bg1.png"), r("Homeland_thanksgiving.png"), r("img_Activity_bf_visit_bg.png")], aspect="3:2", style=PRE_STYLE, kind="pre")
bg("bg1", "B", "Subject: copy the first reference composition - one big building centered filling the full height, front three-quarter view, glowing windows, props in both lower corners. "
   "The building = a BLACK-AND-GOLD night version of the harvest temple from the SECOND reference: black marble columns with polished gold capitals, gold pediment with a wheat emblem, "
   "golden goddess statue with a wheat sheaf, golden light glowing between the columns, gold lantern posts. Foreground corners: harvest pumpkins (NO faces), cornucopia overflowing with fruit, "
   "wheat sheaves and black gift boxes with gold bows.",
   [r("img_Activity_halloween_bg1.png"), r("Homeland_thanksgiving.png"), r("img_Activity_bf_visit_bg.png")], aspect="3:2", style=PRE_STYLE, kind="pre")

out = []
for t in T:
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    tid = f"{ts}-{secrets.token_hex(2)}"
    od = KB / f"{t['target']}"
    od.mkdir(parents=True, exist_ok=True)
    fname = f"bf_{t['target']}_{t['var']}_raw.png"
    task = {
        "schema_version": 1, "task_id": tid, "status": "pending",
        "type": "activity_icon" if t["kind"] == "icon" else "general",
        "user_prompt": f"X3 黑五+感恩节：替换万圣 {t['target']} 的新图候选 {t['var']}",
        "goal": f"替换 DK_img_Activity_halloween_{t['target']} 的黑五+感恩节新图候选{t['var']}；构图对齐万圣原件，只换主题元素，风格贴 X3 现役件",
        "params": {
            "model": "gpt", "aspect_ratio": t["aspect"], "prompt": t["prompt"],
            "reference_images": t["refs"], "output_dir": str(od), "output_filename": fname,
            "postprocess": "none",
            "notes": ICON_NOTES if t["kind"] in ("icon", "pre") else BG_NOTES,
        },
        "started_at": None, "finished_at": None,
        "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
        "error": None, "retry_count": 0, "created_by": "main-agent",
    }
    (SKILL / "state" / "tasks" / f"{tid}.json").write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
    out.append((tid, t["target"], t["var"]))
    time.sleep(1.05)
json.dump(out, open(pathlib.Path(__file__).with_name("tasks_index.json"), "w"), indent=1)
for o in out: print(*o)

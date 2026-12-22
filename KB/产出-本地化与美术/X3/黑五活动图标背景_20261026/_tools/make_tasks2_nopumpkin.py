# 第二轮：全套禁南瓜（用户 10-26 反馈：南瓜与万圣撞）。变体名 C/D，避免与第一轮 A/B 混淆。
# 万圣原件含大量南瓜灯，不再作为参考图喂给模型（防止抄回南瓜），构图改为文字描述。
import json, datetime, secrets, pathlib, time

SKILL = pathlib.Path(r"C:\Users\linkang\.claude\skills\x3-media")
REF = SKILL / "state" / "tmp" / "bf_actv_20261026"
KB = pathlib.Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五活动图标背景_20261026\候选_raw")

def r(n):
    return str(REF / n)

NOPUMP = ("ABSOLUTE RULE: no pumpkins, no jack-o'-lantern, no gourds, no squash of any kind, no pumpkin-shaped boxes, "
          "no pumpkin patterns, nothing round and orange; no bats, no ghosts, no witches, no purple. ")
THEME = ("Theme = Black Friday luxury shopping (glossy black lacquer and black marble, polished gold trim, gold satin ribbons and bows, "
         "blank gold price tags, black shopping bags) COMBINED WITH Thanksgiving harvest expressed ONLY through: red and amber maple leaves, "
         "golden wheat ears, a golden cornucopia horn, autumn fruits (red apples, purple grapes, pomegranates, pears), turkey tail feathers, "
         "candles and warm golden autumn light. " + NOPUMP)
NOTEXT = "Absolutely NO text, NO letters, NO numbers, NO words anywhere; tags and signs are blank. "

ICON_STYLE = ("Mobile strategy game ACTIVITY ENTRY ICON. Match the rendering style of the reference icons exactly: "
              "semi-realistic hand-painted cartoon 3D look, chunky readable silhouette, a thin warm golden glowing outline around the whole object, "
              "rich but not candy-plastic colors, strong highlights. ONE SINGLE icon object, centered, filling about 90 percent of the frame, "
              "do NOT generate multiple icons or a grid. Background: plain solid flat magenta #FF00FF, NOT transparent, NOT checkerboard, "
              "no ground shadow, no magenta color used anywhere inside the object. The references are STYLE references only. ")

BG_STYLE = ("Mobile strategy game activity panel BACKGROUND illustration, opaque full-bleed painting (no transparency, no frame, no border), "
            "square-ish composition. Match the painterly semi-realistic rendering, depth of field and lighting of the reference backgrounds; "
            "use the references only for palette, materials and rendering, do NOT copy their oval frames or layouts. "
            "Keep all important subjects in the upper 70 percent; the bottom 25 percent is a calmer darker ground area (it will be faded out by the UI). ")

ICON_NOTES = ("ICON 类（透明件）。生图用品红幕 #FF00FF 实底；主 agent 本地做品红抠图+去溢色+缩放，"
              "worker 只需提交生成并交回 grfal_task_id（若能直接完成下载也可，下载原图到 output_dir，保留全部返图 _alt1，不做 resize）。"
              "所有临时文件放 scratchpad\\<task_id>\\ 子目录、禁固定文件名；提交前打印 prompt 前 120 字 + 参考图名核对。")
BG_NOTES = ("实底背景图，禁跑 remove_background / verify_transparency。只提交生成并交回 grfal_task_id（若能直接完成就下载原图到 output_dir，"
            "保留全部返图 _alt1，不做 resize，后处理由主 agent 做）。"
            "所有临时文件放 scratchpad\\<task_id>\\ 子目录、禁固定文件名；提交前打印 prompt 前 120 字 + 参考图名核对。")

T = []
STY = [r("img_Activity_bf_box_elina_icon.png"), r("img_Activity_bf_elysia_pack_icon.png")]

def icon(target, var, desc, anchor):
    T.append(dict(target=target, var=var, kind="icon", aspect="1:1", refs=[r(anchor)] + STY,
                  prompt=ICON_STYLE + THEME + desc + " " + NOPUMP + NOTEXT))

def bg(target, var, desc, refs, aspect="1:1", style=BG_STYLE, kind="bg"):
    T.append(dict(target=target, var=var, kind=kind, aspect=aspect, refs=refs,
                  prompt=style + THEME + desc + " " + NOPUMP + NOTEXT))

ARROWS = "Layout: the festive object sits tilted at the UPPER-RIGHT, and a pair of bright green exchange arrows (one pointing left, one pointing right, stacked) sits at the LOWER-LEFT overlapping it - same layout as the first reference. "
icon("icon_6", "C", ARROWS + "Festive object = a glossy black shopping bag with gold trim and gold rope handles, a blank gold price tag hanging from the handle, red maple leaves and golden wheat ears sticking out of the bag.",
     "img_Activity_Thanksgiving_icon_6.png")
icon("icon_6", "D", ARROWS + "Festive object = a black lacquer gift box wrapped with a wide gold satin ribbon and a big gold bow, a sprig of red maple leaves and a shiny red apple tucked under the bow.",
     "img_Activity_Thanksgiving_icon_6.png")
icon("icon_1", "C", "Subject: a compact round pile - a golden cornucopia horn overflowing with red apples, purple grapes and a pomegranate, resting on a big overflowing heap of shiny gold coins, a small black gift box with gold ribbon leaning on the side, red maple leaves around the base.",
     "img_Activity_Thanksgiving_icon_1.png")
icon("icon_1", "D", "Subject: a compact round pile - a black shopping bag and a black gift box with gold bows standing on a big overflowing heap of shiny gold coins, coins spilling out of the bag, a fan of golden wheat and red maple leaves behind them.",
     "img_Activity_Thanksgiving_icon_1.png")
icon("icon_4", "C", "Subject: a golden trophy cup with two large curved handles standing on a stepped pedestal; the cup has a black enamel band with a raised gold maple-leaf emblem, golden wheat ears wrapping the stem, pedestal glossy black marble with gold bands. Upright proportions like the first reference. Nothing else around it.",
     "img_Activity_Thanksgiving_icon_4.png")
icon("icon_4", "D", "Subject: a golden trophy cup with two large handles on a black-and-gold stepped pedestal, a fan of brown-and-gold turkey tail feathers spreading behind the cup like a crown, a few red maple leaves at the foot of the pedestal.",
     "img_Activity_Thanksgiving_icon_4.png")
icon("voyage_bp_icon", "C", "Subject: a wide symmetric medal: an eight-pointed compass star with long polished gold spikes, inner ring of black enamel with a gold rim, in the center a large raised golden MAPLE LEAF emblem glowing; on the left and right sides two wing-like fans made of red and amber maple leaves.",
     "img_Activity_icon_Monopoly_blackfriday.png")
icon("voyage_bp_icon", "D", "Subject: a wide symmetric medal: an eight-pointed compass star with polished gold spikes and a black enamel inner ring; in the center a small black gift box with a gold bow; on the left and right sides two wing-like fans made of golden wheat sheaves. Nothing at the bottom except the spike.",
     "img_Activity_icon_Monopoly_blackfriday.png")
PUZ = "Layout like the first reference: a festive object on a tilted dark wooden board at the UPPER-LEFT, and a big jigsaw puzzle piece overlapping it at the LOWER-RIGHT. "
icon("icon_5", "C", PUZ + "Festive object = a golden cornucopia horn overflowing with red apples, purple grapes and wheat. Puzzle piece = glossy BLACK with thick gold edging.",
     "img_Activity_Thanksgiving_icon_5.png")
icon("icon_5", "D", PUZ + "Festive object = a black gift box with a gold bow and a cluster of red maple leaves. Puzzle piece = polished GOLD with a black enamel inlay showing a small maple leaf.",
     "img_Activity_Thanksgiving_icon_5.png")

BF = r("img_Activity_voyage_blackfriday_bg_elysia.png")
TG3 = r("img_Activity_Thanksgiving_bg_3.png")
bg("bg_3", "C", "Composition: a stone balcony balustrade runs across the lower-left foreground; a long table at center-right draped in black velvet with gold embroidered hem; on it a large open black-lacquer treasure chest with gold trim overflowing with gold coins, lit candles, black shopping bags and black gift boxes with gold ribbons, a golden cornucopia spilling red apples and grapes, red maple leaves; a big glowing golden full moon at upper-center in a deep navy night sky; on the left in the distance an elegant illuminated luxury shopping avenue with warm gold lights; drifting maple leaves.",
   [BF, TG3])
bg("bg_3", "D", "Composition: a stone balcony balustrade across the lower-left foreground; a table at center-right draped in deep burgundy velvet with gold fringe holding a big open black-and-gold treasure chest of gold coins, tall candles, silver platters of red apples, grapes and pomegranates, wheat sheaves and black gift boxes with gold bows; warm amber-and-rose harvest dusk sky with a pale golden moon at upper-center; maple branches framing the top-left; distant warm town lights.",
   [BF, TG3])
bg("bg_14", "C", "Composition: a misty evening market street seen from slightly above, rows of wooden stalls with black-and-gold striped awnings receding to the left, gold lantern strings, stalls piled with red apples, pears, grapes, wheat bundles, black shopping bags and gift boxes with gold ribbons; a red maple tree framing the upper right; moon at the top; deep blue sky fading to warm amber at the horizon; soft mist and depth of field; slightly moody and dim.",
   [BF, TG3])
bg("bg_14", "D", "Composition: a misty evening street of elegant boutique shopfronts receding to the left, black marble facades with glowing gold windows, gold lantern strings, black shopping bags and gift boxes piled at the doorsteps, crates of red apples and wheat bundles at the stalls; a red maple tree upper right; maple leaves falling; navy night sky with moon; slightly moody and dim.",
   [BF, TG3])
bg("bg_17", "C", "Composition: in the CENTER a tall glowing PYRAMID stack sitting on a cloth-draped table in a festival street at night; a large maple tree trunk on the left; string lights and shopfronts on the right; fallen maple leaves on the ground. The pyramid = a towering stack of black gift boxes with gold ribbons and black shopping bags, crowned by a big gold bow; the table cloth is black velvet with gold fringe; golden crescent moon in a navy sky.",
   [BF, TG3])
bg("bg_17", "D", "Composition: in the CENTER a tall glowing PYRAMID on a cloth-draped table in a festival street; maple tree on the left; shopfronts on the right. The pyramid = a tiered golden fruit tower piled with red apples, pomegranates, pears and purple grapes, wheat sheaves around it and a golden cornucopia at its foot; table draped in deep burgundy with gold trim; black gift boxes around the table; warm amber twilight sky; falling maple leaves.",
   [BF, TG3])
bg("bg_8", "C", "Composition: a festive banquet hall: a long table across the middle with a roast turkey, red apples, purple grapes, pies, gold candelabras and black-and-gold decorations; blurred elegant guests and tall gothic windows in the background; and ONE woman standing at the RIGHT side of the frame, framed from head to upper thigh, turned slightly toward the viewer, smiling, holding a crystal glass of red wine in her raised hand. The woman is the character in the THIRD reference: copy exactly her face, long silver-white hair, silver crescent diadem and her navy-blue-and-silver moon-goddess gown; fully clothed and modestly covered; no bow, no weapon. Warm golden candlelight.",
   [BF, r("img_Activity_Thanksgiving_bg_7.png"), r("Role_F_47_Skin03.png")])
bg("bg_8", "D", "Composition with NO foreground character: a festive banquet hall, long table across the middle with a roast turkey, red apples, purple grapes, pomegranates, pies, gold candelabras and black-and-gold gift boxes; tall arched windows and blurred elegant guests in the background; on the RIGHT side a black velvet curtain with gold tassels and a golden goblet on a pedestal stand in sharp focus. Warm golden candlelight.",
   [BF, r("img_Activity_Thanksgiving_bg_7.png")])

PRE_STYLE = ("Mobile strategy game promotional CUTOUT illustration of a city skin building, semi-realistic hand-painted cartoon 3D style. "
             "Background: plain solid flat magenta #FF00FF everywhere around and above the building (it will be cut out), NOT black, NOT transparent, "
             "NOT checkerboard, no glow halo into the background, no magenta used inside the building. ")
bg("bg1", "C", "Composition: one big building centered, filling the full height, slightly low front three-quarter view, its interior glowing; large props in the lower-left and lower-right foreground corners. The building = the harvest temple from the FIRST reference (white-and-gold marble Greek temple, columns, triangular pediment with a golden wheat emblem, golden harvest goddess statue holding a wheat sheaf, stone stairs, braziers with flames, red and amber maple trees) - keep its design, add Black Friday touches: black marble stair accents, gold trim, gold lanterns. Foreground corners: golden cornucopias overflowing with red apples and grapes, wheat bundles, red maple leaves and black gift boxes with gold bows.",
   [r("Homeland_thanksgiving.png"), r("img_Activity_bf_visit_bg.png")], aspect="3:2", style=PRE_STYLE, kind="pre")
bg("bg1", "D", "Composition: one big building centered filling the full height, front three-quarter view, glowing interior, props in both lower corners. The building = a BLACK-AND-GOLD night version of the harvest temple from the FIRST reference: black marble columns with polished gold capitals, gold pediment with a wheat emblem, golden goddess statue with a wheat sheaf, golden light between the columns, gold lantern posts. Foreground corners: wheat sheaves, baskets of red apples and grapes, red maple leaves and black shopping bags and gift boxes with gold bows.",
   [r("Homeland_thanksgiving.png"), r("img_Activity_bf_visit_bg.png")], aspect="3:2", style=PRE_STYLE, kind="pre")

out = []
for t in T:
    tid = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
    od = KB / t["target"]
    od.mkdir(parents=True, exist_ok=True)
    task = {
        "schema_version": 1, "task_id": tid, "status": "pending",
        "type": "activity_icon" if t["kind"] == "icon" else "general",
        "user_prompt": f"X3 黑五+感恩节（禁南瓜第二轮）：替换万圣 {t['target']} 的新图候选 {t['var']}",
        "goal": f"替换 DK_img_Activity_halloween_{t['target']} 的黑五+感恩节新图候选{t['var']}；全图不得出现任何南瓜/南瓜灯/葫芦；构图对齐万圣原件",
        "params": {"model": "gpt", "aspect_ratio": t["aspect"], "prompt": t["prompt"], "reference_images": t["refs"],
                   "output_dir": str(od), "output_filename": f"bf_{t['target']}_{t['var']}_raw.png", "postprocess": "none",
                   "notes": ICON_NOTES if t["kind"] in ("icon", "pre") else BG_NOTES},
        "started_at": None, "finished_at": None,
        "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
        "error": None, "retry_count": 0, "created_by": "main-agent",
    }
    (SKILL / "state" / "tasks" / f"{tid}.json").write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
    out.append((tid, t["target"], t["var"]))
    time.sleep(1.05)
json.dump(out, open(pathlib.Path(__file__).with_name("tasks_index2.json"), "w"), indent=1)
for o in out: print(*o)

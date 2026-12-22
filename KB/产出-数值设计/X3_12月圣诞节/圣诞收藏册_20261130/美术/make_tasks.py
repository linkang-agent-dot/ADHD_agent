# -*- coding: utf-8 -*-
"""圣诞收藏册美术：生成 x3-media task json（GRFal，model=gemini；☠用户规定不用 GPT 画图）。
用法: python make_tasks.py <key> [<key> ...]   打印 task_id；key 见 TASKS。
全部品红幕 #FF00FF（圣诞配色红绿金白蓝都远离品红；带光晕高星件不会在绿幕上混出青绿边）。
"""
import json, sys, secrets, datetime
from pathlib import Path
HERE = Path(__file__).parent
RAW = HERE / "_raw"; RAW.mkdir(exist_ok=True)
REF = HERE / "_refs_bf"
TASKDIR = Path(r"C:\Users\linkang\.claude\skills\x3-media\state\tasks")

STYLE = ("Match the attached reference images EXACTLY in art style: hand-painted semi-realistic 2D mobile-game item illustration, "
         "bold dark brown outlines, warm soft light from the upper left, rich detailed painted texture, slight three-quarter top-down view, "
         "same level of detail, saturation and finish as the references. The references are STYLE references only - do NOT copy their objects. ")
BG = ("Plain flat solid MAGENTA background #FF00FF filling the entire canvas, NOT transparent, NOT checkerboard, no gradient, "
      "no grid lines, no cell borders, no frames, no cast shadows on the background. Do NOT use magenta, hot pink or pink anywhere on the objects themselves. "
      "No people, no hands, no characters. Absolutely NO text, NO letters, NO words, NO numbers anywhere. ")
GOLD = " with a soft GOLDEN-ORANGE glow aura and a few sparkles around its outline (legendary quality)"
RED = " with a soft CRIMSON-RED glow aura and a few sparkles around its outline (mythic quality)"
GRID = ("A 3x3 grid sheet of NINE separate collectible objects on one square canvas, listed left-to-right, top-to-bottom. Each object is centered in its own cell "
        "with generous empty space around it; objects never touch each other or the canvas edge. Objects without a glow mentioned have NO glow at all. ")

BOARDS = {
 "b1": ["a festive gingerbread house with white icing on the roof edges, candy cane pillars and gumdrops, on a small plate dusted with sugar snow",
        "a chocolate yule log cake (buche de noel) with bark texture, powdered sugar and a holly sprig, on a wooden board",
        "a glass mug of steaming mulled red wine with an orange slice, star anise and cinnamon stick",
        "a dark round christmas plum pudding topped with white custard and a holly sprig, on a gold-rimmed plate",
        "a glass jar filled with red-and-white candy canes, tied with a red ribbon bow",
        "a plate of star and tree shaped sugar cookies with white icing decorations",
        "a ceramic pitcher of creamy eggnog with a filled glass beside it, nutmeg sprinkled on top",
        "a sugar-dusted christmas stollen loaf with one slice cut showing dried fruit inside",
        "a paper cone full of steaming roasted chestnuts"],
 "b2": ["a painted wooden rocking horse with a red saddle",
        "a red and green tin toy steam locomotive with one small carriage",
        "a wooden nutcracker soldier figure with a red coat and a tall black hat",
        "a painted wooden spinning top with red and gold stripes",
        "a plush brown teddy bear wearing a red knitted scarf",
        "a leather strap of brass jingle sleigh bells with a red ribbon",
        "a small open wooden elf's toolbox with a tiny hammer, paint brushes and toy parts",
        "a string of kraft-paper gift tags tied with twine and small pine cones (the tags are blank)",
        "a miniature reindeer sleigh model in polished wood with gold trim, pulled by one carved reindeer figurine"],
 "b3": ["a red knitted christmas stocking with a white fluffy cuff, stuffed with small wrapped gifts",
        "a round holly wreath with red berries and a red ribbon bow",
        "a bundle of mistletoe with white berries tied with a red ribbon",
        "a glass of milk next to a plate of chocolate chip cookies",
        "a cluster of frosted pinecones with red berries and a small red bow",
        "a folded vintage christmas greeting card standing up, its front shows a painted snowy village (the card is blank of any writing)",
        "a red and white nightcap with small felt reindeer antlers",
        "a snow globe with a tiny snowy village inside, on a carved wooden base",
        "an ornate golden christmas tree-top star with small crystals"],
 "b4": ["a translucent ice-crystal christmas bauble ornament with a silver cap",
        "a silver chain bracelet hung with tiny silver bells",
        "a pair of red and white knitted nordic-pattern mittens",
        "a pair of vintage brown leather ice skates with silver blades, laces tied together",
        "a ceramic snowman figurine with a red scarf and black top hat",
        "a wicker basket filled with fresh pine boughs and red berries",
        "a crystal snowflake pendant on a fine silver chain",
        "an ornate engraved silver hand warmer",
        "a miniature frosted carousel music box with white horses under a snowy canopy"],
 "b5": ["an engraved silver spoon with frost patterns",
        "a pair of ice-crystal drop earrings",
        "an ornate frosted silver hand mirror",
        "a pale blue rose encased in clear ice",
        "a white fur collar clasp with a silver snow-fox head",
        "an hourglass whose sand glows with soft aurora colors (no outer glow aura)",
        "a tall eternal-winter crystal scepter of silver and ice-blue crystals" + GOLD,
        "a silver crescent-moon necklace set with diamonds" + GOLD,
        "a magnificent eternal-winter goddess diadem: a tall crown of pale silver and clear ice-blue crystal spikes shaped like snowflakes and icicles, set with sapphires" + RED],
 "b6": ["an ornate silver hunting horn on a leather strap",
        "a leather quiver of arrows decorated with holly leaves and red berries",
        "a silver brooch shaped like a wolf's head",
        "a dark wood and silver longbow wrapped with holly" + GOLD,
        "a silver helm crowned with silver stag antlers" + GOLD,
        "a large ornate silver sleigh bell engraved with stars" + GOLD,
        "a dark midnight-blue banner on a silver pole with a silver stag emblem (no letters)" + GOLD,
        "an ornate black and silver sleigh with star lanterns, a miniature model (no animals)" + RED,
        "a long curved hunting horn that shimmers with green and blue aurora light" + RED],
}

def board_prompt(k):
    items = " ".join(f"{i+1}) {d}." for i, d in enumerate(BOARDS[k]))
    return GRID + items + " " + STYLE + BG

COVERS = ["a small still-life of a gingerbread house, a yule log cake and a mug of mulled wine",
          "a small still-life of a wooden rocking horse, a tin toy train and a nutcracker soldier",
          "a cozy stone fireplace with a red stocking hanging on it, a glass of milk and a plate of cookies in front",
          "a small winter market stall with a striped awning, ice skates, a snowman figurine and pine boughs",
          "a small still-life of a pale blue rose encased in ice, a crystal scepter and glittering ice crystals",
          "a small still-life of a silver antler helm, a longbow and a silver hunting horn on snow"]
COVER_PROMPT = ("A 3x2 grid sheet (3 columns, 2 rows) of SIX separate small still-life vignettes on one canvas, left-to-right, top-to-bottom; each vignette is a compact cluster "
                "of 2-3 objects centered in its own cell with generous empty space, never touching each other or the canvas edge, no glow: "
                + " ".join(f"{i+1}) {d}." for i, d in enumerate(COVERS)) + " " + STYLE + BG)
PACKS = ["an open treasure chest of light oak wood with silver bands, filled with gingerbread cookies, candy canes and a mug, a soft BLUE light glowing from inside",
         "an open treasure chest of purple lacquer with gold trim and amethyst studs, filled with a snow globe and glass ornaments, a soft PURPLE light glowing from inside",
         "an open treasure chest of black lacquer with ornate gold trim and gold claw feet, filled with a crystal scepter and a moon necklace, a warm GOLDEN-ORANGE light glowing from inside",
         "an open treasure chest of deep red velvet and gold with gold claw feet, filled with an ice-crystal diadem and a silver sleigh bell, a CRIMSON-RED light glowing from inside",
         "a thick gold coin medallion with an embossed snowflake-star emblem in the center and a dark enamel ring with gold filigree"]
PACK_PROMPT = ("A 3x2 grid sheet (3 columns, 2 rows) on one canvas with FIVE separate objects in the first five cells left-to-right, top-to-bottom, and the LAST cell left completely empty. "
               "The four chests share the same chest shape and size and only differ in material and contents, quality rising from blue to red. Each object centered in its own cell with generous empty space: "
               + " ".join(f"{i+1}) {d}." for i, d in enumerate(PACKS)) + " " + STYLE + BG)

def T(prompt, refs, ar, name, notes=""):
    return dict(prompt=prompt, refs=[str(REF / r) for r in refs], ar=ar, name=name, notes=notes)

CARD_REFS = ["festival_card_c1_1.png", "festival_card_c2_9.png", "festival_card_c5_9.png", "festival_card_c6_4.png"]
TASKS = {k: T(board_prompt(k), CARD_REFS, "1:1", f"xmas_{k}") for k in BOARDS}
TASKS["covers"] = T(COVER_PROMPT, ["img_card_v2_theme_festival_feast.png", "img_card_v2_theme_festival_hearth.png", "img_card_v2_theme_festival_market.png"], "3:2", "xmas_covers")
TASKS["packs"] = T(PACK_PROMPT, ["img_card_v2_pack_festival_t1.png", "img_card_v2_pack_festival_t3.png", "img_card_v2_pack_festival_t4.png", "img_card_v2_festival_star_coin.png"], "3:2", "xmas_packs")
TASKS["emblem"] = T("ONE single object: a small glass bell-jar dome on an ornate silver-and-gold base, containing a miniature snowy christmas scene with a tiny decorated tree, wrapped gifts and falling snow inside, "
                    "gentle sparkles. Same composition, framing and proportions as the attached reference (a glass dome emblem), but christmas winter themed. " + STYLE + BG, ["img_card_v2_festival_emblem.png"], "1:1", "xmas_emblem")
EDIT_KEEP = ("This is an EDIT of the FIRST attached image, NOT a new illustration. Keep EXACTLY the same overall shape, silhouette, proportions, layout, panel size and empty dark interior. ")
TASKS["header"] = T(EDIT_KEEP + "CHANGE ONLY the theme: the gold trim becomes polished silver with a thin gold inner line, and the autumn leaf ornament on the right end becomes a small cluster of holly leaves, red berries and a silver snowflake. "
                    "The dark interior stays a dark midnight navy, completely empty and smooth. " + BG, ["img_card_v2_festival_header.png"], "4:1", "xmas_header")
TASKS["cover"] = T(EDIT_KEEP + "CHANGE ONLY the theme: the gold corner brackets become frosted silver with tiny snowflake tips, and the faint background damask pattern becomes a faint snowflake pattern on deep midnight navy. "
                   "Nothing else added, interior stays dark and empty. " + BG, ["img_card_v2_festival_cover.png"], "3:4", "xmas_cover")
NP = ("Keep EXACTLY the same silhouette, proportions and layout as the attached reference: a horizontal name-plate frame with a smooth dark glossy interior that stays completely EMPTY. "
      "CHANGE ONLY the theme from black-gold to christmas winter: frame in polished silver with a thin gold inner line, the ornaments become holly leaves with red berries and silver snowflakes, the red gem becomes a sapphire. ")
TASKS["np_self"] = T("This is an EDIT of the FIRST attached image (a chat name-plate WITH a pointed tail on the RIGHT side and an ornament cluster at the bottom-right). " + NP + BG,
                     ["NP_330_self.png", "NP_330_map.png"], "4:3", "xmas_np_self")
TASKS["np_map"] = T("This is an EDIT of the FIRST attached image (a compact map name-plate with NO tail, small ornaments at the top-left and bottom-right corners). " + NP + BG,
                    ["NP_330_map.png", "NP_330_self.png"], "4:3", "xmas_np_map")
TASKS["title_icon"] = T("This is an EDIT of the FIRST attached image (an item icon showing a name-plate banner). " + NP + "It must look like the same name-plate as a chat bubble version would. " + BG,
                        ["icon_global_festivaltitle_connoisseur.png"], "1:1", "xmas_title_icon")

def make(key):
    t = TASKS[key]
    tid = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
    j = {"schema_version": 1, "task_id": tid, "status": "pending", "type": "general",
         "user_prompt": f"圣诞收藏册美术 {key}", "goal": "圣诞收藏册 1081003 美术批量（风格锚=黑五现役）",
         "params": {"tool": "generate_image", "model": "gemini", "aspect_ratio": t["ar"], "num_images": 2,
                    "prompt": t["prompt"], "reference_images": t["refs"], "output_dir": str(RAW),
                    "output_filename": t["name"] + ".png", "postprocess": "none",
                    "notes": ("☠ model 必须是 gemini（用户规定不用 GPT 画图），不要改模型。prompt 逐字使用 params.prompt，不拼 default-styles、不改写。"
                              "参考图逐张用 --file reference_images=<path> 传。只提交一次：提交后立刻把完整 grfal task_id 写进 params._grfal_task_id，绝不重复提交。"
                              "不要做任何后处理（不抠图、不 remove_background、不裁切、不缩放，主 agent 自己处理）。连查3次未完成就按 pending_poll 交还。"
                              "临时文件放 scratchpad/<task_id>/ 子目录，禁固定文件名；提交前打印 prompt 前120字核对。")},
         "started_at": None, "finished_at": None, "result": None, "error": None, "retry_count": 0, "created_by": "main-agent"}
    (TASKDIR / f"{tid}.json").write_text(json.dumps(j, ensure_ascii=False, indent=2), encoding="utf-8")
    return tid

if __name__ == "__main__":
    import time
    for k in sys.argv[1:]:
        print(k, make(k)); time.sleep(1.1)

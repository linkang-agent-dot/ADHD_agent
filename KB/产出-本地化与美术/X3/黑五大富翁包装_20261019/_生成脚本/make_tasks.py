# -*- coding: utf-8 -*-
"""黑五大富翁包装：写 x3-media task json（只写 json，不调 GRFal；派发走 media-worker）。
用法: python make_tasks.py [key ...]  -> 打印 key task_id
"""
import json, datetime, secrets, time, sys
sys.stdout.reconfigure(encoding='utf-8')
K = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五大富翁包装_20261019'
R = K + '\\_参考原件\\'
T = r'C:\Users\linkang\.claude\skills\x3-media\state\tasks' + '\\'
POST = K + r'\_生成脚本\post.py'
NOTXT = "Absolutely NO text, NO letters, NO words, NO numbers anywhere."
BGLAY = ("This is a RESKIN of the FIRST attached reference image: keep EXACTLY the same layout and composition - a vertical 9:16 mobile game board background, "
 "a decorated scene BORDER around all four edges (props, drapes, plants and lights along the edges, a night sky with the moon at the top, piled props in the bottom corners), "
 "and a LARGE EMPTY OVAL BOARD in the CENTER occupying the same position and size as in the first reference (about 85 percent of the width, from about 18 percent to 88 percent of the height), "
 "outlined by a thin ornate double-line metal rim. The INSIDE of the oval must be a plain, smooth, evenly lit surface with only subtle texture - NO objects, NO patterns, NO symbols, NO figures inside the oval, because game tiles will be placed on top of it. "
 "Use the SECOND attached image ONLY for colour palette, lighting and mood - do NOT copy its composition. "
 "NO characters, NO people anywhere in the image. Same rendering quality and art style as the first reference: detailed semi-realistic painted game art, low-to-medium saturation, rich materials, soft night lighting. "
 "Change ONLY the theme of the border props and the colour palette to: ")
AUT = ("Small THANKSGIVING / BLACK FRIDAY autumn accents ONLY in the two bottom corners and along the lower edge: a few red-orange maple leaves, one small sheaf of golden wheat, two or three small pumpkins and one small ribbon-tied gift box - accents only, under 10 percent of the image. ")
ISL = ("Use the FIRST attached image as the exact template for size, isometric camera angle, footprint shape and level of detail: a single small isometric game map building on a square stone platform base, "
 "rendered in the same detailed painted mobile-game art style and the same saturation level. Use the SECOND attached image (a harvest temple island) ONLY for colour palette and material language: cream-white marble, polished gold trim, golden wheat, red-orange maple leaves, warm torch fire. "
 "Make a THANKSGIVING HARVEST x BLACK FRIDAY version: cream marble platform base with gold trim and warm brown stone, palette of cream marble, gold, maple red-orange, wheat gold and deep brown wood, warm golden torch glow; small decorations of wheat sheaves, maple leaves, little pumpkins and ribbon-tied gift boxes. "
 "NO green grass (use golden-brown autumn ground). Do NOT make bright toy-like plastic candy colours. "
 "ONE SINGLE building only, centered, whole object visible, do NOT generate multiple objects or a grid. Plain solid flat green screen background (#00FF00), NOT transparent, NOT checkerboard, no ground shadow outside the platform. " + NOTXT + " The building: ")
J = {
 'bg_p1_elina': dict(ref=['img_Activity_voyage_halloween_bg_nightrose.png', '艾琳娜_至尊_12_英雄界面背景_1080x1713.png'], ar='9:16', kind='bg',
   out='背景\\img_Activity_voyage_blackfriday_bg_elina',
   desc='黑五大富翁P1艾琳娜棋盘背景（月神阿尔忒弥斯·月下银叶林/圣泉，午夜蓝+银+秋色点缀）',
   p=BGLAY + "MOON GODDESS ARTEMIS x MOONLIT SILVER-LEAF FOREST - an enchanted forest glade at night under a huge glowing silver crescent moon, tall slender pale trees with shimmering SILVER LEAVES framing both sides, drifting silver leaf petals in the air, a sacred moon spring with glowing pale-blue water and a white marble rim in the bottom area, silver vines, a silver hunting bow and a quiver of silver-fletched arrows resting against a marble stone, a small white marble moon altar, cool moonlight rays. " + AUT + "Oval interior: plain dark midnight-blue smooth surface (medium-dark, not black). Palette: roughly 60 percent midnight blue, 30 percent silver and moonlight white, 10 percent autumn orange, red and gold accents; do NOT let orange dominate. " + NOTXT),
 'bg_p4_celeste': dict(ref=['img_Activity_voyage_halloween_bg_nightrose.png', '星璃_至尊_12_英雄界面背景_1080x1713.png'], ar='9:16', kind='bg',
   out='背景\\img_Activity_voyage_blackfriday_bg_celeste',
   desc='黑五大富翁P4星璃棋盘背景（星夜塔楼/秘法书房，午夜蓝+金+秋色点缀）',
   p=BGLAY + "GODDESS OF MAGIC x STARRY NIGHT TOWER ARCANE STUDY - the open top floor of a wizard tower at night, a dense starfield with thin golden constellation lines and a golden full moon at the top, tall dark wooden bookshelves with old spell books on both sides, floating gold-edged grimoire pages, a golden armillary sphere, a crystal ball on a gold stand, tall candles with warm flames, golden star sparkles, deep blue velvet drapes with gold embroidery. " + AUT + "Oval interior: plain dark navy-blue smooth surface (medium-dark, not black). Palette: roughly 60 percent midnight blue and black, 30 percent gold, 10 percent autumn orange and red accents; do NOT let orange dominate. " + NOTXT),
 # 10-20 补 P2 / P3：第二张参考 = 纪念卡定稿里裁出的无人物区域（只取配色）；第三张 = 已推荐的 bg_elina B，锁同系列观感
 'bg_p2_crystal': dict(ref=['img_Activity_voyage_halloween_bg_nightrose.png', '配色_crystal_歌剧院包厢_裁切.png', '系列参照_bg_elina_候选B.png'], ar='9:16', kind='bg',
   out='背景\\img_Activity_voyage_blackfriday_bg_crystal',
   desc='黑五大富翁P2克里斯塔尔棋盘背景（黑天鹅·歌剧院红丝绒+金色包厢+月夜湖面黑天鹅剪影+宝石首饰，黑/深红/金）',
   p=BGLAY + "BLACK SWAN x GRAND OPERA HOUSE - an opulent opera house at night: deep red velvet stage curtains with gold tassels framing both sides, gilded opera box balconies with ornate gold railings and warm small lamps, scattered glossy black feathers drifting in the air, at the top a moonlit lake view seen through a tall arched window with TWO BLACK SWAN SILHOUETTES gliding on the silver water under a pale full moon, open jewellery cases with ruby, black onyx and pearl necklaces and gem brooches resting on gold side tables in the lower corners. " + AUT + "Oval interior: plain dark wine-black smooth surface (medium-dark, not pure black). Palette: roughly 50 percent black, 30 percent deep crimson red, 20 percent gold; the autumn accents are minor. "
     "Use the THIRD attached image ONLY as a sibling background of the same series: match its rendering quality, border density, oval rim thickness and overall brightness, but do NOT copy its forest theme or its blue colours. " + NOTXT),
 'bg_p3_elysia': dict(ref=['img_Activity_voyage_halloween_bg_nightrose.png', '配色_elysia_秋林葡萄_裁切.png', '系列参照_bg_elina_候选B.png'], ar='9:16', kind='bg',
   out='背景\\img_Activity_voyage_blackfriday_bg_elysia',
   desc='黑五大富翁P3爱莉希雅棋盘背景（秋林宁芙·红枫林拱门+葡萄藤+石榴苹果丰收篮+林间泉水+飘落枫叶，深红/琥珀/金）',
   p=BGLAY + "AUTUMN FOREST NYMPH - an enchanted autumn woodland at golden dusk: a natural ARCHWAY of red and amber maple trees arching over the top of the image, heavy grape vines with dark purple grape clusters hanging from the branches on both sides, wicker harvest baskets overflowing with red pomegranates and red apples in the lower corners, a small clear forest spring with mossy-free warm stones at the bottom, many maple leaves gently falling through the air, soft warm lantern glow. Small Black Friday accents: one or two ribbon-tied gift boxes beside the baskets. Oval interior: plain dark deep-red-brown smooth surface (medium-dark, not black). Palette: roughly 50 percent deep crimson and dark brown, 30 percent amber, 20 percent gold; keep green to a minimum. "
     "Use the THIRD attached image ONLY as a sibling background of the same series: match its rendering quality, border density, oval rim thickness and overall brightness, but do NOT copy its moonlit forest theme or its blue colours. " + NOTXT),
 'island_start': dict(ref=['img_Activity_voyage_halloween_island_start.png', 'Homeland_thanksgiving.png'], ar='4:5', kind='island',
   out='岛屿件\\img_Activity_voyage_blackfriday_island_start', desc='黑五大富翁岛屿件 start 起始',
   p=ISL + "START point - a cream marble archway gate with gold trim wreathed in golden wheat garlands and red-orange maple leaves, flanked by two tall bronze fire braziers with warm flames, small pumpkins and a ribbon-tied gift box at the foot of the arch, a short paved path across the platform."),
 'island_lucky': dict(ref=['img_Activity_voyage_halloween_island_lucky.png', 'Homeland_thanksgiving.png'], ar='4:5', kind='island',
   out='岛屿件\\img_Activity_voyage_blackfriday_island_lucky', desc='黑五大富翁岛屿件 lucky 幸运',
   p=ISL + "LUCKY spot - a festive harvest market stall with a striped deep-red-and-gold awning, baskets of red apples and small pumpkins, stacks of ribbon-tied gift boxes on the counter, strings of small warm lanterns, maple leaves scattered around."),
 'island_treasure': dict(ref=['img_Activity_voyage_halloween_island_treasure.png', 'Homeland_thanksgiving.png'], ar='4:5', kind='island',
   out='岛屿件\\img_Activity_voyage_blackfriday_island_treasure', desc='黑五大富翁岛屿件 treasure 宝藏',
   p=ISL + "TREASURE spot - a large ornate dark wooden treasure chest with gold bands, lid open and overflowing with gold coins and a few small ribbon-tied gift boxes, a golden cornucopia spilling fruit beside it, on a raised stepped marble platform, two small torches and maple leaves around it."),
 'island_diamond': dict(ref=['img_Activity_voyage_halloween_island_diamond.png', 'Homeland_thanksgiving.png'], ar='4:5', kind='island',
   out='岛屿件\\img_Activity_voyage_blackfriday_island_diamond', desc='黑五大富翁岛屿件 diamond 钻石',
   p=ISL + "DIAMOND spot - a small round cream-marble shrine with slender columns and a gold dome, in its center a large faceted glowing amber-gold crystal gem on a pedestal, warm golden glow, wheat sheaves and small pumpkins at the corners."),
 'island_diamond_v2': dict(ref=['img_Activity_voyage_halloween_island_diamond.png', 'Homeland_thanksgiving.png'], ar='4:5', kind='island',
   out='岛屿件\\img_Activity_voyage_blackfriday_island_diamond_v2', desc='黑五大富翁岛屿件 diamond 钻石 v2（v1 琥珀宝石小尺寸像火苗，改透明白钻）',
   p=ISL + "DIAMOND spot - a small round cream-marble shrine with slender columns and a gold dome, in its center ONE very large faceted CLEAR WHITE DIAMOND (brilliant cut, icy pale-blue sparkle and white highlights, clearly a gemstone, NOT fire, NOT a flame) floating above a gold pedestal, wheat sheaves and small pumpkins at the corners."),
 'island_mystery': dict(ref=['img_Activity_voyage_halloween_island_mystery.png', 'Homeland_thanksgiving.png'], ar='4:5', kind='island',
   out='岛屿件\\img_Activity_voyage_blackfriday_island_mystery', desc='黑五大富翁岛屿件 mystery 神秘',
   p=ISL + "MYSTERY spot - one giant mystery gift box in deep red with a big golden satin ribbon bow, its lid slightly lifted with soft golden light and sparkles glowing out from inside, standing on the platform, surrounded by maple leaves, a few small pumpkins and two small lanterns."),
 'icon_monopoly': dict(ref=['img_Activity_icon_Monopoly_halloween.png', 'icon_island_thanksgiving.png'], ar='1:1', kind='icon',
   out='入口图标\\img_Activity_icon_Monopoly_blackfriday', desc='黑五大富翁入口图标',
   p="Mobile game activity entry ICON. Use the FIRST attached image as the exact template for format, size ratio and rendering: a round ornate gold medallion badge with a coloured inner field and a small sailing scene inside, with one prop in the bottom front overlapping the rim. Use the SECOND attached image (a harvest temple island) ONLY for the autumn harvest palette. Make a THANKSGIVING / BLACK FRIDAY version: thick polished gold rim decorated with tiny maple leaves and wheat ears, deep midnight-blue inner field with a warm golden-amber harvest sunset glow at the horizon, inside the medallion a small golden sailing ship with cream sails on dark blue waves, in the bottom front a ribbon-tied deep-red gift box with a gold bow overlapping the rim, with two red-orange maple leaves beside it. Bold readable silhouette at small size, clean outlines, same detailed painted game-icon style. ONE SINGLE icon only, centered, do NOT generate multiple icons or a grid. Plain solid flat green screen background (#00FF00), NOT transparent, NOT checkerboard. " + NOTXT),
}


def write(k):
    j = J[k]
    tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
    raw = K + '\\_原始返图'
    out = K + '\\' + j['out']
    if j['kind'] == 'bg':
        pp = (f'实底背景图：严禁 remove_background / verify_transparency / despill。两张返图存为 {raw}\\raw_{k}.png 与 raw_{k}_alt1.png，'
              f'然后各跑一次：python "{POST}" bg <raw> <out>，out = {out}_候选A.png（主图）/ {out}_候选B.png（alt1）。核尺寸=540x960 RGB。')
    else:
        pp = (f'透明件：两张绿幕返图存为 {raw}\\raw_{k}.png 与 raw_{k}_alt1.png，然后各跑一次：python "{POST}" {j["kind"]} <raw> <out>，'
              f'out = {out}_候选A.png（主图）/ {out}_候选B.png（alt1）。post.py 内部已做 grfal remove_background → 裁 bbox → 按现役件占位贴回原尺寸 → despill_alpha → verify_transparency；'
              f'verify exit 必须为 0，不为 0 就对 _cut_full 再 remove_background 一次后重跑，仍不过如实回报。')
    task = {
        'schema_version': 1, 'task_id': tid, 'status': 'pending',
        'type': 'activity_icon' if j['kind'] == 'icon' else 'general',
        'user_prompt': j['desc'],
        'goal': j['desc'] + '；放进现役万圣/周年同族件里并排不像外来户，尺寸占位与现役件一致，画面无任何文字。',
        'params': {
            'model': 'gpt', 'prompt': j['p'],
            'reference_images': [R + r for r in j['ref']],
            'aspect_ratio': j['ar'], 'num_images': 2,
            'output_dir': raw, 'output_filename': f'raw_{k}.png',
            'postprocess': 'see notes',
            'notes': ('model / aspect_ratio / num_images 原样传，不要改；reference_images 按顺序传（第一张=版式模板）。提交前逐字核对 prompt 与 reference_images 取自本 task json，别和其他任务混。'
                      '提交后若未完成，回 TASK_DONE <id> pending_poll <grfal_task_id> 并把 _grfal_task_id 写进 params。内容闸拦截时别用 rescue.suggested 重提，原样回报。'
                      '返图全量落盘（§9.1），两张都要 Read 目检（主体对不对、有没有文字、有没有多出别的物件）。后处理：' + pp),
        },
        'started_at': None, 'finished_at': None,
        'result': {'saved_to': [], 'candidates': [], 'history_lines_appended': 0, 'backend': None},
        'error': None, 'retry_count': 0, 'created_by': 'main-agent',
    }
    open(T + tid + '.json', 'w', encoding='utf-8').write(json.dumps(task, ensure_ascii=False, indent=2))
    return tid


if __name__ == '__main__':
    ids = {}
    for k in (sys.argv[1:] or list(J)):
        ids[k] = write(k)
        time.sleep(1.1)
        print(k, ids[k])
    with open(K + '\\_生成脚本\\task_ids.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps(ids, ensure_ascii=False) + '\n')

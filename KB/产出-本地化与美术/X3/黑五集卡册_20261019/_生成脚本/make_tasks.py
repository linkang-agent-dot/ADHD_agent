# -*- coding: utf-8 -*-
"""黑五集卡册：写 x3-media task json（只写 json；派发走 media-worker）。
样卡轮 = 每组 1 张拼板 × 2 件（左右），num_images=2 → 每件 A/B 两版。
用法: python make_tasks.py [key ...]
"""
import json, datetime, secrets, time, sys
sys.stdout.reconfigure(encoding='utf-8')
K = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五集卡册_20261019'
R = K + '\\_参考原件\\'
T = r'C:\Users\linkang\.claude\skills\x3-media\state\tasks' + '\\'
POST = K + r'\_生成脚本\post_cards.py'
NOTXT = "Absolutely NO text, NO letters, NO words, NO numbers anywhere."
REFS = ['img_card_v2_antique_1.png', 'img_card_v2_harvest_9.png', 'img_card_v2_angling_9.png', 'img_card_v2_theme_pirate_treasure.png']
STYLE = ("Collectible card item illustrations for a mobile game card album. The attached images are the STRICT STYLE reference - match them exactly: "
 "a single collectible object per illustration, semi-realistic hand-painted mobile game item art, clean dark outlines on every silhouette edge, rich material detail "
 "(polished metal, wood grain, fabric, glass, leather), warm upper-left key light with soft highlights, vivid but natural colours, NOT toy-like plastic, NOT pixar 3D, NOT flat vector. "
 "Each object is shown alone, three-quarter view, whole and fully visible, compact readable silhouette that still reads at 96 pixels. ")
LAY2 = ("Render EXACTLY 2 separate objects side by side on ONE canvas: one object centered in the LEFT half and one object centered in the RIGHT half, "
 "same visual scale, each filling about 80 percent of its half, with wide empty space between them; they must NOT touch each other or the canvas edges. ")
BG = ("Plain solid flat green screen background (#00FF00) everywhere, NOT transparent, NOT checkerboard, no ground, no table, no cast shadow on the background, "
 "no frame, no card border, no label plate. NO people, NO characters, NO faces. Do NOT add extra objects. " + NOTXT)
TIER = "Higher-star collectibles look more precious: more gold, gems and fine ornament. "
J = {
 'g1_sample': dict(names='bf_harvest_1,bf_harvest_8', desc='组1 丰收晚宴 样卡：南瓜派(3★) + 金烤火鸡大餐盘(4★)',
   items="Theme: Thanksgiving harvest feast. (1) LEFT, common: a whole golden-brown pumpkin pie in a fluted tin, one slice cut out, a dollop of whipped cream and a cinnamon stick on top. (2) RIGHT, precious: a glossy golden roast turkey on an ornate gold-rimmed oval platter, garnished with roasted vegetables, grapes and a few red maple leaves. "),
 'g2_sample': dict(names='bf_market_1,bf_market_8', desc='组2 黑五集市 样卡：缎带礼盒(3★) + 金色购物车摆件(4★)',
   items="Theme: Black Friday midnight market. (1) LEFT, common: a deep red gift box tied with a wide shiny gold satin ribbon and a big bow. (2) RIGHT, precious: a small ornate golden shopping-cart figurine with filigree wheels and ruby accents, piled with tiny ribbon-tied gift boxes. "),
 'g3_sample': dict(names='bf_voyage_2,bf_voyage_9', desc='组3 巡航宝藏 样卡：黄铜罗盘(3★) + 黄金船首像(5★)',
   items="Theme: sea voyage treasure. (1) LEFT, common: an open brass nautical compass with a hinged lid, the dial shows only an engraved star rose pattern with no letters. (2) RIGHT, most precious: a gilded carved ship figurehead in the shape of a winged sea-lion with sapphire eyes, mounted on a short dark-wood bowsprit piece, gold scrollwork and pearls. "),
 'g4_sample': dict(names='bf_moonhunt_2,bf_moonhunt_9', desc='组4 月下猎场 样卡：皮革箭袋(3★) + 银月长弓(5★)',
   items="Theme: moonlit hunting forest of the moon goddess, silver and midnight blue. (1) LEFT, common: a brown tooled-leather quiver with a silver buckle strap, holding several arrows with silver-white feather fletching. (2) RIGHT, most precious: an elegant silver longbow whose limbs curve like a crescent moon, engraved with silver leaves, a glowing pale-blue moonstone at the grip, a faint cool moonlight glow. "),
 'g5_sample': dict(names='bf_angling_2,bf_angling_9', desc='组5 深海垂钓 样卡：彩羽鱼漂(3★) + 三叉戟(5★)',
   items="Theme: deep sea fishing. (1) LEFT, common: a classic red-and-white fishing float bobber topped with colourful red, yellow and blue feathers, a short length of fishing line. (2) RIGHT, most precious: an ornate trident of gold and mother-of-pearl, the shaft wrapped with red coral ornaments, three gleaming prongs, a large sea-blue gem at the head. "),
 'g6_sample': dict(names='bf_arcane_1,bf_arcane_9', desc='组6 星夜秘术 样卡：星砂沙漏(3★) + 黄金老虎机摆件(5★)',
   items="Theme: starry night arcane magic, midnight blue and gold. (1) LEFT, common: a brass-framed hourglass with twisted posts, filled with sparkling blue-and-gold star sand. (2) RIGHT, most precious: a small ornate golden slot machine figurine with a side lever, its three reels show only a star, a crescent moon and a gem (no numbers, no letters), sapphire and gold filigree trim, a faint magical glow. "),
}


def write(k):
    j = J[k]
    tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
    raw = K + '\\_原始返图'
    names = j['names']
    namesB = ','.join(n + '_B' for n in names.split(','))
    namesA = ','.join(n + '_A' for n in names.split(','))
    out = K + '\\样卡'
    pp = (f'透明件：两张绿幕返图存为 {raw}\\raw_{k}.png 与 raw_{k}_alt1.png，然后：'
          f'python "{POST}" "{raw}\\raw_{k}.png" "{out}" 1 2 {namesA} ；python "{POST}" "{raw}\\raw_{k}_alt1.png" "{out}" 1 2 {namesB} 。'
          f'post_cards.py 内部已做 grfal remove_background → 拆件 → 缩进 224 框居中贴 256 → despill → verify；每件 verify exit 必须为 0。')
    task = {
        'schema_version': 1, 'task_id': tid, 'status': 'pending', 'type': 'card_gallery',
        'user_prompt': j['desc'],
        'goal': j['desc'] + '；与现役常驻册「大收藏家」卡面放在一起看不出是外来户（同画风/描边/光向/占位），画面无文字无人物。',
        'params': {
            'model': 'gpt', 'prompt': STYLE + LAY2 + TIER + j['items'] + BG,
            'reference_images': [R + r for r in REFS],
            'aspect_ratio': '3:2', 'num_images': 2,
            'output_dir': raw, 'output_filename': f'raw_{k}.png',
            'postprocess': 'see notes',
            'notes': ('本任务不是 card_gallery 的 3x3 白底流程：是 1x2 绿幕拼板，不要注入 card_gallery_style_template.png，reference_images 只用本 json 里的 4 张。'
                      'model / aspect_ratio / num_images 原样传。提交前逐字核对 prompt 与 reference_images 取自本 task json。'
                      '提交后若未完成，回 TASK_DONE <id> pending_poll <grfal_task_id> 并写 _grfal_task_id。内容闸拦截别用 rescue.suggested。'
                      '返图全量落盘，两张都要 Read 目检（是否正好 2 个物件、有无文字/人物/多余物件）。后处理：' + pp),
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
        ids[k] = write(k); time.sleep(1.1); print(k, ids[k])
    with open(K + '\\_生成脚本\\task_ids.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps(ids, ensure_ascii=False) + '\n')

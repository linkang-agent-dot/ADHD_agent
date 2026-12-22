"""专区 v2.2：格子式礼包卡（只图标+数量，翻倍区 / 不翻倍区小图标），券图标用 Codex 蓝金 ×2 券。
用法：python dispatch_reskin_v22.py <屏名>   —— 一次只建一个任务，避免同一秒提交串图。"""
from pathlib import Path
import datetime, json, secrets, sys

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
SKILL = Path(r'C:\Users\linkang\.agents\skills\x3-media')
REFS = [str(PARENT / 'refs/native_gift.webp'), str(PARENT / 'refs/现役入口_20261109/01_酒馆特供_每日.png'), str(ROOT / '_assets/coupon_x2.png')]
COMMON = '''You are a game-UI RESKIN engine. IMAGE 1 = LAYOUT/CONTENT reference ONLY: keep strictly its structure — the 4 category tabs and which is selected, card order and positions, card titles and the small "本期限购1" tags, every price, every item tile and the number printed on it, the left/right chevrons beside each price button and the small dots under it. Erase all of image 1's flat web styling.
IMAGE 2 = a live X3 gift screenshot: copy its cream parchment surfaces, brown/gold frame, its rectangular gold price button with cream-white price text and dark outline, its circular brown/gold close button, and its plain 2D game font (NO metallic/embossed/3D lettering).
IMAGE 3 = a live X3 shop screenshot: copy EXACTLY how its reward tiles look — square item tiles with a rarity background and the quantity like "x4" in white outlined text at the tile's lower-right corner, no item names.
IMAGE 4 = the double-coupon item icon (blue ticket, gold frame, white ×2): render exactly this icon in the top bar before "×3" and under each price button before "×1".
CARD RULES (critical): each card has NO item names and NO explanatory text. Item tiles sit on the left in two zones: (a) DOUBLED zone = full-size tiles grouped on a warm golden highlight strip, each tile with a small red rounded "×2" badge at its top-right corner and its doubled quantity at the lower-right; (b) after it, the NON-doubled zone = noticeably SMALLER tiles (diamonds, 100-VIP) with their quantity only — no badge, no mark, no text. Keep every tile and every number exactly as in image 1. The speed-up tiles keep their small "1h / 5m / 1m" corner labels.
Every multi-tier card shows BOTH chevrons fully inside the card hugging the price button; a greyed chevron means no more tier that way. The highlighted dot = current tier. Price stays the most readable thing on each card.
No SKU IDs, no extra buttons, banners, characters, sparkles or phone frame. Native close button exactly once. ONE single portrait 9:16 full-screen game screenshot, no collage, no annotations. Crisp practical native mobile-game UI, not painterly.'''
JOBS = {
    'S1_常用_券入口默认': '"常用" tab selected (NOT any other tab). Two cards: 速效治疗药水 (one doubled tile x240; 2 dots first lit; left chevron grey) and 通用加速礼包 (three doubled speed-up tiles 1h x24, 5m x24, 1m x24, then small tiles diamond x2,500 and VIP x25; 3 dots first lit; left chevron grey). Lower list area plain parchment.',
    'S2_英雄_从异国美酒59.99跳入': '"英雄" tab selected. Four cards. First card 异国美酒 is the located target: thick glowing gold border and small red corner tag 刚才的礼包; one doubled tile x60; $59.99 with both chevrons active, MIDDLE of 3 dots lit. 传奇信物礼包: doubled tiles x10 and x10,000, small tiles x5,000 and x50; 2 dots first lit, left chevron grey. 英雄美酒礼包 and 冒险阅历礼包 are single tier: NO chevrons, NO dots.',
    'S3_船只': '"船只" tab selected. Two single-tier cards 船只材料礼包 ($4.99: doubled x8,800 and x88; small x2,500 and x25) and 船只养成礼包 ($19.99: doubled x104 and x420; small x10,000 and x100): NO chevrons, NO dots. Lower list area plain parchment.',
    'S4_海妖_含售罄档': '"海妖" tab selected. 海妖驯养礼包: doubled x1,232,000; small x10,000 and x100; $19.99; 2 dots second lit; RIGHT chevron grey. 地牢药水包: doubled tiles x6 and x12; its $0.99 button is the same button GREYED/desaturated, red text 已购买 under the dots; 3 dots first lit; left chevron grey, right chevron active. Lower list area plain parchment.',
    'S5_切档状态对照': '"常用" tab selected. Five stacked cards: (1) 通用加速 $4.99 first tier, left chevron grey; (2) $9.99 middle, both chevrons active; (3) $19.99 last, right chevron grey; (4) $9.99 with GREYED price button and red 已购买; (5) 英雄美酒礼包 single tier, no chevrons, no dots.',
    'S6_英雄_从酒馆特供传奇信物9.99跳入': '"英雄" tab selected. Four cards in this order: 异国美酒 (doubled x20, $19.99, 3 dots first lit, left chevron grey); 传奇信物礼包 = the LOCATED target with thick glowing gold border and red corner tag 刚才的礼包 (doubled x10 and x10,000, small x5,000 and x50, $9.99, 2 dots first lit, left chevron grey); 英雄美酒礼包 and 冒险阅历礼包 single tier, NO chevrons/dots.',
}
title = sys.argv[1]
layout = ROOT / 'layout_v22' / f'{title}_布局.png'
assert layout.is_file(), layout
tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
task = dict(schema_version=1, task_id=tid, status='pending', type='ui_reskin',
            user_prompt=title + '；多倍券专区 v2.2：格子式礼包卡、翻倍区/不翻倍区、Codex 蓝金 ×2 券图标。',
            goal='供用户确认专区卡片；图#1 的格子、数量、价格、箭头状态必须一致，按钮/关闭键/字体/格子照现役。',
            params=dict(model='gpt', aspect_ratio='9:16', reference_images=[str(layout)] + REFS,
                        prompt=COMMON + '\nLAYOUT: ' + JOBS[title],
                        output_dir=str(ROOT / 'candidates_v22' / title), output_filename=title + '.png', postprocess='none'),
            started_at=None, finished_at=None, result=dict(saved_to=[], candidates=[], history_lines_appended=0, backend=None),
            error=None, retry_count=0, created_by='main-agent')
(SKILL / 'state/tasks' / f'{tid}.json').write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding='utf-8')
print(tid)

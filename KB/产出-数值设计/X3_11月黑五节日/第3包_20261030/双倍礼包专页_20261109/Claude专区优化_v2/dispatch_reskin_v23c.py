"""专区 v2.3：活动页框架（UIActvMainPanel 底部子活动页签 + UIActvTaskTemplate / UIActvCumRecharge 共用的 Top 区）+ 领券任务页 + 推荐页签。
用法：python dispatch_reskin_v23.py <屏名>   —— 一次只建一个任务，避免同一秒提交串图。不要无故重跑：每跑一次都是新的计费任务。"""
from pathlib import Path
import datetime, json, secrets, sys

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
SKILL = Path(r'C:\Users\linkang\.agents\skills\x3-media')
REFS = [r'C:\Users\linkang\Pictures\X3验收\X3-9月周年庆\周年录屏\累充.png',
        str(PARENT / 'refs' / '现役入口_20261109' / '01_酒馆特供_每日.png'),
        str(ROOT / '_assets' / 'coupon_x2.png')]
COMMON = '''You are a game-UI RESKIN engine. IMAGE 1 = LAYOUT/CONTENT reference ONLY: keep strictly its structure — top group title bar with the coupon counter, the hero banner with title, countdown pill, one description line and the yellow "!" rule button, the category tab row with EXACTLY THREE tabs 推荐 / 英雄 / 船只与海妖 (if present), every card / task row in order, every price, every item tile and number, chevrons and dots, and the bottom tab bar with two tabs (领券 with the coupon icon, 礼包专区 with a green-gold gift box icon) plus the back arrow. Keep all Chinese text verbatim. Erase image 1's flat web styling.
IMAGE 2 = a live X3 festival activity page (an English-language build): copy its ENTIRE frame language — dark navy top title bar with gold trim, the large painted hero banner with title + countdown pill + description + yellow square "!" button, the cream parchment list rows with green "Collect" buttons, grey disabled buttons and green/red progress numbers, and the bottom tab bar with ornate gold-framed activity tabs (the selected tab is bright gold) and the gold back arrow at bottom-left. Text in OUR image stays Chinese exactly as in image 1.
IMAGE 3 = a live X3 shop screenshot: copy exactly how its square reward tiles look (rarity background, white outlined quantity like "x4" at the lower-right, no item names) and its rectangular gold price buttons.
IMAGE 4 = the double-coupon item icon (blue ticket, gold frame, white ×2): use exactly this icon wherever image 1 shows it (top counter, banner key art, the 领券 bottom tab, and as a small tilted badge pressed on the LOWER-RIGHT corner of every buyable price button). The banner key art is a painted scene built around this ticket (e.g. the glowing ticket above a treasure chest), in image 2's painting quality.
BUY AREA of every gift card (copy image 3's buy area exactly): the rectangular gold price button; directly under it a small cream rounded pill with a tiny pointer notch on top, a small gold gift-diamond points icon and a grey number (the points, exactly as in image 1, e.g. 600 / 100 / 50 / 200); under the pill the tier dots; left/right chevrons beside the button; the small blue ×2 coupon badge pressed on the button's lower-right corner. Bought-out cards: greyed button, no coupon badge, red 已购买.
CARD RULES: gift cards have NO item names. DOUBLED zone = full-size tiles on a warm golden strip, each with a small red rounded "×2" badge top-right and the doubled quantity lower-right; then the NON-doubled zone = noticeably SMALLER tiles (diamonds, 100-VIP) with quantity only, no badge, no text. Multi-tier cards show BOTH chevrons inside the card hugging the price button; grey chevron = no more tier that way; highlighted dot = current tier.
No SKU IDs, no extra buttons, no characters, no phone frame, no collage, no annotations. ONE single portrait 9:16 full-screen game screenshot. Crisp practical native mobile-game UI.'''
JOBS = {
    'T1_领券_任务三态': 'Bottom tab 领券 is selected. Six task rows, each with a bold title, one coupon reward tile x1, a progress number and a state: 累计登录 1 天 1/1 green, text 已领取 (no button); 累计登录 2 天 2/2 green, green button 领取; 累计登录 3 天 2/3 red, GREY disabled button 领取; 活动期间累计充值 $5 $5/$5 green, text 已领取; 活动期间累计充值 $20 $20/$20 green, green button 领取; 活动期间累计充值 $100 $32/$100 red, GREY disabled button 领取. No category tab row on this page.',
    'S1_推荐_券入口默认': 'Bottom tab 礼包专区 selected; category tab "推荐" selected. Four cards top to bottom: 速效治疗药水 (doubled tile x240, $1.99, 2 dots first lit, left chevron grey); 异国美酒 (doubled x20, $19.99, 3 dots first lit, left chevron grey); 通用加速礼包 (doubled speed-up tiles 1h x24, 5m x24, 1m x24, then small tiles x2,500 and x25, $4.99, 3 dots first lit, left chevron grey); 英雄美酒礼包 partially visible at the bottom (single tier, no chevrons).',
    'S2_英雄_从异国美酒59.99跳入': 'Bottom tab 礼包专区 selected; category tab "英雄" selected. First card 异国美酒 is the located target: thick glowing gold border and small red corner tag 刚才的礼包; doubled x60; $59.99 with both chevrons active, MIDDLE of 3 dots lit. Then 传奇信物礼包 (doubled x10 and x10,000, small x5,000 and x50; 2 dots first lit; left chevron grey), 英雄美酒礼包 single tier, 冒险阅历礼包 single tier (may be partly cut at the bottom).',
    'S3_船只与海妖_含已购买': 'Bottom tab 礼包专区 selected; category tab "船只与海妖" selected (the THIRD of exactly three category tabs 推荐 / 英雄 / 船只与海妖). Four cards: 船只材料礼包 single tier ($4.99: doubled x8,800 and x88; small x2,500 and x25; no chevrons); 船只养成礼包 single tier ($19.99: doubled x104 and x420; small x10,000 and x100; no chevrons); 海妖驯养礼包 (doubled x1,232,000; small x10,000 and x100; $19.99; 2 dots second lit; RIGHT chevron grey); 地牢药水包 (doubled x6 and x12; $0.99 button GREYED with red 已购买; 3 dots first lit; left chevron grey).',
    'S5_切档状态对照': 'Bottom tab 礼包专区 selected; category tab "推荐" selected. Four 通用加速礼包 cards: (1) $4.99 first tier, left chevron grey; (2) $9.99 middle, both chevrons active; (3) $19.99 last, right chevron grey; (4) $9.99 with GREYED price button and red 已购买.',
    'S6_英雄_从酒馆特供传奇信物9.99跳入': 'Bottom tab 礼包专区 selected; category tab "英雄" selected. 异国美酒 (doubled x20, $19.99, 3 dots first lit, left chevron grey); 传奇信物礼包 = the LOCATED target with thick glowing gold border and red corner tag 刚才的礼包 (doubled x10 and x10,000, small x5,000 and x50, $9.99, 2 dots first lit, left chevron grey); 英雄美酒礼包 and 冒险阅历礼包 single tier, no chevrons.',
}
title = sys.argv[1]
layout = ROOT / 'layout_v23c' / f'{title}_布局.png'
assert layout.is_file(), layout
assert all(Path(r).is_file() for r in REFS), REFS
tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
task = dict(schema_version=1, task_id=tid, status='pending', type='ui_reskin',
            user_prompt=title + '；多倍券专区 v2.3：活动页框架 + 领券任务页 + 推荐页签。',
            goal='供用户确认活动页框架；图#1 的任务行、格子、数量、价格、箭头状态必须一致，框架照现役活动页。',
            params=dict(model='gpt', aspect_ratio='9:16', reference_images=[str(layout)] + REFS,
                        prompt=COMMON + '\nLAYOUT: ' + JOBS[title],
                        output_dir=str(ROOT / 'candidates_v23c' / title), output_filename=title + '.png', postprocess='none'),
            started_at=None, finished_at=None, result=dict(saved_to=[], candidates=[], history_lines_appended=0, backend=None),
            error=None, retry_count=0, created_by='main-agent')
(SKILL / 'state' / 'tasks' / f'{tid}.json').write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding='utf-8')
print(tid)

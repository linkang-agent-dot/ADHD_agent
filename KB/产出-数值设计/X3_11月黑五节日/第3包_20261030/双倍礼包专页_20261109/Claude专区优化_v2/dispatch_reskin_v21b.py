"""专区 v2：为 5 张布局稿各建一个 x3-media ui_reskin 原子任务（只写任务文件，生成由 media-worker 执行）。
不要无故重跑：每跑一次 = 新的计费任务。"""
from pathlib import Path
import datetime, json, secrets

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
SKILL = Path(r'C:\Users\linkang\.agents\skills\x3-media')
COMMON = '''You are a game-UI RESKIN engine. IMAGE 1 = LAYOUT/CONTENT reference ONLY: take strictly its structure — card order and positions, the 4 category tabs and which one is selected, every Chinese label, every price, every "a → b" quantity, the item icons, the left/right arrows beside each price button and the small position dots under it. EVERY visual aspect of image 1 (flat colours, plain rectangles, web fonts) MUST be erased; only WHAT and WHERE survive.
IMAGE 2 = an actual live X3 gift screenshot: copy its cream parchment reward surface, brown/gold frame, its existing rectangular gold purchase button with cream-white price text and dark outline, its circular brown/gold close button, and its plain readable 2D game font (flat creamy title text with a restrained dark outline — NO metallic, embossed, chiseled or 3D gold lettering).
IMAGE 3 = an actual live X3 shop screenshot: copy its list-card frames and the way page tabs sit above a scrolling list.
The arrows in image 1 are a real existing X3 sprite (gold chevron) — keep them as small gold chevrons hugging the price button; a greyed chevron means "no more tier this way" and must stay visibly greyed. Dots: the highlighted dot = current tier; keep the exact dot count per card. Price must remain the most readable thing on each card.
DOUBLE-PACK PRESENTATION (critical): every CORE item icon carries a small red rounded "×2" badge at its lower-right corner, exactly as in image 1. The big green number is the doubled amount; the small grey text "原礼包 N" next to it is the original amount — keep both, verbatim. Card title tags read "本期限购1". The small line "另含（原量，不翻倍）：钻石 N　100 VIP点数 ×N" stays exactly as written — diamonds and VIP are NOT doubled and get NO ×2 badge. The info bar reads "翻倍礼包 道具×2". Bought-out state text is "已购买" (red) with a greyed price button.
Keep ALL Chinese text verbatim. Keep every number exactly. Do not add SKU IDs, R-level text, extra buttons, extra currencies, characters, banners, sparkles or a phone frame. Native close button exactly once. ONE single portrait 9:16 full-screen game screenshot, no collage, no annotations. Restrained practical native mobile-game UI, crisp, NOT painterly.'''
JOBS = [
    ('S1_常用_券入口默认', 'CRITICAL: the selected bright-gold tab is the FIRST tab "常用" (not 船只). Exactly TWO cards: (1) 速效治疗药水, potion icon ×2, "240  原礼包 120", $1.99, 2 dots first lit, left arrow greyed, 用券 ×1. (2) 通用加速礼包, speed-up chevron icon ×2, "通用加速合计 26.4小时  原礼包 13.2小时", line "另含（同样×2）：钻石 5,000　VIP点数 5,000", $4.99, 3 dots first lit, left arrow greyed. Bottom hint 同类多价位：左右箭头切换，圆点=第几档. No ship items. Lower list area plain parchment.'),
    ('S2_英雄_从异国美酒59.99跳入', '"英雄" tab selected. FOUR cards. The FIRST card 异国美酒 is the located target: keep its thick glowing gold highlight border and the small red corner tag 刚才的礼包; its price $59.99 sits between two active arrows with the MIDDLE of 3 dots highlighted. 传奇信物礼包 has 2 dots, first selected, left arrow greyed. 英雄美酒礼包 and 冒险阅历礼包 are single-tier: NO arrows, NO dots.'),
    ('S3_船只', '"船只" tab selected. Two single-tier cards 船只材料礼包 and 船只养成礼包: NO arrows, NO dots on either. Leave the empty lower list area as plain parchment.'),
    ('S4_海妖_含售罄档', '"海妖" tab selected. 海妖驯养礼包: 2 dots, second selected, RIGHT arrow greyed. 地牢药水包: its $0.99 price button is a GREYED/desaturated disabled version of the same gold button, red text 已购买 under the dots; 3 dots, first selected, left arrow greyed, right arrow active. Leave the empty lower list area as plain parchment.'),
    ('S5_切档状态对照', '"常用" tab selected. FIVE stacked cards demonstrating arrow states: (1) 通用加速 $4.99 first tier — left arrow greyed; (2) $9.99 middle — both arrows active; (3) $19.99 last — right arrow greyed; (4) $9.99 with GREYED disabled price button and red 已购买; (5) 英雄美酒礼包 single tier — no arrows, no dots.'),
]
manifest = []
for title, detail in JOBS:
    tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
    layout = ROOT / 'layout_v21b' / f'{title}_布局.png'
    assert layout.is_file(), layout
    task = dict(schema_version=1, task_id=tid, status='pending', type='ui_reskin',
                user_prompt=title + '；多倍券专区 v2：四类页签 + 现役箭头/档位点切档，按 X3 原生样式出效果图。',
                goal='供用户确认专区分类与非文字切档；布局、数量、价格必须与图#1 一致，按钮/关闭键/字体照现役。',
                params=dict(model='gpt', aspect_ratio='9:16',
                            reference_images=[str(layout), str(PARENT / 'refs/native_gift.webp'), str(PARENT / 'refs/native_shop.png')],
                            prompt=COMMON + '\nLAYOUT: ' + detail,
                            output_dir=str(ROOT / 'candidates_v21b' / title), output_filename=title + '.png', postprocess='none'),
                started_at=None, finished_at=None,
                result=dict(saved_to=[], candidates=[], history_lines_appended=0, backend=None),
                error=None, retry_count=0, created_by='main-agent')
    (SKILL / 'state/tasks' / f'{tid}.json').write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding='utf-8')
    manifest.append(dict(task_id=tid, title=title))
(ROOT / 'media_tasks_v21b.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(manifest, ensure_ascii=False))

"""Prepare independent atomic image tasks; generation is owned by media-workers."""
from pathlib import Path
import datetime
import json
import secrets

ROOT=Path(__file__).resolve().parent
SKILL=Path(r'C:\Users\linkang\.agents\skills\x3-media')
common='''You are a mobile game UI reskin engine. IMAGE 1 is a content/layout reference assembled with TRUE X3 item icons. Keep its exact card count, titles, item identities, all Chinese labels, prices and numeric quantities. Erase its rough flat drawing style. IMAGE 2 is an actual live X3 shop screenshot: copy the native parchment panels, brown/gold frames, text treatment and readable game font. IMAGE 3 is an actual X3 gift screenshot: use its existing gold purchase button, circular close control, cream reward surfaces and brown-gold typography. Do not invent a different design system, phone frame, 3D text or extra navigation. Remove editor toolbar and red QA rectangles from the style source; those are not game controls. This is a first-pass SCREEN MOCKUP, not a final game asset; Chinese text IS required. Output ONE cohesive portrait 9:16 full-screen image, no collage or annotation board. Keep original item icons recognizable, not replacement objects. The current coupon inventory is three and countdown 05:21, both illustrative. Only white-listed item quantities double. Diamond, VIP and bonus points remain original; do not double them. Do not display internal SKU IDs or player R-level identifiers in game UI. No pictorial fake gameplay, no marketing characters covering cards. Native close button once, no extra close buttons.'''
jobs=[
('01_双倍礼包专区_首屏','01_专页首屏_结构参考.png',
 'This is the FIRST viewport of one vertically scrollable coupon gift page. EXACTLY SIX cards in two columns and three rows: 速效治疗药水 $1.99, 通用加速礼包 $4.99, 传奇信物礼包 $9.99, 英雄美酒礼包 $4.99, 冒险阅历礼包 $4.99, 船只材料礼包 $4.99. Preserve every base→coupon quantity in image 1. Show the native-style 切换档位 button ONLY on the first three multi-price cards; other cards have one selected SKU. Recommended tier shown initially is an illustrative lower tier, while actual default will use existing player spending-tier rules. Keep all card contents separated without collisions. In speed-up card show 1小时/5分钟/1分钟 each 12→24; diamond2500 and 100VIP×25 remain unchanged. All approved gifts are reached by vertical scrolling; do not add tab navigation or a different page per price.'),
('02_双倍礼包专区_下滑','02_专页下滑_结构参考.png',
 'This is the SCROLLED viewport of the SAME page and same design. EXACTLY FOUR cards in two columns: 船只养成礼包 $19.99, 海妖驯养礼包 $4.99, 异国美酒 $19.99, 地牢药水包 $0.99. Keep all exact item identities and base→coupon quantities from image 1. Show 切换档位 ONLY on 海妖驯养/异国美酒/地牢药水 cards, not the single selected-tier 船只养成 card. Leave natural remaining scroll-space; do not invent more products. Header and coupon information remain visible and consistent with the first viewport.'),
('03_原礼包购买引导_有可用券','03_原入口购买引导_结构参考.png',
 'Create the two-choice NATIVE purchase guidance modal over the EXACT existing X3 异国美酒 gift screenshot. Preserve the original gift panel, original $19.99 gold purchase button and all underlying artwork, dimmed by a normal modal mask. ONE new native cream-gold modal, title 本礼包可使用双倍券. Content 前往双倍礼包专区 / 使用1张券，异国美酒 10 → 20 / 跳转不扣费，购买成功后扣券. Two native buttons in one row: 双倍购买 and 原价购买. A single native close control belongs to this new modal; underlying close remains dimmed as part of the existing screenshot. 双倍购买 navigates to the dedicated page and locates the SAME $19.99 wine tier, it does not pay immediately. 原价购买 continues normal payment without a coupon. Do not add coupon claiming, do not ask a user to claim again: this state is AFTER claiming a matching coupon, only during an active event. Do not use P2 ape artwork or P2 bright-green buttons; all visible surfaces and fonts must remain native X3. Keep exact 10→20 and $19.99 unchanged.'),
]
manifest=[]
for title,layout,detail in jobs:
    tid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)
    task=dict(schema_version=1,task_id=tid,status='pending',type='ui_reskin',
       user_prompt=title+'；按已确认19SKU、先领券、有券才引导、R级默认档和手动切档出视觉候选。',
       goal='供用户确认新增双倍礼包专区与原入口购买引导；内容和数量准确，沿用真实X3控件/字体/按钮，避免跳转再找礼包。',
       params=dict(model='gpt',aspect_ratio='9:16',reference_images=[str(ROOT/layout),str(ROOT/'refs/native_shop.png'),str(ROOT/'refs/native_gift.webp')],
                   prompt=common+'\n'+detail,output_dir=str(ROOT/'candidates'/title),output_filename=title+'.png',postprocess='none'),
       started_at=None,finished_at=None,result=dict(saved_to=[],candidates=[],history_lines_appended=0,backend=None),error=None,retry_count=0,created_by='main-agent')
    (SKILL/'state/tasks'/f'{tid}.json').write_text(json.dumps(task,ensure_ascii=False,indent=2),encoding='utf-8')
    manifest.append(dict(task_id=tid,title=title))
(ROOT/'media_tasks.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False))

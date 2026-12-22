"""专区 v2 结构布局稿（图#1）：真道具图标 + ItemObtain 现役箭头贴图，按屏生成 HTML，chrome 截图。
只锁内容与位置，视觉在 AI reskin 时全部重画。数量来自 19SKU 经营报告 ground_truth.json。"""
from pathlib import Path
import base64, json, shutil, subprocess, tempfile

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
GT = Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_多倍券_SKU购买力对照_20261109\ground_truth.json')
DEC = json.loads((PARENT / 'decisions.json').read_text(encoding='utf-8'))
CAT = {x['id']: x for x in json.loads(GT.read_text(encoding='utf-8'))['catalog'] if x['selected']}
ICON = {k: Path(v) for k, v in DEC['icons'].items()}
ICON['dstam_s'] = ICON['4901005']; ICON['dstam_m'] = ICON['4901006']; ICON['dstam_l'] = ICON['4901007']

def b64(p):
    p = Path(p)
    mime = 'image/webp' if p.suffix == '.webp' else 'image/png'
    return f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode()

ARROW = b64(ROOT / '_assets/img_ledger_anniu_jiantou2.png')
GOLD = b64(ROOT / '_assets/img_cm_anniu1_gold.png')
TAB_ON = b64(ROOT / '_assets/img_cm_anniu_fenye3.png')
COUPON = b64(ROOT / '_assets/coupon_x2.png')
POINT_ICON = b64(ROOT / '_assets/points_icon.png')
# 礼包自带积分 = Pack__PackPrice.Points（每 $1 = 10 点）
POINTS = {0.99: 10, 1.99: 20, 2.99: 30, 4.99: 50, 9.99: 100, 19.99: 200, 59.99: 600, 99.99: 1000}

def fmt(n):
    return f'{int(n):,}' if float(n).is_integer() else f'{n:g}'

SPEED_LBL = {'11004': '1h', '11002': '5m', '11001': '1m'}
VIP_ICON = ROOT / '_assets/vip_icon.png'

def tiles(sku):
    """翻倍区 = bonus_items（数量 ×2）；不翻倍区 = unchanged_items（原量，小图标，不加任何标记）。"""
    x = CAT[sku]
    dbl = [(ICON[b['id']], fmt(b['base'] * 2), SPEED_LBL.get(b['id'], '')) for b in x['bonus_items']]
    keep = [((VIP_ICON if u['id'] == '2022' else ICON[u['id']]), fmt(u['base'])) for u in x['unchanged_items']]
    return dbl, keep

def card(title, skus, cur, state='normal', locate=False, sold=None, single_note=''):
    """state: normal / first / last / soldout ; cur = index in skus"""
    n = len(skus); sku = skus[cur]; x = CAT[sku]
    dbl, keep = tiles(sku)
    dz = ''.join(f'<div class="tile"><img src="{b64(i)}">{f"<span class=lbl>{l}</span>" if l else ""}<span class="x2">×2</span><span class="qty{" long" if len(q)>5 else ""}">x{q}</span></div>' for i, q, l in dbl)
    kz = ''.join(f'<div class="tile sm"><img src="{b64(i)}"><span class="qty">x{q}</span></div>' for i, q in keep)
    items = f'<div class="dz">{dz}</div>' + (f'<div class="kz">{kz}</div>' if kz else '')
    cyc = '本期限购1'
    disabled = state == 'soldout'
    btn_txt = f"${x['price']:.2f}"
    sub = '已购买' if disabled else ''
    pill = f'<div class="pill"><img src="{POINT_ICON}">{POINTS[x["price"]]}</div>'
    cpn = '' if disabled else f'<img class="cpn" src="{COUPON}">'
    if n > 1:
        left_dim = 'dim' if cur == 0 else ''
        right_dim = 'dim' if cur == n - 1 else ''
        dots = ''.join(f'<i class="{"on" if k == cur else ""}"></i>' for k in range(n))
        sw = f'''<div class="sw"><img class="arw {left_dim}" src="{ARROW}"><div class="bw"><div class="btn {"off" if disabled else ""}" style="background-image:url({GOLD})">{btn_txt}</div>{cpn}</div><img class="arw r {right_dim}" src="{ARROW}"></div>{pill}<div class="dots">{dots}</div>'''
    else:
        sw = f'''<div class="sw"><div class="bw"><div class="btn" style="background-image:url({GOLD})">{btn_txt}</div>{cpn}</div></div>{pill}'''
    loc = ' locate' if locate else ''
    tag = '<div class="loctag">刚才的礼包</div>' if locate else ''
    return f'''<div class="card{loc}">{tag}<div class="ttl">{title}<span class="cyc">{cyc}</span></div>
<div class="body"><div class="items">{items}</div><div class="buy">{sw}{f'<div class="sub warn">{sub}</div>' if sub else ""}</div></div></div>'''

TABS0 = None

def page(active, cards, note=''):
    tabs = ''.join(f'<div class="tab {"on" if t == active else ""}" {"style=\"background-image:url(%s)\"" % TAB_ON if t == active else ""}>{t}</div>' for t in TABS)
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1920px;background:#5b7a46;font-family:"Microsoft YaHei",sans-serif;color:#4a2c14;overflow:hidden}}
.panel{{position:absolute;left:30px;top:70px;width:1020px;height:1800px;background:#e9d3a6;border:8px solid #8a5a2b;border-radius:18px}}
.head{{height:120px;background:#8a5a2b;color:#fff3d6;font-size:60px;font-weight:bold;padding:22px 40px}}
.close{{position:absolute;right:16px;top:14px;width:92px;height:92px;border-radius:50%;background:#5a3a1e;border:5px solid #d9b25c;color:#fff3d6;font-size:60px;text-align:center;line-height:78px}}
.info{{margin:18px 30px 0;height:96px;background:#f6e7c4;border:3px solid #c9a46a;border-radius:10px;padding:14px 26px;font-size:36px}}
.info b{{font-size:40px}} .info .t{{float:right;font-size:36px;margin-top:8px}}
.tabs{{display:flex;gap:14px;margin:20px 30px 0}}
.tab{{flex:1;height:96px;border-radius:10px;background:#a77a48;color:#f6e7c4;font-size:44px;font-weight:bold;text-align:center;line-height:96px;background-size:100% 100%}}
.tab.on{{color:#5a3010}}
.list{{margin:18px 30px 0}}
.card{{position:relative;background:#f6e7c4;border:4px solid #c9a46a;border-radius:12px;margin-bottom:16px;padding:12px 20px 12px}}
.card.locate{{border:8px solid #ffcc33;box-shadow:0 0 26px 8px rgba(255,204,51,.85)}}
.loctag{{position:absolute;right:-6px;top:-6px;background:#c0392b;color:#fff;font-size:28px;padding:4px 16px;border-radius:0 10px 0 10px}}
.ttl{{font-size:44px;font-weight:bold;color:#fff3d6;background:#8a5a2b;display:inline-block;padding:4px 30px 4px 18px;border-radius:6px}}
.cyc{{font-size:28px;font-weight:normal;margin-left:22px;color:#f1d9a6}}
.body{{display:flex;margin-top:10px}}
.items{{flex:1;min-width:0;display:flex;align-items:flex-end;gap:14px;flex-wrap:wrap}}
.dz{{display:flex;gap:10px;padding:8px;background:linear-gradient(#ffe7a0,#f3c862);border:3px solid #d9a63a;border-radius:12px}}
.kz{{display:flex;gap:8px;padding-bottom:6px}}
.tile{{position:relative;width:104px;height:104px;background:linear-gradient(#e9b867,#c98a3a);border:3px solid #9a6a2a;border-radius:8px}}
.tile img{{position:absolute;left:6px;top:4px;width:86px;height:86px;object-fit:contain}}
.tile .qty{{position:absolute;right:5px;bottom:1px;color:#fff;font-size:26px;font-weight:bold;text-shadow:0 0 3px #000,0 0 3px #000}}
.tile .lbl{{position:absolute;left:6px;top:2px;color:#fff;font-size:22px;font-weight:bold;text-shadow:0 0 3px #000}}
.tile .x2{{position:absolute;right:-10px;top:-10px;background:#d2442b;color:#fff;font-size:22px;font-weight:bold;padding:0 7px;border-radius:12px;border:2px solid #fff3d6;white-space:nowrap;line-height:26px;height:30px;width:auto;display:inline-block}}
.tile .qty.long{{font-size:19px;right:2px}}
.tile.sm{{width:70px;height:70px;border-width:2px}} .tile.sm img{{left:4px;top:3px;width:58px;height:58px}} .tile.sm .qty{{font-size:18px}}

.it{{display:flex;align-items:center;margin:6px 0}}
.ic{{position:relative;margin-right:18px}} .ic img{{width:84px;height:84px;object-fit:contain;background:#e2c48c;border-radius:10px;display:block}}
.x2{{position:absolute;right:-10px;bottom:-6px;background:#d2442b;color:#fff;font-size:26px;font-weight:bold;padding:0 8px;border-radius:12px;border:2px solid #fff3d6}}
.orig{{font-size:24px;color:#8a7158;margin-left:10px}}
.nm{{font-size:30px}} .q{{font-size:38px;white-space:nowrap}} .q b{{color:#2f7d1e;font-size:42px}} .ar{{color:#8a5a2b}}
.keep{{font-size:24px;color:#7a5a3a;margin-top:4px;white-space:nowrap}}
.buy{{flex:0 0 360px;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.sw{{display:flex;align-items:center;gap:12px}}
.arw{{width:46px;height:84px}} .arw.r{{transform:scaleX(-1)}} .arw.dim{{filter:grayscale(1) brightness(.75);opacity:.45}}
.btn{{width:240px;height:96px;background-size:100% 100%;color:#fff;font-size:46px;font-weight:bold;text-align:center;line-height:96px;text-shadow:0 0 4px #6b3d00,0 0 4px #6b3d00}}
.btn.off{{filter:grayscale(1);opacity:.7}}
.dots{{margin-top:12px;display:flex;gap:14px}} .dots i{{width:18px;height:18px;border-radius:50%;background:#b89463;display:block}} .dots i.on{{background:#ffb400;box-shadow:0 0 6px #ff9a00;width:22px;height:22px;margin-top:-2px}}
.sub{{font-size:28px;margin-top:8px;color:#7a5a3a}} .sub.warn{{color:#b0392b}}
.bw{{position:relative}} .cpn{{position:absolute;right:-22px;bottom:-14px;height:46px;transform:rotate(-8deg)}}
.pill{{position:relative;margin-top:6px;width:210px;height:46px;background:#f6e2bd;border:2px solid #c9a46a;border-radius:8px;font-size:30px;color:#6a5440;text-align:center;line-height:42px}}
.pill:before{{content:'';position:absolute;left:30px;top:-12px;border:10px solid transparent;border-bottom-color:#c9a46a;border-top:0}}
.pill img{{height:34px;vertical-align:middle;margin:-4px 8px 0 0}}
.cp{{height:40px;vertical-align:middle}} .cpb{{height:58px;vertical-align:middle;margin-top:-8px}}
.note{{position:absolute;left:60px;bottom:30px;font-size:30px;color:#7a5a3a}}
</style></head><body><div class="panel"><div class="head">双倍礼包</div><div class="close">×</div>
<div class="info"><img class="cpb" src="{COUPON}"> <b>×3</b><span class="t">⏱ 05:21:40</span></div>
<div class="tabs">{tabs}</div><div class="list">{''.join(cards)}</div><div class="note">{note}</div></div></body></html>'''

TABS = ['推荐', '英雄', '船只与海妖']
TASK_ICON = ROOT / '_assets/task_icon.png'

FRAME_CSS = """
body{background:#14203a}
.bar{position:absolute;left:0;top:0;width:1080px;height:104px;background:linear-gradient(#22345e,#121d38);border-bottom:4px solid #c9a24a;color:#fff3d6;font-size:50px;font-weight:bold;padding:20px 32px}
.bar .cur{position:absolute;right:30px;top:20px;height:64px;background:#0c1428;border:2px solid #8a7340;border-radius:32px;padding:4px 26px 0 8px;font-size:40px}
.bar .cur img{height:54px;vertical-align:middle;margin-top:-6px}
.banner{position:absolute;left:0;top:108px;width:1080px;height:440px;overflow:hidden;background:radial-gradient(circle at 72% 55%,#3d5fa8 0,#1b2c57 45%,#0e1730 100%)}
.banner .art{position:absolute;right:60px;top:90px;height:260px;transform:rotate(-8deg)}
.banner .t1{position:absolute;left:34px;top:24px;font-size:58px;font-weight:bold;color:#fff3d6;text-shadow:0 3px 0 #3a2410}
.banner .tm{position:absolute;left:34px;top:108px;background:rgba(0,0,0,.55);color:#fff;font-size:34px;padding:6px 26px;border-radius:24px}
.banner .ds{position:absolute;left:34px;top:172px;color:#fff;font-size:30px}
.banner .info{position:absolute;right:30px;top:24px;width:72px;height:72px;margin:0;padding:0;background:#f2c230;border:4px solid #7a5a12;border-radius:10px;color:#5a3a00;font-size:50px;font-weight:bold;text-align:center;line-height:60px}
.tabs{position:absolute;left:0;top:552px;width:1080px;margin:0;padding:10px 26px;background:#2a1c10}
.tab{height:84px;line-height:84px;font-size:40px}
.list{position:absolute;left:0;top:666px;width:1080px;margin:0;padding:0 26px}
.list.task{top:566px}
.card{margin-bottom:12px;padding:8px 18px}
.foot{position:absolute;left:0;top:1690px;width:1080px;height:230px;background:linear-gradient(#2c3c66,#121d38);border-top:4px solid #c9a24a}
.back{position:absolute;left:24px;top:110px;width:140px;height:86px;background:#d9a63a;clip-path:polygon(0 50%,40% 0,40% 25%,100% 25%,100% 75%,40% 75%,40% 100%)}
.ftab{position:absolute;top:20px;width:200px;height:196px;border-radius:16px 16px 0 0;background:linear-gradient(#3b4f86,#1d2a50);border:3px solid #8a7340;text-align:center;color:#fff3d6;font-size:34px;font-weight:bold}
.ftab.on{background:linear-gradient(#ffe27a,#d9a63a);color:#4a2c10;border-color:#fff1b0}
.ftab img{height:110px;margin-top:14px;display:block;margin-left:auto;margin-right:auto}
.trow{position:relative;height:166px;margin-bottom:12px;background:#f6e7c4;border:4px solid #c9a46a;border-radius:12px}
.trow .td{position:absolute;left:24px;top:12px;font-size:36px;color:#4a2c14;font-weight:bold}
.trow .tile{position:absolute;left:24px;top:60px;width:92px;height:92px}
.trow .tile img{left:4px;top:4px;width:78px;height:78px}
.trow .pg{position:absolute;right:300px;top:84px;font-size:40px;font-weight:bold}
.pg.ok{color:#2f8a1e} .pg.no{color:#c0392b}
.trow .tb{position:absolute;right:26px;top:66px;width:230px;height:84px;border-radius:10px;font-size:40px;font-weight:bold;text-align:center;line-height:84px;color:#fff;text-shadow:0 0 3px #1d4a0a}
.tb.go{background:linear-gradient(#8fd45a,#4c9a26);border:3px solid #2f6a14}
.tb.grey{background:linear-gradient(#c9c9c9,#8e8e8e);border:3px solid #6a6a6a;text-shadow:none;color:#f2f2f2}
.tb.done{background:none;border:none;color:#7a5a3a;text-shadow:none}
"""

def frame(content, page_tab, list_cls=''):
    """活动组框架：照 UIActvMainPanel（顶部活动组标题栏 + 底部子活动页签栏）+ 子页 Top 区（UIActvTaskTemplate / UIActvCumRecharge 共用的 Top：标题、倒计时、说明、btn_info 规则按钮）。"""
    base = page('推荐', [])
    css = base[base.index('<style>') + 7: base.index('</style>')] + FRAME_CSS
    ft = ''.join(f'<div class="ftab {"on" if n == page_tab else ""}" style="left:{x}px"><img src="{b64(ic)}">{n}</div>'
                 for n, x, ic in [('领券', 230, ROOT / '_assets/coupon_x2.png'), ('礼包专区', 450, ROOT / '_assets/common_icon_pack.png')])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="bar">双倍礼包<div class="cur"><img src="{COUPON}"> ×3</div></div>
<div class="banner"><img class="art" src="{COUPON}"><div class="t1">双倍礼包</div><div class="tm">⏱ 5D 21:40:12</div><div class="ds">黑五专享！限时礼包双倍奖励！</div><div class="info">!</div></div>
{content}<div class="foot">{ft}<div class="back"></div></div></body></html>"""

def page_actv(active, cards):
    tabs = ''.join(f'<div class="tab {"on" if t == active else ""}" {"style=\"background-image:url(%s)\"" % TAB_ON if t == active else ""}>{t}</div>' for t in TABS)
    return frame(f'<div class="tabs">{tabs}</div><div class="list">{"".join(cards)}</div>', '礼包专区')

def trow(desc, prog, state):
    """state: done 已领取 / claim 可领取 / todo 未完成"""
    pc = 'ok' if state != 'todo' else 'no'
    # 用户 11-09：领券页不显示进度；未完成 = 前往
    btn = {'done': '<div class="tb done">已领取</div>', 'claim': '<div class="tb go">领取</div>', 'todo': '<div class="tb go">前往</div>'}[state]
    return f'<div class="trow"><div class="td">{desc}</div><div class="tile"><img src="{COUPON}"><span class="qty">x1</span></div>{btn}</div>'

def page_task():
    rows = [trow('累计登录 1 天', '1/1', 'done'), trow('累计登录 2 天', '2/2', 'claim'), trow('累计登录 3 天', '2/3', 'todo'),
            trow('活动期间累计充值 $5', '$5/$5', 'done'), trow('活动期间累计充值 $20', '$20/$20', 'claim'), trow('活动期间累计充值 $100', '$32/$100', 'todo')]
    return frame(f'<div class="list task">{"".join(rows)}</div>', '领券')

SCREENS = {
    'T1_领券_任务三态': page_task(),
    'S1_推荐_券入口默认': page_actv('推荐', [
        card('速效治疗药水', ['19220', '19221'], 0),
        card('异国美酒', ['11600', '11601', '11602'], 0),
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 0),
        card('英雄美酒礼包', ['2810016'], 0),
    ]),
    'S2_英雄_从异国美酒59.99跳入': page_actv('英雄', [
        card('异国美酒', ['11600', '11601', '11602'], 1, locate=True),
        card('传奇信物礼包', ['2810002', '2810006'], 0),
        card('英雄美酒礼包', ['2810016'], 0),
        card('冒险阅历礼包', ['2810077'], 0),
    ]),
    'S6_英雄_从酒馆特供传奇信物9.99跳入': page_actv('英雄', [
        card('异国美酒', ['11600', '11601', '11602'], 0),
        card('传奇信物礼包', ['2810002', '2810006'], 0, locate=True),
        card('英雄美酒礼包', ['2810016'], 0),
        card('冒险阅历礼包', ['2810077'], 0),
    ]),
    'S3_船只与海妖_含已购买': page_actv('船只与海妖', [
        card('船只材料礼包', ['2810025'], 0),
        card('船只养成礼包', ['2810030'], 0),
        card('海妖驯养礼包', ['2810037', '2810040'], 1),
        card('地牢药水包', ['4903005', '4903006', '4903007'], 0, state='soldout'),
    ]),
    'S5_切档状态对照': page_actv('推荐', [
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 0, state='first'),
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 1),
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 2, state='last'),
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 1, state='soldout'),
    ]),
}

if __name__ == '__main__':
    tmp = Path(tempfile.mkdtemp(prefix='v2layout_'))
    chrome = next(p for p in [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                              r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'] if Path(p).exists())
    out = ROOT / 'layout_v23c'; out.mkdir(exist_ok=True)
    for i, (name, html) in enumerate(SCREENS.items()):
        f = tmp / f's{i}.html'; f.write_text(html, encoding='utf-8')
        png = tmp / f's{i}.png'
        subprocess.run([chrome, '--headless', '--disable-gpu', f'--screenshot={png}', '--window-size=1080,1920',
                        '--hide-scrollbars', f.as_uri()], check=True, capture_output=True)
        shutil.copy(png, out / f'{name}_布局.png')
        print('ok', name)

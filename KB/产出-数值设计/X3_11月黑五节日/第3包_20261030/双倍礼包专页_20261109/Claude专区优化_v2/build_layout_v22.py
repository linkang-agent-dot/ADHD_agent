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
    sub = '已购买' if disabled else f'<img class="cp" src="{COUPON}"> ×1'
    if n > 1:
        left_dim = 'dim' if cur == 0 else ''
        right_dim = 'dim' if cur == n - 1 else ''
        dots = ''.join(f'<i class="{"on" if k == cur else ""}"></i>' for k in range(n))
        sw = f'''<div class="sw"><img class="arw {left_dim}" src="{ARROW}"><div class="btn {"off" if disabled else ""}" style="background-image:url({GOLD})">{btn_txt}</div><img class="arw r {right_dim}" src="{ARROW}"></div><div class="dots">{dots}</div>'''
    else:
        sw = f'''<div class="sw"><div class="btn" style="background-image:url({GOLD})">{btn_txt}</div></div>'''
    loc = ' locate' if locate else ''
    tag = '<div class="loctag">刚才的礼包</div>' if locate else ''
    return f'''<div class="card{loc}">{tag}<div class="ttl">{title}<span class="cyc">{cyc}</span></div>
<div class="body"><div class="items">{items}</div><div class="buy">{sw}<div class="sub {"warn" if disabled else ""}">{sub}</div></div></div></div>'''

TABS = ['常用', '英雄', '船只', '海妖']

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
.cp{{height:40px;vertical-align:middle}} .cpb{{height:58px;vertical-align:middle;margin-top:-8px}}
.note{{position:absolute;left:60px;bottom:30px;font-size:30px;color:#7a5a3a}}
</style></head><body><div class="panel"><div class="head">双倍礼包</div><div class="close">×</div>
<div class="info"><img class="cpb" src="{COUPON}"> <b>×3</b><span class="t">⏱ 05:21:40</span></div>
<div class="tabs">{tabs}</div><div class="list">{''.join(cards)}</div><div class="note">{note}</div></div></body></html>'''

SCREENS = {
    'S1_常用_券入口默认': page('常用', [
        card('速效治疗药水', ['19220', '19221'], 0),
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 0),
    ]),
    'S2_英雄_从异国美酒59.99跳入': page('英雄', [
        card('异国美酒', ['11600', '11601', '11602'], 1, locate=True),
        card('传奇信物礼包', ['2810002', '2810006'], 0),
        card('英雄美酒礼包', ['2810016'], 0),
        card('冒险阅历礼包', ['2810077'], 0),
    ]),
    'S6_英雄_从酒馆特供传奇信物9.99跳入': page('英雄', [
        card('异国美酒', ['11600', '11601', '11602'], 0),
        card('传奇信物礼包', ['2810002', '2810006'], 0, locate=True),
        card('英雄美酒礼包', ['2810016'], 0),
        card('冒险阅历礼包', ['2810077'], 0),
    ]),
    'S3_船只': page('船只', [
        card('船只材料礼包', ['2810025'], 0),
        card('船只养成礼包', ['2810030'], 0),
    ]),
    'S4_海妖_含售罄档': page('海妖', [
        card('海妖驯养礼包', ['2810037', '2810040'], 1),
        card('地牢药水包', ['4903005', '4903006', '4903007'], 0, state='soldout'),
    ]),
    'S5_切档状态对照': page('常用', [
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 0, state='first'),
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 1),
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 2, state='last'),
        card('通用加速礼包', ['2810042', '2810043', '2810045'], 1, state='soldout'),
        card('英雄美酒礼包', ['2810016'], 0),
    ]),
}

if __name__ == '__main__':
    tmp = Path(tempfile.mkdtemp(prefix='v2layout_'))
    chrome = next(p for p in [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                              r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'] if Path(p).exists())
    out = ROOT / 'layout_v22'; out.mkdir(exist_ok=True)
    for i, (name, html) in enumerate(SCREENS.items()):
        f = tmp / f's{i}.html'; f.write_text(html, encoding='utf-8')
        png = tmp / f's{i}.png'
        subprocess.run([chrome, '--headless', '--disable-gpu', f'--screenshot={png}', '--window-size=1080,1920',
                        '--hide-scrollbars', f.as_uri()], check=True, capture_output=True)
        shutil.copy(png, out / f'{name}_布局.png')
        print('ok', name)

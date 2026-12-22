"""Pure design: freeze approved decisions, native item assets and layout references."""
from pathlib import Path
import base64
import datetime
import html
import json
import re
import secrets
import shutil
import subprocess
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'refs';ASSETS.mkdir(exist_ok=True)
GT=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_多倍券_SKU购买力对照_20261109\ground_truth.json')
gt=json.loads(GT.read_text(encoding='utf-8'))
byid={x['id']:x for x in gt['catalog']}
selected=[byid[i] for i in gt['selected_ids']]
families={}
for c in selected:families.setdefault(c['family'],[]).append(c)
for group in families.values():group.sort(key=lambda c:c['price'])
raw=json.loads((GT.parent/'sources/configuration.json').read_text(encoding='utf-8'))
itemcfg={x['ID']:x for x in raw['items']}
native_root=Path(r'C:\x3-project\client\Assets\Res\UI')
paths=subprocess.run(['rg','--files','-g','*.png',str(native_root)],capture_output=True,check=True).stdout.decode('utf-8').splitlines()
pngs={Path(x).stem.lower():Path(x) for x in paths}
path_asset=Path(r'C:\x3-project\client\Assets\Res\Config\DisplayKey\Path_Item.asset')
dk_paths=dict(re.findall(r'- key: ([^\r\n]+)\r?\n\s+objPath: ([^\r\n]+)',path_asset.read_text(encoding='utf-8')))
icons={}
for c in selected:
    for item in c['bonus_items']+c['unchanged_items']:
        dk=itemcfg[item['id']]['DK_Icon']
        key=dk.removeprefix('DK_').lower()
        p=Path(r'C:\x3-project\client')/dk_paths[dk] if dk in dk_paths else pngs.get(key)
        if p and not p.is_file():p=None
        if p:
            dest=ASSETS/p.name
            if not dest.exists():shutil.copy2(p,dest)
            icons[item['id']]=str(dest)
assert all(x['id'] in icons for c in selected for x in c['bonus_items']), 'Missing native icon'
styles={
'native_shop.png':Path(r'C:\Users\linkang\Pictures\X3验收\wonder-debug\wonder商店验收.png'),
'native_gift.webp':ROOT.parent/'多倍券效果图_20261106/refs/pack_11600_原生实机.webp',
}
for name,p in styles.items():shutil.copy2(p,ASSETS/name)

def uri(p):return 'data:image/png;base64,'+base64.b64encode(Path(p).read_bytes()).decode()
def text(x,y,s,size=24,fill='#50341e',weight='normal'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}">{html.escape(str(s))}</text>'
def rect(x,y,w,h,fill='#f5dfad'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="#a97a32" stroke-width="3"/>'
def picture(x,y,p,w=54,h=54):return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="{uri(p)}"/>'
names=['速效治疗药水','通用加速礼包','传奇信物礼包','英雄美酒礼包','冒险阅历礼包','船只材料礼包','船只养成礼包','海妖驯养礼包','异国美酒','地牢药水包']
def layout(fams,name,subtitle):
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="1280" viewBox="0 0 720 1280"><rect width="720" height="1280" fill="#342619"/><g font-family="Microsoft YaHei">',
        rect(16,15,688,72,'#8a5828'),text(40,65,'双倍礼包',34,'#fff2cd','bold'),text(650,62,'×',35,'#fff2cd'),
        rect(22,104,676,90),text(40,141,'双倍券 ×3    剩余时间 05:21',25),text(40,176,'先领券 · 用券购买享额外奖励',23),text(26,229,subtitle,21,'#fff2cd')]
    for index,family in enumerate(fams):
        c=families[family][0];x=24+(index%2)*344;y=252+(index//2)*310
        svg += [rect(x,y,328,294),text(x+15,y+33,family,25,weight='bold'),text(x+15,y+63,'推荐档位',19)]
        row=y+80
        for item in c['bonus_items']:
            svg += [picture(x+12,row,icons[item['id']],40,40),text(x+60,row+17,item['name'],17),text(x+60,row+38,f'{item["base"]:,} → {item["base"]*2:,}',21)]
            row+=43
        # Excluded base rewards remain original; do not mislabel the entire package as doubled.
        if c['unchanged_items']:
            for j,item in enumerate(c['unchanged_items']):
                svg.append(text(x+12,y+216+j*19,f'{item["name"]} ×{item["base"]:,}（不翻倍）',14))
        else:svg.append(text(x+12,y+226,'消耗双倍券 ×1',17))
        svg += [rect(x+10,y+244,170,40,'#e5b342'),text(x+28,y+273,f'${c["price"]:.2f} 购买',22)]
        if len(families[family])>1:
            svg += [rect(x+190,y+244,128,40,'#e9cc83'),text(x+201,y+272,'切换档位',21)]
    svg += [text(30,1237,'礼包列表可上下滑动；到期/限购按原规则',21,'#fff2cd'),'</g></svg>']
    path=ROOT/(name+'.svg');path.write_text(''.join(svg),encoding='utf-8')
    return path
layouts=[layout(names[:6],'01_专页首屏_结构参考','当前展示：常用消耗与英雄养成'),layout(names[6:],'02_专页下滑_结构参考','向下滑动：船只、海妖、美酒与地牢')]
popup=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="1280"><g font-family="Microsoft YaHei">',
       f'<image width="720" height="1280" href="data:image/webp;base64,{base64.b64encode((ASSETS/"native_gift.webp").read_bytes()).decode()}"/>',
       '<rect width="720" height="1280" fill="black" opacity=".52"/>',rect(45,425,630,385),text(90,487,'本礼包可使用双倍券',31,weight='bold'),text(622,468,'×',30),
       text(90,548,'前往双倍礼包专区',27),text(90,591,'使用1张券，异国美酒 10 → 20',25),text(90,635,'跳转不扣费，购买成功后扣券',22),
       rect(84,691,260,70,'#e5b342'),text(128,738,'双倍购买',29),rect(366,691,260,70,'#e9cc83'),text(412,738,'原价购买',29),'</g></svg>']
popup_path=ROOT/'03_原入口购买引导_结构参考.svg';popup_path.write_text(''.join(popup),encoding='utf-8');layouts.append(popup_path)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    for path in layouts:
        page=b.new_page(viewport=dict(width=720,height=1280));page.goto(path.as_uri(),wait_until='load')
        page.screenshot(path=str(path.with_suffix('.png')));page.close()
    b.close()
decisions=dict(status='用户已确认业务方向；图片未定稿；未改游戏代码配置',approved_skus=gt['selected_ids'],
    families={f:[x['id'] for x in xs] for f,xs in families.items()},
    confirmed_by_user=['19SKU采用','独立双倍礼包专区与原入口两选项引导','P2先领券；仅持有对应可用券时弹','同类多价格按R级预展示，并可切换档位'],
    design_defaults=['明确原SKU优先于R级默认','关窗不下单、专区不重复弹引导','原价购买本笔不用券','沿用成功结算扣券及原等级/周期/限购/链档条件'],
    design_rules=[
      '19个SKU确认采用，不擅自扩到68候选或62个数据对照SKU',
      '增加独立双倍礼包专页，所有推荐礼包内容汇集在同一个可滑动页面',
      '先领券；仅活动有效且持有当前SKU可用券时，原购买入口出现双倍购买/原价购买选择',
      '双倍购买跳到专区并定位原SKU档位，不立即支付或扣券；原价购买沿原流程，不用券',
      '同类礼包合并多价位，按R级默认预展示，提供切换档位按钮',
      'R级仅影响默认展示，不作为切换或购买的新增门槛；原入口目标SKU优先于默认推荐',
      '关闭弹窗取消本次操作，不下单；专区自己的购买按钮不再触发同一个引导弹窗',
      '券在成功支付结算时消耗；失效、耗尽、价位不符、当前档未解锁时重新校验',
      '物料翻倍、钻石/VIP/积分原量；限购、周期、链档不因专区而绕过'],
    pending=['R级到默认价位映射需核现役代码/配置，尚未自设分档门槛',
             '默认档无匹配面额券时的推荐优先级，先按可用券与解锁条件过滤，再应用R级；具体策略待现役核实',
             '新两界面效果图待用户确认后，才进行界面代码实现'],
    screenshot_bases={k:str(v) for k,v in styles.items()},icons=icons,
    notes='结构参考仅锁内容和位置，不作为成品；视觉必须参考真实X3截图原生样式重绘。')
(ROOT/'decisions.json').write_text(json.dumps(decisions,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(families=len(families),skus=len(selected),layouts=[str(x.with_suffix('.png')) for x in layouts],native_icons=len(icons)),ensure_ascii=False))

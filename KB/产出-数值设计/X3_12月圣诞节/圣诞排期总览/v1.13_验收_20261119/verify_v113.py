import ast,hashlib,json,os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent; ROOT=OUT.parent
SOURCE=ROOT/'gen_christmas_schedule.py'; HTML=ROOT/'圣诞排期总览_20261119_v1.13.html'
before=json.loads((OUT/'before_data.json').read_text(encoding='utf-8'))
tree=ast.parse(SOURCE.read_text(encoding='utf-8-sig')); keys=set(before)
data={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in keys}
for k in ('SECTIONS','OWNERS','TICKETS','ATMOS'):
    assert json.loads(json.dumps(data[k],ensure_ascii=False))==before[k],k
changed=[i for i,(a,b) in enumerate(zip(before['COSMETICS'],data['COSMETICS'])) if a!=list(b)]
assert changed==[8],changed
returns,cards=data['COSMETICS'][8:10]
assert returns[4:7]==('12-16~22','第2包 12-09','已定')
assert all(s in returns[3] for s in ('弗莱彻103001','新圣诞皮（人选待定）'))
assert all(s in cards[3] for s in ('普通P1→英雄A','异族一期→艾琳娜97','普通P3→英雄B','异族二期→克里斯塔尔98'))
assert cards[4:7]==('P1 12-10~16 / 异族12-17~23 / P3 12-24~30 / 异族12-31~01-07','第1/2/3/4包（沿v1.10）','已定')
marker='B 按数据选定，11-19 用户授权，可调'
assert '11-19用户定' in returns[7] and '1月活动规划' in returns[7] and marker in cards[7]
assert '未开' in cards[7] and '不声称98实绩胜出' in cards[7]
assert data['VER'].startswith('v1.13')
iso=OUT/'isolated'; iso.mkdir(exist_ok=True); copy=iso/HTML.name; shutil.copy2(HTML,copy); assert copy.read_bytes()==HTML.read_bytes()
results=[]
with sync_playwright() as p:
    opts={'headless':True}
    if not Path(p.chromium.executable_path).is_file():opts['executable_path']=str(next(f for f in [Path(os.environ.get(k,'C:/Program Files'))/'Microsoft/Edge/Application/msedge.exe' for k in ('ProgramFiles(x86)','ProgramFiles')] if f.is_file()))
    b=p.chromium.launch(**opts)
    for label,target in [('final',HTML),('isolated',copy)]:
        page=b.new_page(viewport={'width':1800,'height':1100}); errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(target.as_uri(),wait_until='load'); page.evaluate('document.fonts.ready')
        text=page.locator('body').inner_text()
        assert '本次改动 · v1.13' in text and marker in text
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        table=page.locator('table').filter(has=page.get_by_role('columnheader',name='投放线',exact=True))
        for rowname in ('圣诞皮肤阶梯礼包 ×2（老 + 新）','大富翁 4 期各期卡'):
            row=table.locator('tr').filter(has=page.get_by_text(rowname,exact=True))
            assert row.locator('.tag.ok').inner_text()=='已定' and ('11-19用户定' in row.inner_text() or marker in row.inner_text())
        assert not errors and page.locator('script[src],link[href],iframe,img:not([src^="data:image/"])').count()==0
        page.screenshot(path=str(OUT/(label+'_top.png')))
        table.screenshot(path=str(OUT/(label+'_cosmetics.png')))
        table.locator('tr').filter(has=page.get_by_text('圣诞皮肤阶梯礼包 ×2（老 + 新）',exact=True)).evaluate("e=>e.scrollIntoView({block:'center',inline:'nearest'})")
        page.screenshot(path=str(OUT/(label+'_rows.png')))
        results.append({'path':str(target),'page_errors':errors,'selected_skins':[103001,'新圣诞皮人选待定'],'selected_cards':[97,98]})
        page.close()
    b.close()
result={'passed':True,'version':data['VER'],'changed_cosmetics_indexes':changed,'cosmetics':[returns,cards],'render':results,'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'html_sha256':hashlib.sha256(HTML.read_bytes()).hexdigest()}
(OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':True,'version':data['VER'],'selected_skins':[103001,'新圣诞皮人选待定'],'selected_cards':[97,98]},ensure_ascii=False))

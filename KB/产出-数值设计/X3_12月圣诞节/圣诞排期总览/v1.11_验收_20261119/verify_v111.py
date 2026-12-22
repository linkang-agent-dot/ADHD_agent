import ast,hashlib,json,os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent; ROOT=OUT.parent
SOURCE=ROOT/'gen_christmas_schedule.py'; HTML=ROOT/'圣诞排期总览_20261119_v1.11.html'
before=json.loads((OUT/'before_data.json').read_text(encoding='utf-8'))
keys={'COSMETICS','SECTIONS','OWNERS','TICKETS','ATMOS','VER','OUT_DATE'}
tree=ast.parse(SOURCE.read_text(encoding='utf-8-sig'))
data={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in keys}
for key in ('SECTIONS','OWNERS','TICKETS'):
    assert json.loads(json.dumps(data[key],ensure_ascii=False))==before[key],key+' unexpectedly changed'
changed=[i for i,(a,b) in enumerate(zip(before['COSMETICS'],data['COSMETICS'])) if a!=list(b)]
assert changed==[8,9],changed
returns,cards=data['COSMETICS'][8:10]
assert returns[4:7]==('12-16~22','第2包 12-09','已定')
assert cards[6]=='已定' and all(s in cards[3] for s in ['普通P1','英雄A','普通P3','英雄B','黑五4选2'])
assert '12-10~16' in cards[4] and '12-31~01-07' in cards[4]
assert '人选' in returns[7] and '待拍' in cards[7]
assert all('leader定，可调' in r[7] for r in (returns,cards))
assert data['VER'].startswith('v1.11')
isolated=OUT/'isolated'; isolated.mkdir(exist_ok=True); copy=isolated/HTML.name; shutil.copy2(HTML,copy)
assert copy.read_bytes()==HTML.read_bytes()
results=[]
with sync_playwright() as p:
    opts={'headless':True}
    if not Path(p.chromium.executable_path).is_file():opts['executable_path']=str(next(f for f in [Path(os.environ.get(k,'C:/Program Files'))/'Microsoft/Edge/Application/msedge.exe' for k in ('ProgramFiles(x86)','ProgramFiles')] if f.is_file()))
    b=p.chromium.launch(**opts)
    for label,target in [('final',HTML),('isolated',copy)]:
        page=b.new_page(viewport={'width':1800,'height':1100})
        errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(target.as_uri(),wait_until='load'); page.evaluate('document.fonts.ready')
        text=page.locator('body').inner_text()
        assert '本次改动 · v1.11' in text and 'W4 或阶段2' not in text
        assert '异族二期配英雄B' not in text
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        table=page.locator('table').filter(has=page.get_by_role('columnheader',name='投放线',exact=True))
        for rowname in ('返场皮肤阶梯礼包 ×2','大富翁 4 期各期卡'):
            row=table.locator('tr').filter(has=page.get_by_text(rowname,exact=True))
            assert row.locator('.tag.ok').inner_text()=='已定'
            assert 'leader定，可调' in row.inner_text()
        assert table.locator('.tag.miss').count()==0
        assert not errors and page.locator('script[src],link[href],iframe,img:not([src^="data:image/"])').count()==0
        page.screenshot(path=str(OUT/(label+'_top.png')))
        table.screenshot(path=str(OUT/(label+'_cosmetics.png')))
        table.locator('tr').filter(has=page.get_by_text('返场皮肤阶梯礼包 ×2',exact=True)).evaluate("e=>e.scrollIntoView({block:'center',inline:'nearest'})")
        page.screenshot(path=str(OUT/(label+'_rows.png')))
        wrap=table.locator('..'); wrap.evaluate('e=>e.scrollLeft=e.scrollWidth')
        page.screenshot(path=str(OUT/(label+'_notes.png')))
        results.append({'path':str(target),'page_errors':errors,'cosmetic_rows_changed':2,'gantt_owners_tickets_preserved':True})
        page.close()
    b.close()
result={'passed':True,'version':data['VER'],'changed_cosmetics_indexes':changed,'cosmetics':[returns,cards],'render':results,'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'html_sha256':hashlib.sha256(HTML.read_bytes()).hexdigest()}
(OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':True,'version':data['VER'],'changed_cosmetics_indexes':changed,'html_sha256':result['html_sha256']},ensure_ascii=False))

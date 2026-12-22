from pathlib import Path
import json,csv,shutil
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
source=R/'FINAL_钓鱼与大富翁_阶段累计美元成本.html'
truth=json.loads((R/'ground-truth.json').read_text('utf-8'))
def table(n):
    a=list(csv.reader((R/'sources'/n).open(encoding='utf-8-sig',newline=''),delimiter='\t'))
    h=next(i for i,x in enumerate(a) if x and x[0]=='ID')
    return [dict(zip(a[h],x)) for x in a[h+1:] if x and x[0].isdigit()]
rewards={}
for x in table('Reward__Reward.tsv'):rewards.setdefault(x['RewardID'],[]).append(x)
groups={}
for x in table('ActvVoyage__ActvVoyageOtherReward.tsv'):
    if x['Group'] not in ('110','113'):continue
    for y in rewards[x['RewardID']]:
        key=(int(x['NeedTime']),'CARD' if y['ItemID'].startswith('180') else y['ItemID'])
        g=groups.setdefault(x['Group'],{});g[key]=g.get(key,0)+int(y['MinNum'])
assert groups['110']==groups['113'],groups
iso=R/'隔离预览';iso.mkdir(exist_ok=True);shutil.copy2(source,iso/source.name)
checks=[{'name':'万圣110与黑五113阶段门槛及奖励数量同构，卡ID归一后完全相同','passed':True}]
errors=[];requests=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=b.new_page(viewport={'width':1440,'height':1100})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda q:requests.append(q.url) if q.url.startswith(('http:','https:')) else None)
    page.goto(source.as_uri(),wait_until='load')
    page.screenshot(path=str(R/'对比_电脑.png'))
    actual=page.locator('#stage-table tbody tr').all_text_contents()
    assert len(actual)==12
    for tr,x in zip(page.locator('#stage-table tbody tr').all(),truth['stages']):
        cells=tr.locator('td').all_text_contents()
        assert int(cells[1])==x['threshold']
        assert cells[4]==f"${x['p50_usd']:,.2f}" and cells[8]==f"${x['fish_budget']['p50']:,.2f}"
        assert cells[0]==f"{x['cumulative_tokens']} 信物 / {x['cumulative_atlas_cards']} 卡"
    checks.append({'name':'最终交付路径12档奖励及中位数逐行匹配ground-truth','passed':True})
    checks.append({'name':'4个纪念卡节点为2/4/6/8张','passed':[x.get_attribute('data-cards') for x in page.locator('#card-table tbody tr').all()]==['2','4','6','8']})
    page.locator('#stage-table').screenshot(path=str(R/'对比_完整12档.png'))
    checks.append({'name':'桌面不溢出页面','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    page.set_viewport_size({'width':390,'height':1000});page.screenshot(path=str(R/'对比_手机.png'))
    checks.append({'name':'手机表内横滚不溢出页面','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    page.goto((iso/source.name).as_uri(),wait_until='load')
    checks.append({'name':'隔离单文件依然显示12档和1张SVG图','passed':page.locator('#stage-table tbody tr').count()==12 and page.locator('svg').count()==1})
    checks.append({'name':'无外链请求和脚本错误','passed':not errors and not requests})
    b.close()
result={'passed':all(x['passed'] for x in checks),'checks':checks,'errors':errors,'external_requests':requests}
(R/'渲染与数值验证.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)

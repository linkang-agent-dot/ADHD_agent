"""Render the reviewed numeric-v1 handoff; read WT, write KB only.

The pending plan describes intent. Actual item names, rewards, prices, gates and
late text fixes are read from TSV. Verification is never inferred from export
logs: only verification_numeric_v1.json may supply independent acceptance.
"""
from pathlib import Path
from collections import defaultdict
import csv, datetime, hashlib, html, io, json, re
import markdown
import sys

R = Path(__file__).resolve().parents[1]
E = R / '数值配置_v1_1502'
W = Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
sources = {}


def verify_report(output_subdir='说明页浏览器验收'):
    """Check the actual output without regenerating it; no controlled browser."""
    import functools, http.server, shutil, threading, urllib.parse
    from playwright.sync_api import sync_playwright
    p=E/'数值配置_v1说明.html';o=E/output_subdir;o.mkdir(exist_ok=True)
    isolated=o/'隔离单文件';isolated.mkdir(exist_ok=True)
    shutil.copyfile(p,isolated/'numeric_v1.html')
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            if self.path=='/favicon.ico':self.send_response(204);self.end_headers();return
            super().do_GET()
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(E)))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    root=f'http://127.0.0.1:{srv.server_port}/';url=root+urllib.parse.quote(p.name)
    checks=[];errors=[];outside=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--disable-gpu'])
        page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda req:outside.append(req.url) if not req.url.startswith(root) else None)
        response=page.goto(url,wait_until='networkidle');assert response.ok
        assert hashlib.sha256(response.body()).hexdigest()==digest
        if output_subdir.startswith('配置MR拆分/'):
            expected_iid=json.loads((E/'配置MR拆分/mr_readback.json').read_text(encoding='utf-8'))['iid']
            assert page.locator('#config-mr-current a').get_attribute('href').endswith('/'+str(expected_iid))
            assert '507／508' in page.locator('#config-mr-current').inner_text()
            assert '21档（16＋5）' in page.locator('#config-mr-current').inner_text()
        box_mode='--box-ev-qa' in sys.argv or page.locator('#box-ev-data').count()==1
        tab_count=12 if '--coin-qa' in sys.argv or box_mode else 11 if '--bp-qa' in sys.argv else 10
        assert page.locator('[role=tab]').count()==tab_count
        if tab_count==12:
            assert page.locator('[role=tab]').first.get_attribute('id')=='tab-11'
            assert page.locator('[role=tabpanel]').first.get_attribute('id')=='panel-11'
            assert page.locator('#tab-11').get_attribute('aria-selected')=='true'
            assert page.locator('#panel-11').is_visible()
            coin_text=page.locator('#panel-11').inner_text()
            assert all(t in coin_text for t in ['293.2167507185','499.6861','799.6361','0.5864','3791001','3791002','5230'])
            coin_data=json.loads(page.locator('#coin-unit-data').inner_text())
            assert coin_data['slot_ref']=='f28549cb5ef4aa68e2cd0f3ab4143c8e879c0b87'
            assert coin_data['reference_ref']=='114838bf63f053cd85c0c309568e237bb3b5aada'
            if box_mode:
                box_data=json.loads(page.locator('#box-ev-data').inner_text())
                assert box_data['medal_anchor']['medal_gems']==24
                assert all(x in coin_text for x in ['351.653680','389.696791','9.7622%','1.214559168','729.65'])
        if tab_count>=11:
            assert page.locator('#bp-draft-banner').count()==1
            new_text=page.locator('#panel-10').inner_text()
            assert all(t in new_text for t in ['1925','2232','4460','3791201','103794','103795','BuyLv'])
        assert page.locator('#panel-1 table').nth(0).locator('tbody tr').count()==21
        assert '152,498' in page.locator('#panel-1').inner_text()
        assert '绿茵之星（180079）' in page.locator('#panel-1').inner_text()
        assert '已满级' in page.locator('#panel-1').inner_text()
        assert '不限次数' in page.locator('#panel-1').inner_text()
        assert page.locator('#panel-2 table').nth(0).locator('tbody tr').count()==13
        assert '参考 P2 兑换币宝箱' in page.locator('#panel-2').inner_text()
        assert '星璃兑换币宝箱（3791003）' in page.locator('#panel-2').inner_text()
        assert page.locator('#panel-3 table').count()==2
        assert page.locator('#panel-5 table').nth(1).locator('tbody tr').count()==6
        for width,height in [(1440,1000),(390,844)]:
            page.set_viewport_size({'width':width,'height':height})
            for i in range(tab_count):
                page.locator(f'#tab-{i}').click();page.evaluate('window.scrollTo(0,0)')
                assert page.locator('[role=tabpanel]:visible').count()==1
                assert page.locator(f'#panel-{i}').is_visible()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,i)
                assert page.locator(f'#tab-{i}').get_attribute('aria-selected')=='true'
                path=o/f'tab_{i:02}_{width}.png';page.screenshot(path=str(path),full_page=True)
                checks.append({'width':width,'tab':i,'heading':page.locator(f'#panel-{i} > h2').first.inner_text(),'screenshot':str(path),'passed':True})
                if tab_count>=11 and i==10:
                    for slug,title in [('plan','两种处理办法'),('levels','新老虎机BP：20级完整实物清单'),('budgets','各R预算路径与能走到哪')]:
                        heading=page.get_by_role('heading',name=title,exact=True)
                        heading.evaluate('(e)=>{const n=document.querySelector(".tabs");window.scrollTo(0,scrollY+e.getBoundingClientRect().top-n.getBoundingClientRect().height-24)}')
                        assert heading.evaluate('(e)=>e.getBoundingClientRect().top>=document.querySelector(".tabs").getBoundingClientRect().bottom')
                        page.screenshot(path=str(o/f'bp_{slug}_{width}.png'),full_page=False)
                if tab_count==12 and i==11:
                    page.locator('#panel-11 > h2').evaluate('(e)=>{const n=document.querySelector(".tabs");window.scrollTo(0,scrollY+e.getBoundingClientRect().top-n.getBoundingClientRect().height-24)}')
                    page.screenshot(path=str(o/f'coin_top_{width}.png'),full_page=False)
                    coin_headings=[('procurement','附表一：直购与全来源取得成本'),('return','期望返还主表：同一24钻勋章标尺'),('reference','福箱已有基准：历史711与本期719分开')] if box_mode else [('procurement','① 直购口径：每个主链礼包的边际价与均价'),('return','③ 期望返还口径：按主池实际产物与商店兑现'),('reference','往期同类：同样拆成采购、综合来源、返还三账')]
                    for slug,title in coin_headings:
                        heading=page.get_by_role('heading',name=title,exact=True)
                        heading.evaluate('(e)=>{const n=document.querySelector(".tabs");window.scrollTo(0,scrollY+e.getBoundingClientRect().top-n.getBoundingClientRect().height-24)}')
                        assert heading.evaluate('(e)=>e.getBoundingClientRect().top>=document.querySelector(".tabs").getBoundingClientRect().bottom')
                        page.screenshot(path=str(o/f'coin_{slug}_{width}.png'),full_page=False)
                    figure=page.locator('#panel-11 .coin-chart')
                    figure.evaluate('(e)=>{const n=document.querySelector(".tabs");window.scrollTo(0,scrollY+e.getBoundingClientRect().top-n.getBoundingClientRect().height-24)}')
                    assert figure.evaluate('(e)=>e.getBoundingClientRect().top>=document.querySelector(".tabs").getBoundingClientRect().bottom')
                    figure.screenshot(path=str(o/f'coin_chart_{width}_left.png'))
                    if width==390:
                        figure.evaluate('(e)=>e.scrollLeft=e.scrollWidth')
                        assert figure.evaluate('(e)=>e.scrollLeft>0 && e.scrollLeft+e.clientWidth>=e.scrollWidth-2')
                        figure.screenshot(path=str(o/f'coin_chart_{width}_right.png'))
        page.locator('#tab-1').click()
        mobile_shop=page.locator('#panel-1 .table-wrap').nth(0)
        mobile_shop.evaluate('(e)=>{e.scrollLeft=e.scrollWidth}')
        assert mobile_shop.evaluate('(e)=>e.scrollLeft>0 && e.scrollLeft+e.clientWidth>=e.scrollWidth-2')
        mobile_shop.screenshot(path=str(o/'shop_ROI_mobile_right.png'))
        card_views=[]
        for width,height in [(1440,1000),(390,1100)]:
            page.set_viewport_size({'width':width,'height':height})
            heading=page.get_by_role('heading',name='名单、实际等级组与本期限额',exact=True)
            heading.evaluate('(e)=>{const n=document.querySelector(".tabs");window.scrollTo(0,scrollY+e.getBoundingClientRect().top-n.getBoundingClientRect().height-24)}')
            assert heading.evaluate('(e)=>e.getBoundingClientRect().top>=document.querySelector(".tabs").getBoundingClientRect().bottom')
            card_wrap=page.locator('#panel-1 .table-wrap').nth(3)
            assert '从零买满本期限购可到' in card_wrap.inner_text()
            for side in ['left','right']:
                card_wrap.evaluate('(e,s)=>{e.scrollLeft=s==="left"?0:e.scrollWidth}',side)
                path=o/f'return_cards_{width}_{side}.png';page.screenshot(path=str(path),full_page=False)
                card_views.append({'width':width,'height':height,'side':side,'screenshot':str(path),'heading_visible_below_sticky_navigation':True})
        page.locator('#tab-0').click();page.locator('#tab-0').focus();page.keyboard.press('ArrowRight')
        assert page.locator('#tab-1').get_attribute('aria-selected')=='true'
        page.keyboard.press('End');assert page.locator('#tab-10' if tab_count==12 else f'#tab-{tab_count-1}').get_attribute('aria-selected')=='true'
        if tab_count==12:
            page.keyboard.press('Home');assert page.locator('#tab-11').get_attribute('aria-selected')=='true'
        page.emulate_media(media='print');assert page.locator('[role=tabpanel]:visible').count()==tab_count
        assert page.locator('img[src]:not([src^="data:"])').count()==0
        payload=json.loads(page.locator('#numeric-v1-data').inner_text())
        page.emulate_media(media='screen')
        isolated_url=root+urllib.parse.quote(output_subdir+'/隔离单文件/numeric_v1.html')
        response=page.goto(isolated_url,wait_until='networkidle')
        assert response.ok and hashlib.sha256(response.body()).hexdigest()==digest
        page.locator('#tab-5').click();assert '$304.93' in page.locator('#panel-5').inner_text()
        assert not errors and not outside
        browser.close()
    srv.shutdown()
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,'Source changed during verification'
    receipt={'independentVerificationLoaded':payload['verification'] is not None,'deliveredPath':str(p),'htmlSHA256':digest,'checks':checks,'returnCardTableViews':card_views,'keyboardPassed':True,'printAllPanels':tab_count,'isolatedSingleFile':True,'externalRequests':outside,'javascriptErrors':errors,'validationBoundary':'Report HTML only; not game UI/runtime/payment acceptance.'}
    (o/'浏览器验收.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'viewports':len(checks),'javascriptErrors':errors,'externalRequests':outside,'htmlSHA256':digest},ensure_ascii=False))


if '--verify' in sys.argv:
    verify_report('福箱期望返还_浏览器验收' if '--box-ev-qa' in sys.argv else '单币价值_浏览器验收' if '--coin-qa' in sys.argv else 'BP累充草案_浏览器验收' if '--bp-qa' in sys.argv else '配置MR拆分/说明页浏览器验收' if '--config-mr-qa' in sys.argv else '说明页浏览器验收')
    raise SystemExit(0)


def read(p):
    raw = p.read_bytes()
    sources[str(p)] = hashlib.sha256(raw).hexdigest()
    return raw


def load(p):
    return json.loads(read(p).decode('utf-8-sig'))


def table(name, source=False):
    p = E / ('source_' + name + '.tsv') if source else W / 'gdconfig/tsv' / (name + '.tsv')
    a = list(csv.reader(io.StringIO(read(p).decode('utf-8-sig')), delimiter='\t'))
    return [dict(zip(a[5], row)) for row in a[6:] if row and row[0]]


def mdtable(headers, rows):
    return '\n|' + '|'.join(headers) + '|\n|' + '|'.join('---' for _ in headers) + '|\n' + ''.join('|'+'|'.join(str(v).replace('|', '／').replace('\n',' ') for v in row)+'|\n' for row in rows) + '\n'


def number(v, digits=3):
    return f'{v:,.{digits}f}'.rstrip('0').rstrip('.') if isinstance(v, float) else f'{v:,}' if isinstance(v, int) else str(v)


def money(v):
    return '待新前缀测算' if v is None else f'${v:,.2f}'


pending = load(E / 'numeric_pending.json')
model_path = E / '数值重算/计算结果.json'
model = load(model_path) if model_path.exists() else {}
verify_path = E / 'verification_numeric_v1.json'
verify = load(verify_path) if verify_path.exists() else None
current_snapshot=load(E/('review_snapshot_box_v1.json' if (E/'review_snapshot_box_v1.json').exists() else 'review_snapshot_cards_v2.json'))['review_commit']
if verify is not None and verify.get('snapshot')!=current_snapshot:verify=None
items = {x['ID']:x for x in table('Item__Item')}
names = {k:x.get('Name', '') for k,x in items.items()}
names.update({'coupon':'星璃美酒双倍券'})


def item(i, qty=1):
    i = '3791004' if str(i) == 'coupon' else str(i)
    return f'{names.get(i) or "道具名称待核"}（{i}）×{number(qty)}'


rewards = defaultdict(list)
for x in table('Reward__Reward'):
    rewards[x['RewardID']].append(x)


def reward(group):
    return '；'.join(item(x['ItemID'], int(x['MinNum'])) for x in rewards[str(group)]) or f'奖励组{group}未读到'


ao = {x['ID']:x for x in table('ActvOnline__ActvOnline')}
slot = next(x for x in table('ActvSlotMachine__ActvSlotMachine') if x['ID']=='103791')
symbol_items = slot['SymbolItems'].split(',')
packs = {x['ID']:x for x in table('Pack__Pack')}
price = {x['Id']:int(x['Dollar'])/100 for x in table('Pack__PackPrice')}
chain = next(x for x in table('Pack__ChainPack') if x['ID']=='3791')
shop = [x for x in table('ActvExchange__ActvExchange') if x['ContentID']=='103791']
box_shop = [x for x in table('ActvExchange__ActvExchange', True) if x['ContentID']=='1357']
assert len(shop) == 21 and len(box_shop) == 15
depth=load(E/'兑换丰富度补充/兑换丰富度与池深.json')
depth_rows={x['slot_row']:x for x in depth['rows']}
rank = next(x for x in table('Rank__RankCfg') if x['ID']=='103791')
rank_slots = sorted([x for x in table('Rank__RankRewardSlotCfg') if x.get('RankID')=='103791' or x.get('ID','').startswith('3791010')], key=lambda x:int(x['RankSlotBegin']))
assert len(rank_slots)==8
daily = table('ActvSlotMachineDailyTask__ActvSlotMachineDailyTask')
daily = [x for x in daily if x.get('ContentID')=='103791']
assert len(daily)==6
coupon = next(x for x in table('ActvGiftCoupon__ActvGiftCoupon') if x['ID']=='3791')

# Reject old independent-purchase money results even while another agent updates
# the model in place. A legal-prefix signature must be present in machine input.
model_text = json.dumps(model, ensure_ascii=False)
prefix_ready = ('28494' in model_text and '18495' in model_text and ('prefix' in model_text.lower() or '前缀' in model_text))
alignment = model.get('configuration_alignment', {})
if isinstance(alignment, dict) and alignment.get('failures'):
    prefix_ready = False
sections = []


def section(title, body):
    sections.append((title, body.strip()+'\n'))


section('先看这版', f'''
本说明面向“用户实测哪一套数值、用哪些实物核对”。正式档期已定为 **2026-11-30～12-06，7天**；测试实例须按获批环境的服务器逻辑时间另开。

**环境未批准，尚无本轮游戏实测或连续录屏。** 当前页不是上线验收；导表、编译、配置审查、实机分别记账。

|已定方向|本地配置落点|
|---|---|
|普通皮约$500|累计消耗2500枚老虎机币，固定领取{item('5304403')}|
|私密皮约$800|累计消耗4000枚老虎机币，固定领取{item('5304405')}|
|至尊只走排行榜|跨服活动组世界榜前20、至少2500耗币，{item('5304411')}；不进主池/累计/兑换|
|兑换参考福箱|福箱1357的15档结构、数量、价格、限购1:1；主题框换{item('5304412')}；新增{item('11001')}按1勋章不限次数兜底|
|必须有互动道具|兑换{item('1230')}，10000枚星璃纪念勋章/次，最多3次；实际互动使用资格另验|
|礼包顺序购买|标准7档连锁；前档买足才可买后档，最后美酒需另付$19.99；**逐档前置尚待实机确认**|

### 名词对照
'''+mdtable(['页面名词','实际物品/含义'], [[names.get('3791001'),item('3791001')+'：每币1次基础消耗；不在商店当勋章使用'],[names.get('3791002'),item('3791002')+'：主池/宝箱/每日/阶段产出，兑换货币'],[names.get('3791003'),item('3791003')+'：开出勋章5/10/20枚'],['双倍券',item('3791004')+'：只作用指定美酒包'],['1倍/5倍/10倍','一次随机结果按倍率发奖和计消耗；不是10次独立随机'],['ROI','名义礼包计价与整活动实际返还分开；未给未知物品虚构价值']])+
f'\n本次说明读取16表初始计划、获取途径表及WT最终现值；17张业务表另有语言、绑定子活动等配套，详见逐表页。源文件SHA附在单文件内。生成时间：{datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")}。')

shop_rows=[]
shop_assertions=[]
box_by_id={x['ID']:x for x in box_shop}
for dst in sorted(shop,key=lambda x:int(x['ID'])):
    dr=depth_rows[dst['ID']];src=box_by_id.get(dr['source_row'])
    if src:
        ok=all(src.get(k)==dst.get(k) for k in ['ChangeItemNum','NeedItemNum','Limit','Sort','Label'])
        shop_assertions.append(ok)
    returning=3791017<=int(dst['ID'])<=3791021
    before=item(src['ChangeItem'],int(src['ChangeItemNum'])) if src else ('历史马戏福箱134302/134315同类卡150/300勋章' if returning else '福箱无此购买行；参照其期末回收')
    val='未折钻/不填零' if dr['unit_gems'] is None else f"{number(dr['gems_per_medal'],4)}钻/枚；{dr['ratio_to_recovery']:.4f}倍回收"
    br=dr['cash_attribution_ROI_box_budget500'];sr=dr['cash_attribution_ROI_slot_budget500']
    cash_roi='未知/外显另列' if sr is None else (f'{br:.4f} → ' if br is not None else '— → ')+f'{sr:.4f}'
    shop_rows.append([dr['broad_category']+' / '+dr['subcategory'],(src['ID'] if src else '新增')+' → '+dst['ID'],before+' → '+item(dst['ChangeItem'],int(dst['ChangeItemNum'])),dst['NeedItemNum']+('枚（原档1:1）' if src else '枚'),dst['Limit'] if int(dst['Limit']) else '不限次数（Limit=0）',number(dr['finite_stock_cost']) if dr['finite_stock_cost'] is not None else '无上限',val,cash_roi])
assert all(shop_assertions) and len(shop_assertions)==15
category_rows=[]
for c in depth['slot_broad_categories']:
    current=[x for x in depth['rows'] if x['broad_category']==c];old=[x for x in current if x['source_row']]
    category_rows.append([c,len(old),len(current),'；'.join(item(x['item'],x['quantity']) for x in current)])
budget_rows=[]
examples={0:'传奇技能书（19003）×2＋1分钟加速（11001）×5',5:'万能传奇信物（52003）折扣档×2',50:'头像框（5304412）×1＋折扣信物（52003）×5＋技能书（19003）×3＋加速（11001）×19',200:'折扣信物（52003）×5＋普通价信物（52003）×26＋技能书（19003）×2＋加速（11001）×6',300:'传奇技能书（19003）×300；再选头像框、信物或加速，不能把其余例子重复相加',500:'头像框（5304412）×1＋互动信物（1230）×1＋折扣信物（52003）×5＋技能书（19003）×125＋加速（11001）×14',800:'头像框（5304412）×1＋互动信物（1230）×2＋折扣信物（52003）×5＋技能书（19003）×40＋加速（11001）×7',1994.58:'信物/书/两类装备箱核心货架买满43600勋章；其余11440枚可全换加速（11001）×11440，不必硬买无需求品'}
for c in depth['budget_cases']:
    budget_rows.append([money(c['budget']),money(c['slot_cash'])+' / '+number(c['slot_entry_coins'])+'币',number(c['slot_expected_medals'],2),f"{100*c['slot_finite_depth_fraction']:.2f}% / {c['slot_depth_to_expected_output']:.2f}倍",money(c['box_cash'])+' / '+number(c['box_opens'])+'箱',number(c['box_expected_medals'],2),f"{100*c['box_finite_depth_fraction']:.2f}% / {c['box_depth_to_expected_output']:.2f}倍",examples[c['budget']]])
section('福箱逐档兑换', '''
福箱入口101047 → Crafting1521；其兑换AO101357/Content1357。本期兑换AO103793/Content103791。福箱花费纪念勋章（1243），老虎机花费星璃纪念勋章（3791002）。**数值结构1:1不代表每美元产出1:1**：两个玩法的勋章发行量另算。

**福箱15档、14种独立商品、7个大品类；老虎机21档、20种独立商品、9个大品类**。两个信物价格档算两档，不能重复算两种商品。新增加速兜底与五张七八月返场卡；原15档价格/数量/限购/排序全部保持。以下逐行就是完整商品清单。

'''+mdtable(['品类','福箱档 → 本期档','福箱商品 → 本期商品','价格：各自勋章','每活动限购','有限库存勋章深度','兑换价值 / 回收倍率','兑换端面值比较ROI：福箱→老虎机'],shop_rows)+f'''

本页比较采用官方面值钻价（不是货架成交价）：信物52003每枚5000钻、技能书19003每本1000钻、传奇装备箱166004为35000钻、幸运装备箱166006按组1503权重为2931.2钻。**回收倍率**是每勋章换到钻值÷13.3333（11001一分钟加速官方价），不是美元ROI。**兑换端面值比较ROI**仅按约500美元预算的真实购买路线，把全部实付按勋章均值分摊，计算兑换物钻值÷分摊现金钻值；没有加直给钻、VIP及主池其他材料，不能冒充整活动ROI或与整活动ROI再相加。免费路线实付0不计算现金ROI。同一对比不混用面值与成交：memory末§二十三要求跟既有数值文档比时沿其账，§二十一另有信物1000钻/技能书500钻的历史成交参照，不能混入本表5000/1000面值。当前成交需另查实际订单；本轮未据此重配。头像框/互动不强行折钻，技能碎片55000和家具154002仍缺可靠估值，均不填0。

### 品类与实用性

'''+mdtable(['品类','福箱档数','老虎机档数','完整实际物品'],category_rows)+f'''

福箱现役15档本来没有钻石商品或加速购买行，不把示例品类虚构成源店实际存在。本期补了加速；英雄信物、技能碎片/技能书、两类装备箱、装备材料、基础资源及鉴赏箱均保留。普通/私密皮由2500/4000累计消耗固定给；至尊只榜，不能为了扩店把至尊放进兑换。

### 兑换池深：有限货架与无限兜底分别算

原15档买满需星璃纪念勋章（3791002）×**120,848**，与福箱完全相同。五张返场卡新增最多**31,650**勋章容量，五卡均未满级者有限池共**152,498**；全已满者新增容量为0。新增{item('11001')}每次只花1枚勋章且**不限次数**，因此全店无可买空的有限总额，任何整数余量都有消费出口。它与期末每勋章1分钟加速完全同值，提前兑换掉的勋章不再回收，**不新增同一份ROI**。

不要把货架勋章标价与入场币数直接相除：消耗1枚老虎机币（3791001）平均产5.478445枚兑换勋章（3791002），另有每日/阶段。表内老虎机“占比/倍数”以五卡均未满级的有限池152498为分母/分子，福箱仍按其120848，各玩家实际可买量还需扣除已满级卡。两个玩法都是各自货币，老虎机7天、福箱10天；福箱按最新实际合法礼包前缀重算，含每箱固定产币、随机产出、礼包附件和累计阶段。

只按主池平均产币粗折合，有限池约相当于{depth['finite_depth']/model['medals_EV_per_consumed_coin']:,.2f}枚老虎机入场币，福箱约{depth['box_finite_depth']/(depth['budget_cases'][0]['box_expected_medals']/depth['budget_cases'][0]['box_opens']):,.2f}次开箱；这只是“总标价÷每次均产币”的单位换算，不含阶段/每日，也不是保证买满次数、实际首次买满期望或可购买的额外档位。

'''+mdtable(['预算示例','老虎机实付 / 入场币','老虎机勋章期望','有限池占比 / 池深产币比','福箱实付 / 开箱','福箱勋章期望','福箱有限池占比 / 池深产币比','实用买法示例（不是额外奖励）'],budget_rows)+f'''

免费、小R、中R、大R、超R以0、5～50、200、300～800、1994.58美元作示例预算，**不是数仓真实R分层或人均付费预测**。勋章期望用×1、按七天消费及真实每日收集模型；均值附近的示例取整余额，不保证每人恰好拿到这些数量。比如约$50可兼顾头像框与基础养成，约$500平均可兼顾头像框/1枚互动信物/养成；互动道具拿到不等于取得星璃至尊互动资格。

完成35次拜访的免费路线另算：平均69.5枚入场币、约{depth['free_with_35_successful_visits']['expected_medals_x1']:.2f}枚兑换勋章，仅占有限池{100*depth['free_with_35_successful_visits']['finite_depth_fraction']:.3f}%；不混进仅每日免费7币那一行。

最高正常已列渠道若供给16898枚入场币且全消耗，主池＋累计＋每日的兑换勋章条件均值约**92,754.76～92,929.76**，占五卡均未满级的有限池**{100*92754.76361/depth['finite_depth']:.2f}%～{100*92929.76361/depth['finite_depth']:.2f}%**；五卡全满时仍占原有限池76.75%～76.90%。这是“拜访随机供币达到最高”等条件下的期望，不是全部玩家无条件人均。极端逐物品上界676275枚远高于有限库存，所以不能绝对承诺无余币；新增1勋章无限加速后，数值容量上不再封顶。真实交易/重开/结算仍待运行验证。

**无限容量不等于无限发行**：新档不产入场币或勋章，只花已有余额。正常已列渠道下，若不买其他商品，11001即时兑换与期末回收合计仍最多676275分钟/人；与其他勋章兑换互斥，不把两份余额相加。

**只看有需求的货架会更早饱和**：已核材料有限池68848；信物、技能书、两类装备箱的核心池只有43600。主链满购平均55040.84枚勋章已比核心池多11440.84；含外部供币时，平均也可能超过已核材料池。因此本次不限加速解决“无处花”，不能替用户决定它是否足够有吸引力；稀有物限购按福箱保留，实际偏好与投放分布待试测讨论。

两款感恩鉴赏宝箱沿福箱既有实物，页面显示Item.Name真实名称与ID；没有把旧备注当新商品。万能互动信物不等于获得星璃至尊资格；当前客户端互动入口仍有至尊形态门槛，本版未改此程序逻辑，只有私密皮肤时需验证该限制。

已核的测试前置：蓝/紫鉴赏箱230012/230013进入《金秋黑金》卡册1081002，其OpenReq依赖actvstart106911；普通皮104403的ShowReq也含该预购活动条件及等级10，星璃本体另有抽卡活动100572。测试需核目标号的卡册/角色解锁和相关活动状态，不能把“商品在售”当作“任何新号买后都可用”，也不盲开其他活动来绕前置。

本次对标读取时的福箱来源快照为dev_festival@'''+depth['source_ref_current_box']+'''，15档及相关礼包、奖池、累计来源已与现役复核；完整数据和复算脚本见“兑换丰富度补充/兑换丰富度与池深.json”与tools/calculate_exchange_depth.py。
'''+(E/'纪念卡返场补充/返场纪念卡说明.md').read_text(encoding='utf-8'))

groups=model.get('groups',[])
group_rows=[]
for g in groups:
    label='三个图案各不相同' if g['same']==1 else ('两个相同：' if g['same']==2 else '三个相同：')+item(symbol_items[g['symbol']-1])
    group_rows.append([label,str(g['rows'])+'种排列',f"{g['weight']:,}/1,000,000",f"{g['p']*100:.4f}%",item(g['item'],g['qty'])])
section('主池与倍率', '''
主池由**216个联合图案结果、总权重1,000,000**组成，按相同图案归并成13组。不是先等概率选13组，也不能仅按单轴图案概率估算。下表是一次基础抽奖结果；5倍/10倍消耗5/10枚币并把同一个结果的数量放大5/10倍。

'''+mdtable(['实际图案组合','覆盖联合结果','精确联合权重','概率','1倍实际奖励'],group_rows)+f'''
{item('3791003')}内部另一次随机：{item('3791002',5)}为70%，{item('3791002',10)}为25%，{item('3791002',20)}为5%；每箱均值7勋章、方差13.5。多个箱子逐箱独立开。**未打开宝箱直接到期，每箱仅回收1钻；不是按箱内均值7钻补发。**

每消耗{item('3791001')}，主池开箱后的勋章期望为{number(model.get('medals_EV_per_consumed_coin',0),6)}枚；传奇技能书（19003）、1小时通用加速（11004）、万能传奇信物（52003）分别约0.054、0.038995、0.026995件，和勋章结果互斥。原4302已从主池移除，避免15000钻最高选项带来过量资源。单次5/10倍共用主池结果，主池方差随倍率平方放大；开箱内部随机独立，不能把全部方差一概乘倍率平方。

六种图案的DisplayKey均不同。第六图案借用老虎机币（3791001）图标，仅作图案识别；其双/三同实际奖励仍为纪念勋章（3791002）×2/×6，不返入场币，奖品以概率页奖品列为准。

普通/私密皮没有随机掉落或软保底，只有固定耗币阶段。不要把“10倍一次”叫成“10个独立转动”或宣传必中大奖。
'''+((E/'P2兑换币宝箱补充/参考P2兑换币宝箱.md').read_text(encoding='utf-8') if (E/'P2兑换币宝箱补充/参考P2兑换币宝箱.md').exists() else ''))

stage_rows=[]
for gate,prizes in model.get('stages',[]):
    stage_rows.append([number(gate)+'枚累计消耗','；'.join(item(i,q) for i,q in prizes.items()),'固定、仅领一次'])
rank_rows=[]; rank_token_total=0
for row in rank_slots:
    lo,hi=int(row['RankSlotBegin']),int(row['RankSlotEnd'])
    tok=sum(int(v['MinNum']) for v in rewards[row['RewardID']] if v['ItemID']=='52003')
    rank_token_total+=(hi-lo+1)*tok
    rank_rows.append([str(lo) if lo==hi else f'{lo}～{hi}',reward(row['RewardID']),str((hi-lo+1)*tok)+'枚信物／组'])
assert rank_token_total==261
section('皮肤阶段与榜',mdtable(['累计阈值','实际阶段奖励','规则'],stage_rows)+'''
阶段按累计已消耗的星璃老虎机币（3791001）计数，不因兑换花勋章而减少；倍率计入实际消耗。2500门槛拿普通皮、4000门槛拿私密皮，与抽中哪些奖无关。

### 至尊皮：跨服组内积分榜

至少2500耗币才有入榜资格，前20才拿至尊；2500分**不保证前20**。第1～100名仍有各自信物奖励，完整榜表如下：

'''+mdtable(['名次','每人实物奖励','该区间信物敞口'],rank_rows)+'''
全100名合计万能传奇信物（52003）×261／跨服组；仅前20合计141，不能把141写成整榜总量。至尊皮肤（5304411）最多20件／跨服组。跨服分组、同分先后及邮件结算均待运行验证；未部署跨服实例不能报榜已通过。
''')

cash_body='''
标准连锁每天的合法“已买前缀”是：累计币 **0 / 25 / 75 / 175 / 425 / 925 / 1425**；累计付费 **$0 / $4.99 / $14.98 / $34.97 / $84.96 / $184.95 / $284.94**。最后500币档每天限2份；不能不买前档就直接反复买99.99档。上述不含额外美酒19.99。

'''
if prefix_ready:
    skin_rows=[]
    for i,x in model.get('skin_costs',{}).items():
        a=x.get('main_and_flash_with_visit',{});b=x.get('main_and_flash_without_visit',{});c=x.get('with_preowned_75_incremental',{})
        skin_rows.append([item(i),number(x['threshold'])+'币',money(x.get('main_chain_only_without_visit',{}).get('expected')),money(b.get('expected')),money(a.get('expected')),money(a.get('P50')),money(a.get('P90')),money(c.get('expected'))])
    cash_body+=mdtable(['实物','固定阈值','纯主链无拜访','主链＋抢购无拜访','35访现金期望','现金P50','现金P90','预购已拥有75币的增量'],skin_rows)
    cash_body+='\n皮肤报价是前缀约束与可用渠道下的采购模型，非真实人群付费预测。预购若为本路线新买，另加$99.99；美酒另付$19.99。P50/P90仅在模型声明的随机免费供给和采购策略下成立。\n'
else:
    cash_body+='\n**前缀现金测算待汇总：上一模型把主货架当独立可购，已不适用，本页不引用其皮肤现金/各预算结果。用户已定普通约$500、私密约$800；门槛2500/4000已配，最终现金需新DP读回。**\n'
if prefix_ready and model.get('scenarios'):
    cash_body+='\n### 七天各预算实物期望\n仅模型明确的主货架与每日分配路径；不混为拜访/预购/抢购全渠道。原4302已替换为1小时通用加速11004，实际给加速道具，不另生自选箱。\n'+mdtable(['预算路径','消耗币','含每日/阶段勋章期望','书含阶段','1小时加速','直接信物','普通 / 私密'],[[money(x.get('cash')),number(x['consumed_coins']),number(x['medal_mean_with_stage_daily_x1']),number(x['books_mean_including_stage']),number(x['main_mean']['11004']),number(x['main_mean']['52003']),('达档' if x['ordinary_guaranteed'] else '未达')+' / '+('达档' if x['private_guaranteed'] else '未达')] for x in model['scenarios']])
cash_body+='\n3735黑五特惠和W3累充的确切同窗实例、活动礼包白名单与用户总预算尚需实测/运营核定。本期币包付费、额外美酒和预购历史付费分开列，不能把兼得外显与重复计价当新增收入；不能从配置反推出节日ARPC。\n'
section('现金与分档',cash_body)

pack_rows=[]
for pid in chain['PackList'].split('|'):
    p=packs[pid];cash=price.get(p['Price'],0)
    pack_rows.append([pid,money(cash),reward(p['Content']),p['BuyCount'],'顺序前置；每日刷新'])
daily_rows=[]
for x in sorted(daily,key=lambda x:int(x['ID'])):
    sym=int(x.get('SymbolIndex','0') or 0)
    daily_rows.append([x['ID'],item(symbol_items[sym-1]) if sym else str(x.get('Symbol')),x['Target'],reward(x['RewardID'])])
section('双币、每日与券',mdtable(['礼包Pack ID','单份现金','每份实际奖励','每日限购','前置'],pack_rows)+f'''
每天领取{item('3791001')}，主货架付费币最多1425枚/天，七天含免费共9982枚。所有币都计入同一2500/4000阶段和榜分；主池/兑换/开箱不返入场币，避免循环刷分。

### 每日图案收集

按配置顺序推进，每天重置；目标计数随倍率计入，奖励不作为额外入场币。
'''+mdtable(['每日配置行','收集图案对应实物','目标计数','完成奖励'],daily_rows)+f'''
每日六档合计{item('3791002',25)}，七天最多175枚。阶段额外勋章合计180枚；每日能否自然完成与图案随机、当日转动量相关，不能直接给每名玩家加满175。

### 多倍券3740：指定美酒包

累计500耗币阶段给{item('3791004')}。它只允许Pack3791106，价格$19.99另付：{item('7002',10)} → {item('7002',20)}，即额外{item('7002',10)}；{item('1002',10000)}和VIP道具不加倍，老虎机币也不加倍。券不叠加成4倍/8倍，仅Multiplier={coupon['Multiplier']}。

**已知体验限制：500耗币只领券，不能马上独立买美酒用券。** 美酒Pack3791106排在连锁末尾，须先买完当天前档，含99.99档2次：主链先付$284.94、获得1425枚老虎机币，才见末尾美酒包；再付$19.99，完整当日路径合计$304.93。首版保留现役顺序规则，这条前置路径尚待实机验证。券Prepare/取消、已付款回调、重复回调、冷重登和退款可靠性仍待真实链路验收；GM加券不能解锁前档购买状态，也不等于购买链已通过。

### 到期回收

宿主AO103791统一ItemRecycle：{ao['103791'].get('ItemRecycle','')}。{item('3791001')}和**未开封**{item('3791003')}每个沿R2100回收{item('1002')}；{item('3791002')}则照福箱R82062012，每枚回收{item('11001')}。兑换AO103793不重复回收。{item('3791004')}到期失效，不承诺额外补钻。打开宝箱后只回收实际剩余勋章，不再回收已经消耗的箱子。

勋章独立理论余额上界676275枚，全部不兑换时回收676275分钟通用加速（约469.635天）；这和商店兑换、未开箱或不消耗入场币的极端互斥，不能相加。此处是逐物品最坏界，正常期望及玩家剩余余额另核。

Item.ObtainID已清空，避免把活动AO当跳转ID；正常获取入口和文案仍须客户端实际点开验。\n
''')

flash_rows=[]
for pid in ['211241','211242','211246','211248']:
    p=packs[pid];flash_rows.append([pid,money(price.get(p['Price'])),reward(p['Content']),'每SKU每完整场1；最多6场，另受实例库存'])
section('外部供币与敞口',f'''
档期11-30～12-06，W3拜访105609同窗；预购原D14现408小时档领取；抢购101051第二期12-05～06。三处和老虎机共用{item('3791001')}。

|来源|实际给量|边界|
|---|---|---|
|拜访105609 → 5610，每次成功拜访|1币75% / 2币25%|每日5函；35次拜访完成10/20/30三阶段，达不到50档|
|拜访10/20/30/50各阶段|6币75% / 7币25%|完整35访只拿前三档；拜访币合计均值62.5、最高91|
|预购Pack19406|{reward(packs['19406']['Content'])}|75币不是全员免费；前置历史$99.99不能抹掉|
|抢购四SKU|下表同量换币并补钻|原钥匙名义100钻/币对账；整体ROI另核|

'''+mdtable(['抢购Pack ID','实际单价','每份实际内容','限购/库存范围'],flash_rows)+'''
名义R4对账只用于“原钥匙换币价值是否对齐”，不能把“约4.25”当整个活动实际返还率。普通货架名义ROI约4.00；兑换实物、阶段皮肤、日常和榜是另一层活动产出，未知估值不能填0。

主货架9982币＋抢购6750币＋拜访上界91币＋有效预购75币＝**16898币正常规则上界**。这是所列渠道、完整七天及库存足够的正常购买界，未决支付回调不构成已验绝对硬顶；其它节日SKU、额外邀请、旧币二次回馈不冒称已覆盖。

完整35访加7日免费币的随机供给：平均69.5币、范围60～98。晚入场须按真实剩余完整日和抢购场次重算；不再宣称末日必然拿不到两皮，也不承诺所有末日玩家一定够。

### 单价 → 给多少 → 总敞口

'''+mdtable(['实物','单价口径','主池单位币期望','所列渠道单项保守上界'],[
[item('3791002'),'兑换单位，不直接兑换成入场币',number(model.get('medals_EV_per_consumed_coin',0),6)+'枚',number(model.get('caps',{}).get('all_source_medal_separate_upper','待核'))+'枚；含阶段/每日上限'],
[item('19003'),'唯一估值待当前复核','0.054本',number(model.get('caps',{}).get('book_separate_upper','待核'))+'本，不能叠加互斥的全部箱子结果'],
[item('52003'),'唯一估值待当前复核','0.026995枚',number(model.get('caps',{}).get('token_separate_upper','待核'))+'枚；含自选出口与有限商店/榜等'],
[item('11004'),'官方表800钻/个','0.038995个','主池单项最多33796个（同量小时）；不再给4302，木板/金属仅来自有限商店'],
[item('1002'),'1钻实物账','主池不直接给钻','1961250钻：含七天可选美酒包70000钻；其它所列货币渠道1891250钻，回收另按实际余额'],
[item('5304412'),'1000枚星璃纪念勋章×1次','不随机直接给','每人1件'],[item('1230'),'10000枚星璃纪念勋章×3次','不随机直接给','每人3枚'],[item('5304411'),'仅跨服榜前20','主池/阶段/店均0','每跨服组最多20件']])+
'''\n各项上界是不同随机结果/自选出口的独立极端，**不能同次相加成一整包**。没有玩家人数、库存实际售出和选择比例，不能编全服GMV/材料总价值；商店实际库存及跨服组数须单独乘算。\n''')

roi_path=E/'整活动价值复核/整活动价值复核.json'
if roi_path.exists():
    roi=load(roi_path)
    rows_roi=[]
    for c in roi['cases']:
        cur=c['slot_candidate_4302_to_11004'];ref=c['box'];old=c['slot']
        rows_roi.append([money(c['budget']),money(cur['spend_path']['cash']),money(ref['spend_path']['cash']),f"{cur['whole_activity_known_value_ROI_lower']:.4f}～{cur['whole_activity_known_value_subset_ROI_upper']:.4f}",f"{ref['whole_activity_known_value_ROI_lower']:.4f}",f"{old['whole_activity_known_value_ROI_lower']:.4f}"])
    units=[];official_values=load(E/'整活动价值复核/官方完整道具价值摘录.json')
    for k in ['52003','19003','11004','11001','2022','7002','55100','55101','55102','166006','230012','230013']:
        x=roi['valuations'].get(k) or {'gems':official_values[k]['gems'],'evidence':{'source':'官方完整道具表','row':official_values[k]['row']}}
        ev=x.get('evidence',{});method=ev.get('method')
        if method=='actual_diamond_shop':
            row=ev['row'];origin=f"现役ShopItem行{row['ID']}，商店{row['ShopType']}，每次{row.get('BuyNum','1')}件"
        elif method=='weighted_box_EV':
            origin=f"Reward组{ev['group']}按权重穿透装备清单；完整36项见整活动价值复核.json"
        elif method=='official_snapshot':
            origin=f"官方《道具表》第{ev['source']['row']}行"
        else:
            origin=f"官方《道具表》第{ev.get('row','待核')}行"
        units.append([item(k),number(x['gems'],4),origin])
    title,body=sections[-1]
    body+='\n### 官方面值账的限定材料路线：修订后与福箱\n\n原4302六选一最高保护液55102现役钻石售价15000，旧材料回报约12.98～14.38倍。本版已把该组改为11004×1/×2：以下“已落版”就是原价值复核报告中的最小候选，其他用户已定项不变。\n\n'
    body+=mdtable(['预算','老虎机实付','福箱实付','已落版材料ROI范围','福箱已核路线ROI','修订前材料ROI下界'],rows_roi)
    body+='\n两边统一500钻/美元及同一套官方面值，计入实付礼包钻石与VIP、主池、阶段、有限兑换和剩余回收。日常相关性按0～175勋章给严格上下界，仅在这套统一面值账、限定采购策略下，五个预算本版上界低于福箱该路线下界；不据此宣称当前货架成交ROI已核。福箱用最新10天合法链，$200可到1010抽并跨1000抽档，不再沿用旧992抽作最终对齐。\n\n'
    body+='未知单价的通用技能碎片55000与家具木匣154002在这条策略中**不购买，数量为0，未赋零价**；外显/互动及榜奖单列。因此这是一条可执行的完整已核材料路线，不能宣传为全物品、全策略最优回报上界。店内两未知商品照福箱同物同价同限购；本次五张返场卡也不在该限定材料策略中购买，卡的独立价值未核，不能据此升级为全活动ROI上界。\n\n'
    body+=mdtable(['实际物品','单价钻','出处'],units)
    body+='\n官方来源为10-30完整道具价值快照（同唯一口径Sheet），空价用当前3632/df10的真实钻石商店或嵌套权重补证。详细整数兑换/随机余额和每日前缀路径已随说明包归档。\n'
    sections[-1]=(title,body)

summaries={
'Item__Item':'两币、勋章箱、美酒券；真实ItemObtain入口965207/965208，旧暂无渠道提示清除；勋章照福箱回收加速',
'Reward__Reward':'主池13类实物、9阶段、每日、15档兑换承接、8榜档、每日礼包与三外部来源奖励',
'ActvSlotMachineReward__ActvSlotMachineReward':'216联合结果保留原权重，替换每个结果的正式实物RewardID',
'ActvSlotMachine__ActvSlotMachine':'1/5/10倍率、消耗计分、六图案物品、皮肤与互动预览',
'ActvTask__ActvTask':'9档累计耗币门槛25～4000与奖励',
'ActvSlotMachineDailyTask__ActvSlotMachineDailyTask':'六档图案目标与每日勋章2/2/4/4/5/8',
'ActvExchange__ActvExchange':'福箱1357原15档逐行1:1；3791016一分钟加速（11001）×1：1勋章不限；3791017～21五张返场纪念卡150/300勋章、限99/99/5/1/3、已满级禁换',
'Rank__RankCfg':'跨服组积分榜，2500资格，前100奖励',
'Rank__RankRewardSlotCfg':'8名次段，至尊仅前20，完整榜信物261/组',
'Pack__Pack':'7档顺序每日连锁、预购19406与4抢购SKU，钻石1002',
'Pack__ChainPack':'3791绑定7档，保留标准顺序前置，非独立可购',
'ActvOnline__ActvOnline':'三AO的礼包/兑换/双币入口、跨服榜与唯一回收宿主；商店说明改勋章',
'Hero__HeroSkin':'104405私密皮解除隐藏；使用门禁待测',
'ActvGiftCoupon__ActvGiftCoupon':'3791规则：3791004仅翻倍3791106的7002美酒',
'ActvVisitPack__ActvVisitPack':'5610换独立拜访币奖励组',
'ActvVisitPack__ActvVisitPackReward':'复制四阶段为3791组，不改早期周奖励'}
section('逐表改动与推荐',mdtable(['配置表','计划记录数','这版改什么'],[[x['table'],len(x['changes']),summaries.get(x['table'],'见内嵌改动计划')] for x in pending]+[['ItemObtain__ItemObtain','2条入口','965207→主活动103791；965208→真实兑换103793；入口名/说明全16语'],['i18n/Text__Text','37个key × 16语','28条本轮文本+5条旧缺语补齐+4条新入口，实际客户端显示待测'],['ActvOnline__ActvGroupSchedule','沿用R6的2条绑定','10891/10892把103792/103793绑定宿主103791；只提宿主'],['i18n/LocalLanguage__配置','沿用R6','语言导出配套，最终16语均由官方导表输出'],['RuleTips__RuleTips','无语义改动','与3632逐单元格相同，仅格式差异；不列为本期业务改动，集成时不重放'],['Path_Activity.asset','补8个keys','2111/2111索引逐项一致；8张PNG实体已从现有LFS缓存物化，官方门禁0阻断']])+'''
计划记录数是numeric_pending.json的修改条目，不是最终全表行数；其后补丁（ObtainID、钻石1002、商店说明、宝箱回收文案等）按实际WT读取。本文只写KB，没有再次修改配置。

### 暂按推荐落实，仍需讨论/实测

|推荐细则|当前落点/实物|需要核对什么|
|---|---|---|
|普通/私密阶段位置|2500→5304403×1；4000→5304405×1|新版顺序连锁DP是否保持约$500/$800|
|奖池与倍率|216原权重、13实物结果，1/5/10一次共同随机|实机扣币、倍率发奖、每日和榜计数一致|
|跨服榜前20至尊|5304411×1；资格2500|组划分、同分规则、邮件；若每组达$500者不足20人，至尊可能比$800私密更容易取得，前20名额仍需用户讨论|
|兑换发行量|福箱价格/数量/限购1:1；主池每币勋章均5.478445|各预算头像框/互动可达性、总购买力|
|兑换余币兜底|新增1分钟通用加速（11001）×1，每枚勋章兑换1次、无限，原15档保持|只改变提前取用时点，与期末回收同值；不限容量不代表人人偏好加速|
|三渠道币方案|随机拜访1/2及6/7；预购75；抢购同量补钻|随机给币能否接受，库存/晚入场和回调边界|
|美酒券|500耗币赠3791004×1；先完成当天$284.94主链，再付$19.99，7002×10→20|首版已知体验限制；完整$304.93路径及取消/支付/退款待测|
|结束回收|3791001/未开3791003每个1钻；3791002每枚11001×1（1分钟通用加速），照福箱|关期顺序、未使用券失效、邮件和重复回收|

### 相较上一讨论稿

取消80枚旧“大奖核”头像框和800枚旧互动价，采用福箱现役1000/10000勋章原价；不沿用倍率为10次独立抽的解释。旧2000/3000耗币的私密皮已改4000，普通2500。至尊从奖池/阶段/兑换剥离，仅榜。七天窗口从11-27改11-30。礼包保留标准顺序连锁，现金已按真实每日前缀DP重算。审查后勋章回收改照福箱1分钟通用加速；入场币仍R2100一钻。补6个付费包进100652累充白名单；补旧5条文字16语；86条新Reward序列移至Python全表max+1。\n
''')

gm='''# 下列仅是批准后的示例，当前没有执行。<测试UID>须由环境owner填入。
python "C:/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid 3080 "!gm GMGetServerTime"
python "C:/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid 3080 "!gm @<测试UID> GMPrintServerActivityByCfgId 103791"
# 仅用于获准的单服基础功能测试；不能用它证明跨服榜开通
python "C:/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid 3080 "!gm @<测试UID> GMAddServerActivityByCfgId 103791 10080"
python "C:/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid 3080 "!gm @<测试UID> GMPrintServerActivityByCfgId 103792"
python "C:/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid 3080 "!gm @<测试UID> GMPrintServerActivityByCfgId 103793"
python "C:/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid 3080 "!gm @<测试UID> GMAddItem 3791001 100"
python "C:/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid 3080 "!gm @<测试UID> GMAddItem 3791004 1"
'''
section('环境与怎么测', '''
**环境未批，不执行本页命令。** 推荐主仓升级dev_festival并交窗后，用匹配源码/协议/资源的Editor＋3080/3081；beta510/511正被OAP退款测试使用，Center73共享且不动服钟，不能抢占。完整审批动作见本目录《环境路线.md》。

实际入口：主界面节日活动入口→星璃老虎机（AO103791）→主转盘；“每日收集”（103792）、兑换（103793）、礼包连锁3791与排行入口。要求满足角色等级/功能开启条件，并用真入口进入；直接反射开UI不算入口验收。

1. 确认当前配置及消息版本、匹配客户端编译、四份ProtoGen MD5、真实服号与UID。主仓已混合合入dev_festival，但仍有其他功能和在途改动；必须从合并后的实际TSV在隔离目录导出运行配置，不能把本WT整包bytes覆盖到共享环境。
2. 读服务器逻辑时间；先Print现有活动，记录原实例。三AO和实际礼包刷新按ActivityGroupSchedule关联验；日常/店没随父AO激活时先查引用与实例，不盲目重复开。跨服排行必须由iGame/Center按获批跨服组部署，单服GM不代替跨服。
3. 基础币100枚：分别1/5/10倍，核扣币、实物、每日计数、累计和榜分。验证10倍一次只产生一个联合结果。
4. 用隔离测试号到达2499/2500和3999/4000边界，核普通/私密皮仅领一次；不能GM直接加皮后声称阶段领奖通过。
5. 逐档兑换21档：原15档与福箱对照，尤其1000勋章头像框和10000勋章互动；1勋章→1分钟通用加速（11001）×1不限。新增五张卡180079/80/83/84/88分别核未满/满级、置灰与红点、服务端扣款前拒绝、滚动复用文案恢复。测试0/1/多枚、连续/批量、限购耗尽、余币不重复回收、不足货币/重复请求；近满批量和背包囤卡不自动截断，边界另议。
6. 逐档购买每日连锁，核前置、500币档限2、跨日重置；领券或GM造券后仍需走完当天前档$284.94，再从真实入口买末尾19.99美酒包，合计$304.93，核10→20且钻石/VIP/币不翻倍。实际付款/退款由leader逐单批准，GM不能模拟真实充值。
7. 核榜资格2500、20/21名边界、同分、跨服组和邮件；结束后核入场币与未开箱各1钻、剩余勋章每枚1分钟通用加速、未开箱/已开箱不重复回收。全程连续GameView录屏，并反查请求与服务器到账。

### 本地GM示例与真源

```powershell
'''+gm+'''
```

`@UID`为player-scope必须项，示例未知账户保持占位，不杜撰。GM加币只用于边界状态，不计作真实付费来源。GMGetServerTime、Print/Add活动调用参考《X3本地服_本地配置_本地GM_上手手册》§3；GMAddItem签名已读本WT `server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.cs`。这些命令本轮均未运行。

已知未做：当前源码实机和连续录屏、真实支付/取消/退款全链、跨服组榜结算、末日回收/邮件、正式环境发布；图标/本地化/私密互动资格按主会话最终缺口另列。!4876维持WIP；本文不改变任何分支/部署状态。
''')

verification_text='**待汇总**：尚无独立verification_numeric_v1.json，不能声明最终导表、两端编译或配置审查已通过。调试export_attempt1及其后源文案改动不构成最终证据。'
if verify is not None:
    verification_text='''本轮配置与离线证据已经齐备，**真实测试环境尚未部署，完整数值验收未通过**。

|项目|新鲜结果|证据与边界|
|---|---|---|
|官方导表|exit 0|export_attempt4.log；会所素材检查被跳过，仍待实机|
|服务端编译（同代码基线）|0错误、129警告|纪念卡返场补充/server_compile_cards.log，导入满级拦截后新编译|
|客户端离线编译（同代码基线）|7452源文件、0错误，警告见机器摘要|纪念卡返场补充/client_offline，新编译，未连接共享Unity|
|老虎机单测|44/44|不是支付、跨服或资源加载验收|
|配置审查|431条台账完整、verify ✅；142通过/56不通过/233不适用|56条包含重复的未核项，不是56个确定配置BUG，也不等于全部通过|
|独立数值复查|本轮结果见下方独立报告|已核材料路线可复算；五卡、技能碎片、家具及全渠道/榜奖完整价值仍有未核项|
|资源登记|8个keys与8张PNG闭环、官方门禁0阻断|尚未Unity实载|
|实测环境/连续录屏|未执行|必须先由leader批准共享窗口；最新逐文件只读预演与满级代码归属见机器摘要|

**按问题去重后的待办**：①五张返场卡、55000技能碎片和154002家具的估值及参与/满级分布；②504/505占号登记与3791号段依据；③万圣背景仍含南瓜灯，复用待确认；④星璃本体/三形态/互动资格与美术排产对应；⑤真实入口、支付取消退款、跨服榜、跨日和补发回收。本轮台账明确未找到对应修复提交2项：X3NEW-2946、X3NEW-611；其他历史回归未实测，不等同缺修复提交。机器预检还扩展到同组28活动，3735三条旧礼包PackTypeInfo缺失不在本次老虎机改动范围，交leader分配。

独立数值复查的人工判断（原文）：

'''+(E/('P2兑换币宝箱补充/独立数值复查摘要.md' if (E/'P2兑换币宝箱补充/独立数值复查摘要.md').exists() else '纪念卡返场补充/独立数值复查摘要.md')).read_text(encoding='utf-8')+'\n\n<details><summary>展开机器证据摘要（含准确路径与审查状态）</summary>\n\n```json\n'+json.dumps(verify,ensure_ascii=False,indent=2)+'\n```\n\n</details>'
    cv=verify['config_review'];cc=cv['counts']
    verification_text=verification_text.replace('431条台账完整、verify ✅；142通过/56不通过/233不适用',f"{cv['rows']}条台账完整、verify {cv['verify']}；{cc.get('通过',0)}通过/{cc.get('不通过',0)}不通过/{cc.get('不适用',0)}不适用")
    verification_text=verification_text.replace('56条包含重复的未核项，不是56个确定配置BUG',f"{cc.get('不通过',0)}条包含重复的未核项，不等于同样数量的确定配置BUG")
    verification_text=verification_text.replace('export_attempt4.log',verify['export']['log'])
    if verify.get('box_revision'):
        current_cfg=verify['config_review'].get('review_ref')==current_snapshot
        current_num=verify['numeric'].get('review_ref')==current_snapshot
        verification_text=verification_text.replace('|配置审查|','|'+('本轮配置审查' if current_cfg else '基线a468配置审查')+'|').replace('|独立数值复查|','|'+('本轮宝箱独立数值复查' if current_num else '基线a468独立数值复查')+'|')
        cfg_state='本轮配置台账已收口，结果见上表' if current_cfg else '基线433条审查来自a468，新ref配置复查与测试并行'
        num_state='本轮独立数值复查已重新核定9/10，完整价值仍cannot_verify' if current_num else '独立数值复查进行中'
        verification_text+='\n\n**15:58先交版**：当前宝箱名称补充只改Item3791003.Name与对应16语，数值增量0；已完成本WT官方attempt9导表及16语真实bytes反查，C#/asmdef完全未变，复用此前实际编译通过的相同输入。'+cfg_state+'；'+num_state+'。箱体/产币/商店平衡完整对照在“主池与倍率→参考P2兑换币宝箱”。共享环境未获批、未实测/录屏。\n'
verification_text+='\n\n'+(E/('P2兑换币宝箱补充/审查问题处置.md' if (E/'P2兑换币宝箱补充/审查问题处置.md').exists() else '纪念卡返场补充/审查问题处置.md')).read_text(encoding='utf-8')
section('验证与交付边界',verification_text+f'''

数值模型采购是否已切标准顺序前缀：**{'已识别新前缀模型，见现金页及输入SHA' if prefix_ready else '待新版重算，不展示旧独立可购现金'}**。模型与配置读回对齐状态以数值重算/计算结果.json为准，本文不自行伪造独立审核。

输出源：numeric_pending.json、WT实际TSV、福箱1357源快照、数值重算/计算结果.json、独立verification_numeric_v1.json（存在时）与环境路线。生成脚本为tools/render_numeric_v1.py；HTML内含源SHA和模型摘要，不依赖外链图片、字体或网络。

交付前最后一步：以最终独立验收文件重新生成本页；使用headless浏览器对**实际交付路径**逐页签桌面/手机截图并检查。报告网页可读不等于游戏UI或数值运行正确。
''')

md='# 星璃老虎机 · 数值配置 v1说明\n\n'+''.join('\n## '+title+'\n\n'+body for title,body in sections)
(E/'数值配置_v1说明.md').write_text(md,encoding='utf-8')
css='''*{box-sizing:border-box}html{color-scheme:light}body{margin:0;color:#172b3c;background:#f5f1e8;font:15px/1.8 "Microsoft YaHei","PingFang SC",sans-serif}header{background:#172b3c;color:#fff9ed;border-bottom:6px solid #bd944e;padding:44px max(22px,calc((100vw - 1380px)/2)) 34px}.eyebrow{color:#e2bf83;font:13px Georgia,serif;letter-spacing:3px}h1{font:500 clamp(30px,4vw,52px)/1.25 "Noto Serif SC","SimSun",serif;margin:14px 0}header p{color:#d6dfe3;max-width:900px}header .stamp{float:right;text-align:right;border:1px solid #75808a;padding:10px 16px;font:28px Georgia,serif;color:#e2bf83}.notice{margin:18px 0 0;padding:12px 16px;background:#752d2b;color:#fff3ef;border-left:5px solid #ffbe9f;font-weight:bold}.content{max-width:1424px;margin:auto;padding:0 22px 44px}.tabs{position:sticky;top:0;z-index:5;background:#f5f1e8ee;backdrop-filter:blur(10px);display:flex;flex-wrap:wrap;gap:4px;padding:16px 0;border-bottom:1px solid #d7cdbd}.tabs button{border:0;padding:10px 14px;background:transparent;color:#365164;font:inherit;cursor:pointer;border-radius:2px}.tabs button[aria-selected=true]{background:#172b3c;color:#fff9ed;box-shadow:inset 0 -3px #bd944e}.tabs button:focus-visible,a:focus-visible{outline:3px solid #bc742e;outline-offset:2px}article{background:#fffdf8;margin-top:24px;padding:28px 32px;border:1px solid #e0d5c2}article[hidden]{display:none}h2{margin:0 0 22px;font:500 28px "Noto Serif SC","SimSun",serif;color:#182d3e;border-bottom:1px solid #d7cdbd;padding-bottom:18px}h3{margin:30px 0 14px;color:#805b25}p{max-width:1260px;overflow-wrap:anywhere}li{overflow-wrap:anywhere}strong{color:#8b3b20}.table-wrap{max-width:100%;overflow:auto;margin:20px 0;border:1px solid #ddd3c4}table{border-collapse:collapse;width:100%;min-width:760px;font-size:13px;line-height:1.65}th{background:#e9e3d6;color:#263c4d;text-align:left;font-weight:600;padding:12px;vertical-align:top}td{padding:11px 12px;border-top:1px solid #e5ddcf;vertical-align:top;max-width:380px;overflow-wrap:anywhere}tr:nth-child(even) td{background:#f8f5ee}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eaeef0;padding:18px;font:12px/1.7 Consolas,monospace;max-height:480px;overflow:auto}code{font-family:Consolas,monospace;overflow-wrap:anywhere;word-break:break-word}ol{padding-left:24px}li{margin-bottom:10px}footer{padding:24px 0;color:#6a716d;font-size:12px}svg{max-width:100%;height:auto;display:block}.milestone{margin:20px 0;padding:22px;background:#172b3c;color:#fff9ed}.mini{color:#68766e;font-size:12px}button.print{float:right;border:1px solid #bd944e;background:none;color:#e2bf83;padding:7px 12px;cursor:pointer}@media(max-width:640px){header{padding:28px 18px}.content{padding:0 12px 30px}header .stamp{font-size:20px;padding:8px;float:none;width:max-content}h1{font-size:31px}.tabs{padding:10px 0;gap:0}.tabs button{padding:9px 10px;font-size:13px}article{padding:20px 15px;margin-top:14px}h2{font-size:24px}.notice{font-size:13px}table{min-width:720px}.print{display:none}}@media print{header{background:#fff;color:#172b3c;padding:15px}header p{color:#172b3c}.tabs,.print{display:none}article[hidden]{display:block}article{break-before:page;border:0;padding:16px 0}article:first-of-type{break-before:auto}.content{padding:0}pre{max-height:none}.table-wrap{overflow:visible}table{min-width:0;font-size:10px}th,td{padding:5px}.notice{color:#752d2b;background:#fff;border:1px solid #752d2b}.milestone{background:#fff;color:#172b3c}}'''
chart='''<div class="milestone"><svg viewBox="0 0 1000 140" role="img" aria-label="累计消耗2500币领取普通皮，4000币领取私密皮；至尊只在跨服榜前20"><path d="M50 58H950" stroke="#7b8a91" stroke-width="3"/><circle cx="590" cy="58" r="9" fill="#e2bf83"/><circle cx="914" cy="58" r="9" fill="#e2bf83"/><g fill="#fff9ed" font-size="19" font-family="Microsoft YaHei"><text x="50" y="30">累计耗币</text><text x="470" y="30">2500币 · 普通皮</text><text x="760" y="30">4000币 · 私密皮</text><text x="50" y="110">5304403 ×1 / 5304405 ×1固定阶段；5304411 ×1仅跨服榜前20</text></g></svg></div>'''
tabs=[];panels=[]
for i,(title,body) in enumerate(sections):
    tabs.append(f'<button id="tab-{i}" role="tab" aria-selected="{str(i==0).lower()}" aria-controls="panel-{i}" tabindex="{0 if i==0 else -1}" data-index="{i}">{html.escape(title)}</button>')
    rendered=markdown.markdown(body,extensions=['tables','fenced_code'])
    rendered=re.sub(r'<table>(.*?)</table>',r'<div class="table-wrap"><table>\1</table></div>',rendered,flags=re.S)
    panels.append(f'<article id="panel-{i}" role="tabpanel" aria-labelledby="tab-{i}"'+(' hidden' if i else '')+f'><h2>{i+1:02d} / {html.escape(title)}</h2>'+ (chart if i==0 else '')+rendered+'</article>')
payload=dict(generatedAt=datetime.datetime.now().astimezone().isoformat(),sourceSHA256=sources,prefixModelReady=prefix_ready,verification=verify,rankTokenTotal=rank_token_total,shopRows=len(shop),groups=groups,skinCosts=model.get('skin_costs',{}) if prefix_ready else None,configurationAlignment=model.get('configuration_alignment'))
js='''const tabs=[...document.querySelectorAll('[role=tab]')],panels=[...document.querySelectorAll('[role=tabpanel]')];function show(i,focus=false){tabs.forEach((b,j)=>{b.setAttribute('aria-selected',String(i===j));b.tabIndex=i===j?0:-1;panels[j].hidden=i!==j});if(focus)tabs[i].focus()}tabs.forEach((b,i)=>{b.addEventListener('click',()=>{show(i);window.scrollTo({top:0,behavior:'instant'})});b.addEventListener('keydown',e=>{let n=i;if(e.key==='ArrowRight')n=(i+1)%tabs.length;else if(e.key==='ArrowLeft')n=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')n=0;else if(e.key==='End')n=tabs.length-1;else return;e.preventDefault();show(n,true)})});document.querySelector('.print').addEventListener('click',()=>window.print());'''
out='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>星璃老虎机 · 数值配置 v1说明</title><style>'+css+'</style></head><body><header><button class="print">打印全部章节</button><div class="stamp">V1<br><small style="font-size:12px">数值配置说明</small></div><div class="eyebrow">BLACK FRIDAY / NUMERIC CONFIGURATION / 2026</div><h1>星璃老虎机<br>先把这版数值测清楚</h1><p>11月30日—12月6日 · 21档兑换 · 七八月返场卡＋加速兜底 · 普通2500币 / 私密4000币 · 至尊仅榜</p><div class="notice">环境未批准 · 本轮游戏实测/连续录屏未完成 · '+('独立验证文件已载入，见末页' if verify else '最终导表/编译/配置审查待机器证据汇总')+'</div></header><main class="content"><nav class="tabs" role="tablist" aria-label="配置说明章节">'+''.join(tabs)+'</nav>'+''.join(panels)+'<footer>单文件自包含 · CSS/JS/SVG/数据内嵌 · 报告浏览器验证与游戏运行验收分开 · 本页不执行GM、支付或部署操作</footer></main><script id="numeric-v1-data" type="application/json">'+json.dumps(payload,ensure_ascii=False).replace('</',r'<\/')+'</script><script>'+js+'</script></body></html>'
(E/'数值配置_v1说明.html').write_text(out,encoding='utf-8')
(E/'说明页生成回执.json').write_text(json.dumps(dict(generatedAt=payload['generatedAt'],prefixModelReady=prefix_ready,sourceSHA256=sources,htmlSHA256=hashlib.sha256((E/'数值配置_v1说明.html').read_bytes()).hexdigest(),mdSHA256=hashlib.sha256((E/'数值配置_v1说明.md').read_bytes()).hexdigest(),panels=len(sections),shopRows=len(shop),rankTokens=rank_token_total),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'panels':len(sections),'shopRows':len(shop),'rankTokens':rank_token_total,'prefixModelReady':prefix_ready,'independentVerificationLoaded':verify is not None},ensure_ascii=False))

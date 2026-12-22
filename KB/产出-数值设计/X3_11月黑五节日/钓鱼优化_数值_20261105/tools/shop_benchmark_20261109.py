"""三方兑换横比：冻结当前TSV，只给审稿建议，不改配置。"""
from pathlib import Path
import json,hashlib,math,html
import markdown
from bs4 import BeautifulSoup
from shop_roi_20261109 import table

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/三方对标_1752'

def enrich(d):
    meta=json.loads((OUT/'sources/来源.json').read_text(encoding='utf-8'))
    livefish=[r for r in table(Path(meta['fishing']['snapshot'])) if r['ContentID']=='8502']
    allpeer=table(Path(meta['slot_box']['snapshot']))
    box=[r for r in allpeer if r['ContentID']=='1357'];slot=[r for r in allpeer if r['ContentID']=='103791']
    old={int(z['ID']):z for z in livefish}
    for z in d['shop_roi']['rows'][:20]:
        a=old[z['row']]
        assert (a['ChangeItem'],int(a['ChangeItemNum']),int(a['NeedItemNum']),int(a['Limit']))==(z['item'],z['quantity'],z['coins'],z['limit'])
    assert len(box)==15 and len(slot)==21 and len(livefish)==20
    coin=d['currency']['pro_rata_usd_per_coin'];medal=d['shop_roi']['peer_medal_usd']
    def conv(z):return {'row':z['ID'],'item':z['ChangeItem'],'name':z.get('道具名') or '道具'+z['ChangeItem'],'quantity':int(z['ChangeItemNum']),'coins':int(z['NeedItemNum']),'limit':int(z['Limit']),'cost':int(z['NeedItemNum'])*medal,'source_currency':z['NeedItem']}
    b=[conv(z) for z in box];s=[conv(z) for z in slot]
    f=[{**z,'cost':z['cost_usd']} for z in d['shop_roi']['rows']]
    groups=[('传奇技能书',['19003']),('万能传奇信物（折扣/常规分档）',['52003']),('神秘金属',['55101']),('通用加速（1分钟/1小时分清）',['11001','11004']),('1小时招募加速',['11024']),('硬木板',['1015']),('高级木板',['55100']),('诅咒的龙骸（龙族装备升级）',['160110']),('通用技能碎片',['55000']),('深海成长礼包·小包',['9201082']),('深海成长礼包·大包',['9201036']),('纪念卡（不同卡，不比属性ROI）',['180079','180080','180083','180084','180088','CARD']),('外显（头像框/永久岛屿皮肤非同款）',['5304712','5304412','81195']),('互动（万能信物/新道具非同款）',['1230','INTERACT']),('传奇英雄装备宝箱',['166004']),('幸运英雄装备宝箱',['166006']),('幸运家具木匣',['154002']),('冒险阅历',['1008']),('感恩鉴赏宝箱·蓝',['230012']),('感恩鉴赏宝箱·紫',['230013'])]
    for z in f:
        if z['item'] is None:z['item']='INTERACT' if z['name']=='皮肤互动道具' else 'CARD'
    grouped=[]
    for label,ids in groups:
        zs={'name':label,'box':[z for z in b if z['item'] in ids],'slot':[z for z in s if z['item'] in ids],'fish':[z for z in f if z['item'] in ids]}
        ratios=[]
        for z in zs['fish']:
            peers=[p for p in zs['box'] if p['item']==z['item']]
            for p in peers:
                ratio=(z['cost']/z['quantity'])/(p['cost']/p['quantity'])
                ratios.append({'fish_row':z['row'],'peer_row':p['row'],'cost_ratio':ratio,'abnormal':ratio<.7 or ratio>1.3})
        zs['ratios']=ratios;grouped.append(zs)
    assert sum(len(g['box']) for g in grouped)==15 and sum(len(g['slot']) for g in grouped)==21 and sum(len(g['fish']) for g in grouped)==23
    # Whole proposed store, not separately making every duplicate row as deep as the full reference.
    spec={850104:(None,None,'撤出本期可购方案；先定岛屿皮肤定位'),850105:(None,None,'无同款/无估值；暂停列入建议可购池'),850106:(1250,1,'同款金属三档总量95个，对照100个'),850107:(118,30,'四档技能书合300本，对照300本'),850108:(147,5,'对齐福箱100勋章折扣档及限5'),850109:(235,15,'技能书合300本，勿每档都复制300本'),850110:(88,0,'按福箱期末回收/老虎机1分钟兜底等时换算；0确指不限购'),850111:(88,100,'无同款；借同面值1小时通用加速定价，100小时是候选预算上限'),850112:(25,580,'两木板档合9932940，对照9999000，差-0.66%'),850113:(11056,1,'固定5项按同物+等时加速组合；对照7518勋章'),850114:(1507,1,'同款金属三档总量95个'),850115:(882,33,'同款3碎片按600勋章；总99碎片，对照100'),850116:(None,None,'P2主城注释与X3材料内容错位；未知两项先核，不拍完整价'),850117:(176,5,'四档技能书合300本'),850118:(294,100,'对齐福箱200勋章常规档及限100'),850119:(20,20,'木板两档总量差-0.66%，非每档各9999次'),850120:(24,150,'总300高级木板，对照300'),850121:(88,10,'四档技能书合300本'),850122:(368,2,'同款金属三档总量95个'),850123:(None,None,'与800档重复同物更贵；无估值，暂停列入建议池')}
    proposals=[]
    for z in f:
        if isinstance(z['row'],int):price,limit,why=spec[z['row']]
        else:price,limit,why=z['coins'],z['limit'],'用户已定，保持；不同资产/未核效果，不能假设同款ROI'
        target=None;method=''
        if z['item'] in ['19003','55101','55100','1015','55000']:
            p=next(p for p in b if p['item']==z['item']);target=p['cost']/p['quantity']*z['quantity'];method='同SKU按每单位成本'
        if z['row']==850108:target=100*medal;method='同SKU折扣档'
        if z['row']==850118:target=200*medal;method='同SKU常规档'
        if z['row'] in [850110,850111]:target=60*medal;method='等时/等面值加速参照，非福箱同款货架'
        if z['row']==850113:target=(25+2*20+7*8+221*30+math.ceil(766666/1000))*medal;method='5项组合等量且木板向上整份取整'
        newcost=None if price is None else price*coin
        relative_roi=None if target is None or newcost is None else target/newcost
        proposals.append({'row':z['row'],'item':z['item'],'name':z['name'],'quantity':z['quantity'],'old_price':z['coins'],'old_limit':z['limit'],'suggested_price':price,'suggested_limit':limit,'reason':why,'reference_cost':target,'reference_method':method,'suggested_cost':newcost,'roi_vs_reference':relative_roi,'absolute_roi':None if z['goods_usd'] is None or newcost is None else z['goods_usd']/newcost})
    assert all(abs(z['roi_vs_reference']-1)<=.1 for z in proposals if z['roi_vs_reference'] is not None)
    olddepth=sum(z['coins']*z['limit'] for z in f)
    depth=sum(z['suggested_price']*z['suggested_limit'] for z in proposals if z['suggested_price'] is not None and z['suggested_limit']>0)
    fullsource=ROOT.parent/'第3包_20261030/接手_20261105/宝箱展开与福箱对比_当前版/当前产出_重算证据.json'
    raw=json.loads(fullsource.read_text(encoding='utf-8'))
    refmd=ROOT.parent/'第3包_20261030/接手_20261105/数值配置_v1_1502/数值配置_v1说明.md'
    line=next(x for x in refmd.read_text(encoding='utf-8').splitlines() if x.startswith('|勋章：黑五1243'))
    boxyield=float(line.split('|')[3].replace(',',''))/1000;slotyield=raw['full_opened_per_spin']['3791002']
    bridge=[{'game':'福箱','entry_price':4.99/20,'entry_yield_medals':boxyield,'cash_per_medal':(4.99/20)/boxyield},{'game':'老虎机','entry_price':4.99/25,'entry_yield_medals':slotyield,'cash_per_medal':(4.99/25)/slotyield}]
    data={'version':'20261109_1752_three_way','coin_usd':coin,'medal_usd':medal,'counts':{'box':len(b),'slot':len(s),'fish_current_tsv':len(old),'fish_pending_confirmed':3},'groups':grouped,'proposals':proposals,'bridge':bridge,
        'depth':{'fish_old_finite_coins':olddepth,'fish_proposed_finite_coins':depth,'box_finite_medals':sum(z['coins']*z['limit'] for z in b),'slot_finite_medals':sum(z['coins']*z['limit'] for z in s if z['limit']>0),'old_vs_optimal_mean_income':olddepth/d['paths']['optimal']['coin'],'proposed_vs_optimal_mean_income':depth/d['paths']['optimal']['coin'],'optimal_income':d['paths']['optimal']['coin'],'general_income':d['paths']['general']['coin']},
        'source_meta':meta,'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(meta['fishing']['snapshot']),Path(meta['slot_box']['snapshot']),fullsource,refmd]}}
    (OUT/'三方对标.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');d['shop_benchmark']=data
    return d

def md_section(d,latest=''):
    def tbl(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(str(c).replace('|','／') for c in r)+' |' for r in rows])+'\n\n'
    def detail(zs,fish=False):
        if not zs:return '无此商品'
        def cash(v):return f'${v:.4f}' if v<1 else f'${v:,.2f}'
        return '；'.join(f"{z['name']}×{z['quantity']:,} / {z['coins']:,}{'鱼币' if fish else '勋章'} / {cash(z['cost'])} / "+('不限购' if z['limit']==0 else f"限{z['limit']:,}")+f"（行{z['row']}）" for z in zs)
    text='### 兑换商店三方对标\n\n'
    text+='先说结论：怪的不只币价，更是同物数量、重复档和限购容量。当前TSV/参考稿实际为福箱15档、老虎机21档；钓鱼20条原TSV＋3条用户已定待落槽位。下表覆盖三边全部行，不按旧“16档”截断。当前价未改，后面的新价/限购全为审稿建议。\n\n'
    text+='**先分清钱花在哪：**福箱钥匙、老虎机入场币用于开/抽；兑换店花的是各自勋章。不能直接拿“勋章价×美元/把（或入场币）”。本表三边先统一兑换端用途标尺：福箱/老虎机$0.048/勋章，钓鱼沿第1节$0.03264/鱼币。美元成本＝实际兑换币价×对应兑换币单价，倍数按同一SKU的单位数量归一；同一商品有折扣/常规两档就分别比，不以每包总价硬比。\n\n'
    text+=latest
    text+='#### 方案A参考：当前三方同物横比\n\n'
    text+=tbl(['道具','福箱：每份数量 / 代币价 / 美元成本 / 限购','老虎机：同上','钓鱼现价：同上','钓鱼相对福箱成本倍数'],[[g['name'],detail(g['box']),detail(g['slot']),detail(g['fish'],True),'；'.join(f"行{z['fish_row']}对{z['peer_row']}：{z['cost_ratio']:.3f}×（{(z['cost_ratio']-1):+.1%}）" for z in g['ratios']) or '无同SKU；不同外观/卡不作同值倍数'] for g in d['groups']])
    text+='“数量”是该行道具数量，不是次数。通用加速三边没有相同SKU：钓鱼1小时60鱼币=$1.9584，老虎机1分钟1勋章；按60分钟等时成本$2.88看，钓鱼是0.68倍（便宜32%）。福箱无加速货架，仅有期末分钟回收；这只作等时参照，不伪称福箱有1小时档。招募加速也无同款，另行标记。\n\n'
    text+='#### 入场现金到兑换币：给“美元/把、美元/币”补上中间一步\n\n'
    text+=tbl(['玩法','首档入场物毛价','每把/次产出勋章期望','全部现金归给勋章时的毛取得成本/勋章','主表采用'],[[z['game'],f"${z['entry_price']:.6f}",f"{z['entry_yield_medals']:.6f}",f"${z['cash_per_medal']:.6f}",'$0.048/兑换勋章共同物品标尺'] for z in d['bridge']])
    text+='上述毛取得成本已经除以每次产勋章；不扣免费、不扣直给材料，也不是勋章内在价值。将它代入会变成某条现金买法的采购比较，不能与钓鱼用途价混算同一个ROI。真实付费路径及免费扣除仍只放第4节。\n\n'
    text+='#### 哪些地方离谱\n\n'
    text+='- **同SKU价差超过30%：**300鱼币信物对福箱折扣100勋章档贵104%，但对常规200档仅贵2%；400币信物对常规档贵36%。硬木板两档单位成本约为福箱0.612倍，便宜38.8%。通用加速是等时参照便宜32%，不是同SKU。\n'
    text+='- **限购必须按总道具数看：**技能书四档合730本，对照300本；金属三档合2572个，对照100个；木板两档合166909994，对照9999000。招募加速9999小时和通用100小时不一致；碎片只6片，对照100；高级木板40个，对照300。不是照抄“限9999”就等深。\n'
    text+='- **两项10万币：**成本标尺各$3264，当前一期四路都够不到；分别为永久岛屿皮肤和九项材料包，不能继续沿P2主城价解释X3定位。龙骸、两个成长礼包、招募加速和岛屿皮肤在两边无同款；卡/互动也不是同一资产，不能给假ROI。\n\n'
    text+='#### 方案A备选价与限购：逐项对齐，勿与B混用（未改TSV）\n\n'
    text+='同SKU建议让每单位兑换ROI对齐福箱，容差±10%；重复档共享该类总库存，不能各自复制一整店的限购。缺同款的行明确使用等时/等值组合参照，或从本期建议可购池暂移除，不能给不存在的对照ROI。移除不是配置Limit填0：0在这张表表示无限。\n\n'
    def newrow(z):
        removed=z['suggested_price'] is None
        comparison='不能核完整ROI' if z['roi_vs_reference'] is None else f"对参照ROI {z['roi_vs_reference']:.4f}×（{z['reference_method']}）"
        return [str(z['row'])+'/'+z['name'],f"{z['old_price']:,} / {z['old_limit']:,}",'暂移出可购方案' if removed else f"{z['suggested_price']:,} / "+('不限购' if z['suggested_limit']==0 else str(z['suggested_limit'])),comparison,z['reason']]
    text+=tbl(['行/商品','现价鱼币 / 限购','建议鱼币 / 限购','相对福箱目标ROI核验','依据/总量边界'],[newrow(z) for z in d['proposals']])
    a=d['depth']
    priced=sum(z['suggested_price']*z['suggested_limit'] for z in d['proposals'] if z['absolute_roi'] is not None and z['suggested_limit']>0)
    core=sum(z['suggested_price']*z['suggested_limit'] for z in d['proposals'] if z['item'] in ['19003','52003','55101','55100'] and z['suggested_price'] is not None and z['suggested_limit']>0)
    text+=f"建议后的有限池深为**{a['fish_proposed_finite_coins']:,}鱼币**，原来{a['fish_old_finite_coins']:,}鱼币；另设88币/1小时通用加速无限兜底。福箱有限池{a['box_finite_medals']:,}勋章、老虎机{a['slot_finite_medals']:,}勋章（另有无限分钟加速），统一换算后分别为${a['box_finite_medals']*.048:,.2f}/${a['slot_finite_medals']*.048:,.2f}的币用途成本容量，钓鱼候选有限池为${a['fish_proposed_finite_coins']*d['coin_usd']:,.2f}。\n\n"
    text+=f"其中已有独立估值的有限商品容量只有{priced:,}币；技能书、信物、金属、高级木板四类核心材料合计{core:,}币。**全店容量不等于实际需求**，不能把外观/卡/互动、碎片和兜底加速都当成玩家一定会买。\n\n"
    text+=f"有限池由一期收益优化平均收入的{a['old_vs_optimal_mean_income']:.2f}倍收窄到{a['proposed_vs_optimal_mean_income']:.2f}倍，当前一般约{a['general_income']:,.0f}币、优化约{a['optimal_income']:,.0f}币，仍远未买空。结构上有超R消耗出口，且不靠两个10万门槛强吞币；但当前只模拟到$174.96预算，没有真实超R全渠道收入，**只能判容量有余量，不能宣称超R整期供需已验证**。采纳后先重算全渠道最高档实际产币，再判是否要缩限购；本轮不写TSV、不动98代码。\n\n"
    text+='新卡320/800、互动2800沿用户已定；新三目标及其他玩法参数沿现稿，本节只审兑换建议。技能书/木板/信物定价均用同一首节币单价，绝对面值与未知资产边界沿后面的货架表。\n\n'
    return text

def render_review(d,latest=''):
    md='# 钓鱼兑换商店三方对标｜独立审稿\n\n'+md_section(d,latest)
    (OUT/'兑换商店三方对标.md').write_text(md,encoding='utf-8')
    soup=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
    for t in soup.find_all('table'):t.wrap(soup.new_tag('div',attrs={'class':'table-wrap'}))
    css='body{margin:0;background:#f4f1e9;color:#183047;font:16px/1.8 "Microsoft YaHei",sans-serif}main{max-width:1440px;margin:35px auto;padding:32px;background:#fffdf8}h1,h3{font-family:serif}h4{color:#805e25}.table-wrap{overflow-x:auto;margin:25px 0}table{border-collapse:collapse;min-width:1100px;width:100%;font-size:14px}td,th{border:1px solid #ded5c6;padding:12px;vertical-align:top}th{background:#e9e3d6}tbody tr:nth-child(even){background:#f8f5ef}strong{color:#765319}@media(max-width:600px){main{padding:18px;margin:12px}h1{font-size:27px}}@media print{main{max-width:none;margin:0;padding:0}table{min-width:0;font-size:10px}td,th{padding:5px}}'
    model=json.dumps(d,ensure_ascii=False).replace('</',r'<\/')
    target=OUT/'兑换商店三方对标_审稿.html'
    target.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼兑换商店三方对标</title><style>'+css+'</style><main>'+str(soup)+'</main><script id="three-way-data" type="application/json">'+model+'</script></html>',encoding='utf-8')
    return target

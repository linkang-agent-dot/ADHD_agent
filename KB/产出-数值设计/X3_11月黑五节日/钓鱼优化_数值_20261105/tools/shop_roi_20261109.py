"""货架价值/成本/ROI；名称走Item→Text，固定礼包走Item→Reward。"""
from pathlib import Path
import csv,json,hashlib

ROOT=Path(__file__).resolve().parents[1]
REF=ROOT.parent/'第3包_20261030/接手_20261105/数值配置_v1_1502'
OUT=ROOT/'收口_20261109/货架ROI_1750'

def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f,delimiter='\t'))
    return [dict(zip(rows[5],r)) for r in rows[6:] if r and r[0].isdigit()]

def enrich(d):
    OUT.mkdir(exist_ok=True)
    itempath=ROOT/'sources/per_bait/Item__Item.tsv';rewardpath=ROOT/'sources/per_bait/Reward__Reward.tsv'
    textpath=REF/'baseline_before/gdconfig/tsv/i18n/Text__Text.tsv'
    exchange=REF/'source_ActvExchange__ActvExchange.tsv'
    officialpath=ROOT/'sources/per_bait/官方完整道具价值摘录.json'
    ledgerpath=ROOT/'sources/per_bait/整活动价值复核.json'
    items={z['ID']:z for z in table(itempath)};rewards=table(rewardpath)
    text={}
    with textpath.open(encoding='utf-8-sig',newline='') as f:
        for row in csv.reader(f,delimiter='\t'):
            if len(row)>3:
                for k in row[0].split('|'):text[k]=row[3]
    official=json.loads(officialpath.read_text(encoding='utf-8'))
    ledger=json.loads(ledgerpath.read_text(encoding='utf-8'))['valuations']
    values={i:float(v['gems']) for i,v in official.items() if isinstance(v.get('gems'),(int,float))}
    values.update({i:float(v['gems']) for i,v in ledger.items() if isinstance(v.get('gems'),(int,float))})
    def name(i):
        raw=items[i]['Name']
        return text.get(raw) or (f"道具{i}（{items[i]['Desc']}）" if raw.startswith(('TXT_','Text_')) else raw)
    def value(i):
        if i in values:return values[i]/500,[],[]
        z=items.get(i,{})
        if z.get('UseEffect')=='2':
            rs=[r for r in rewards if r['RewardID']==z['UseParameter']]
            assert rs and all(r['DropType']=='1' and r['DropPara']=='10000' and (not r['MaxNum'] or r['MaxNum']==r['MinNum']) for r in rs)
            parts=[];unknown=[];known=0.
            for r in rs:
                child=r['ItemID'];n=int(r['MinNum']);v=values.get(child)
                parts.append({'item':child,'name':name(child),'quantity':n,'usd':None if v is None else n*v/500})
                if v is None:unknown.append(child)
                else:known+=n*v/500
            return (None if unknown else known),parts,unknown
        return None,[],[i]
    peers=[z for z in table(exchange) if z['ContentID']=='1357']
    rows=[];coin=d['currency']['pro_rata_usd_per_coin'];medal=.048
    for z in d['shop_rows']:
        i=z['x3_item'];unit,parts,unknown=value(i);q=z['x3_quantity'];cost=z['x3_price']*coin
        same=[]
        for p in peers:
            if p['ChangeItem']==i:
                pq=int(p['ChangeItemNum']);pc=int(p['NeedItemNum']);pv=None if unit is None else unit*pq
                same.append({'row':p['ID'],'quantity':pq,'medals':pc,'limit':int(p['Limit']),'cost_usd':pc*medal,'goods_usd':pv,'roi':None if pv is None else pv/(pc*medal)})
        known=sum(x['usd'] for x in parts if x['usd'] is not None)*q if parts else (unit*q if unit is not None else None)
        rows.append({'row':z['id'],'item':i,'name':name(i),'quantity':q,'coins':z['x3_price'],'limit':z['x3_limit'],
            'goods_usd':None if unit is None else unit*q,'cost_usd':cost,'roi':None if unit is None else unit*q/cost,
            'known_partial_usd':known,'known_partial_roi':None if known is None else known/cost,'unknown_items':unknown,'components':parts,'peers':same})
    for label,c,lim in [('钓鱼纪念卡·低价档',320,3),('钓鱼纪念卡·常规档',800,7),('皮肤互动道具',2800,1)]:
        rows.append({'row':label,'item':None,'name':label,'quantity':1,'coins':c,'limit':lim,'goods_usd':None,'cost_usd':c*coin,'roi':None,'known_partial_usd':None,'known_partial_roi':None,'unknown_items':['独立资产价未定'],'components':[],'peers':[]})
    files=[itempath,rewardpath,textpath,exchange,officialpath,ledgerpath,REF/'数值配置_v1说明.md']
    result={'version':'20261109_1750_shop_roi','coin_usd':coin,'peer_medal_usd':medal,'rows':rows,
        'convention':'跟指定老虎机文档同套面值：500钻/USD；神秘金属600、高级木板300、技能书1000、信物5000；不用其他成交价锚。兑换ROI=道具面值/(鱼币价×首节标尺)，不是现金ROI。',
        'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
    (OUT/'货架ROI.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    d['shop_roi']=result
    return d

def md_section(s):
    def money(v):return '无独立价，不能计算' if v is None else f'${v:,.2f}'
    lines=['### 现有材料及外观货架：道具价值 → 兑换成本 → ROI','',
        '道具价值沿指定老虎机文档的X3面值账：1美元＝500钻；鱼币成本统一按第1节$0.03264/币，勋章对照按$0.048/枚。每份价值＝单价×数量；兑换ROI＝每份价值÷兑换成本。这里不扣免费供给；实际购包实付只见第4节。外观/未知价不填0。', '',
        'memory同时记有成交价与其他钻率；本表按其“跟已有文档比较须沿该文档价本”的规则，保持老虎机600钻金属、300钻高级木板、1000钻技能书、5000钻信物，不混用成交锚。对照ROI也按本表公式重算，不复制老虎机旧按现金分摊的ROI列。','',
        '| 商品（实际名／兑换行） | 每份数量 | 鱼币价 | 限购 | 道具美元价值 | 兑换成本美元 | 兑换ROI | 同类对照：福箱／老虎机 |',
        '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for z in s['rows']:
        label=z['name']+('·小包' if z['item']=='9201082' else '·大包' if z['item']=='9201036' else '')
        if z['item']=='81195':label+='（永久岛屿皮肤，非商店功能）'
        val=money(z['goods_usd']);roi='未知，不填0' if z['roi'] is None else f"{z['roi']:.4f}×"
        if z['components'] and z['goods_usd'] is None:
            val=f"已知部分${z['known_partial_usd']:,.2f}＋未估项";roi=f"已知部分{z['known_partial_roi']:.4f}×；非完整ROI"
        comparisons=[]
        for p in z['peers']:
            pr='独立价未核' if p['roi'] is None else f"ROI {p['roi']:.4f}×"
            comparisons.append(f"同款×{p['quantity']}，{p['medals']}勋章，限{p['limit']}；成本${p['cost_usd']:.3f}，{pr}")
        peer='；'.join(comparisons) or '两店无同款，不能硬比ROI'
        if z['item']=='11004':peer='两店无1小时同款；老虎机1分钟/1勋章，60份等量成本$2.88，ROI 0.5556×（占60次兑换）'
        if z['item'] is None and '纪念卡' in label:peer='同类非同款：老虎机返场卡150/300勋章，成本$7.20/$14.40；独立价未知'
        if z['item'] is None and label=='皮肤互动道具':peer='同类非同款：万能互动信物10000勋章，成本$480；功能不同，ROI不可直接比'
        cells=[f"{label}（{z['row']}）",z['quantity'],f"{z['coins']:,}",z['limit'],val,f"${z['cost_usd']:,.2f}",roi,peer]
        lines.append('| '+' | '.join(str(x).replace('|','／') for x in cells)+' |')
    lines+=['','**结论1｜高低档。** 已知完整材料档从1小时加速0.8170×、常规信物0.7659×到硬木板约2.0424×，同币买材料离散明显；技能书1.8382～1.9608×，金属0.9804～1.0049×。未知外观不放进最低ROI排名。',
        '**结论2｜同类甜苦。** 相同数量归一后，4本/125币、8本/250币技能书及高级木板，比福箱及老虎机同款约紧5.88%；6本/200币、3本/100币技能书紧11.76%。硬木板约甜63.40%；400币信物比两店200勋章常规档紧26.47%，300币档仅紧1.96%。同款金属1250币档为1×，与两店金属一致。',
        '**结论3｜改价建议（仅审稿，未改配置）。** 若目标是同款ROI接近两店：4本技能书125→118币、8本250→235、6本200→176、3本100→88；2高级木板25→24；400币信物→294（对齐常规档）；硬木板16666份15→25、13333份12→20，收窄偏甜档。已定纪念卡320/800与互动2800保持；两项10万币先核定位和内容，不能沿P2价直接宣称合理。','',
        '### 两项10万币：到底买什么，为什么这么贵','',
        '两行均沿旧P2兑换价直接带入：原注释分别是“主城皮肤本体”和“2025深海节主城自选道具”。这是价格来源，不是X3合理性证明；第二行在X3已经变成材料礼包。100000币对应本稿成本标尺$3264，约是收益优化一期平均9810.64币的10.19倍；它是价值成本等值，不是实际要充值$3264。四条现有一期路线均不能到此档。',
        '捕鱼商店（81195）使用效果14→岛屿皮肤1026，永久解锁岛屿外观，不会开出一个兑换商店。外观无可靠独立估值，因此ROI未知；若定位一期核心目标，10万币与当前供给不匹配，建议撤出本期核心目标或重新定门槛，不能只给它贴高ROI。',
        '深海成长礼包·大包（9201036）使用效果2→Reward82062251，是固定九项材料，不是主城自选箱。小包9201082→Reward82062250同样是固定材料；Text中两者都叫“深海成长礼包”，本表加大/小包区分，未擅改游戏文本。','']
    for z in s['rows']:
        if not z['components']:continue
        lines+=['**'+z['name']+'（'+str(z['item'])+'）展开：** '+ '；'.join(f"{p['name']}×{p['quantity']:,}（{money(p['usd'])}）" for p in z['components'])+'。','']
    lines+=['大包含诅咒的龙骸和通用技能碎片，官方价值表为空、已核钻店无钻价；只列已知部分，不能断言完整ROI低于1。其X3真实内容与P2主城注释不一致应先修内容/定位；在未知两项未核价前，不拍一个精确新售价。小包完整ROI约0.9485×，与金属1×相近。', '',
        '名称来源：冻结Item表Name→Text中文列，描述和用途再核UseEffect/UseParameter→Reward。诅咒的龙骸用于龙族船只装备升级，通用技能碎片用于兑换已合成的船只技能碎片；均非外观。来源路径及SHA保存在货架ROI_1750/货架ROI.json。','']
    return '\n'.join(lines)

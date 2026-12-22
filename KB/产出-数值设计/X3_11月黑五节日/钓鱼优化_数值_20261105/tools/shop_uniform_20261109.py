"""17:53单位代币价值核实与统一主货架候选；只算审稿，不改配置。"""
from pathlib import Path
import json,hashlib,math
import markdown
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/单位收益统一价_1753'

def enrich(d):
    OUT.mkdir(exist_ok=True)
    officialpath=ROOT/'sources/per_bait/官方完整道具价值摘录.json';ledgerpath=ROOT/'sources/per_bait/整活动价值复核.json'
    official=json.loads(officialpath.read_text(encoding='utf-8'));ledger=json.loads(ledgerpath.read_text(encoding='utf-8'))['valuations']
    vals={i:v['gems']/500 for i,v in official.items() if isinstance(v.get('gems'),(int,float))}
    vals.update({i:v['gems']/500 for i,v in ledger.items() if isinstance(v.get('gems'),(int,float))})
    # Whole finite known-value box shelf: unknown assets excluded from both numerator and denominator.
    peers=[z for g in d['shop_benchmark']['groups'] for z in g['box']]
    basket=[]
    for z in peers:
        value=vals.get(z['item'])
        if value is not None and z['limit']>0:basket.append({**z,'unit_usd':value,'stock_goods_usd':value*z['quantity']*z['limit'],'stock_cost_usd':z['cost']*z['limit']})
    totalvalue=sum(z['stock_goods_usd'] for z in basket);totalcost=sum(z['stock_cost_usd'] for z in basket)
    roi=totalvalue/totalcost;coin=d['currency']['pro_rata_usd_per_coin'];rate=roi*coin
    yields=[]
    for game in ['box','slot','fish']:
        zs=[z for g in d['shop_benchmark']['groups'] for z in g[game]]
        for z in zs:
            v=z.get('goods_usd') if game=='fish' else (None if z['item'] not in vals else vals[z['item']]*z['quantity'])
            if v is not None:yields.append({'game':game,'row':z['row'],'item':z['item'],'name':z['name'],'quantity':z['quantity'],'price':z['coins'],'limit':z['limit'],'goods_usd':v,'usd_per_token':v/z['coins']})
    rows=[]
    for z,a in zip(d['shop_roi']['rows'],d['shop_benchmark']['proposals']):
        price=limit=None;why='缺独立资产价或内容定位未核，暂移出建议可购池'
        if z['goods_usd'] is not None:
            price=max(1,math.floor(z['goods_usd']/rate+.5));limit=a['suggested_limit'];why='统一主货架已核价值/币；整数就近，非同SKU逐项照福箱'
            if z['item'] in ['11004','11024']:limit=20;why='每种20小时候选材料预算，非福箱同款限购；不设同价无限档'
            if z['item']=='55100':limit=z['limit'];why='保持现有总40个，不因参考300个就扩大投放'
        if z['item'] is None:price=z['coins'];limit=z['limit'];why='用户已定卡/互动，独立效用未核；不纳入材料统一价或材料ROI'
        achieved=None if price is None or z['goods_usd'] is None else z['goods_usd']/price
        rows.append({'row':z['row'],'item':z['item'],'name':z['name'],'quantity':z['quantity'],'old_price':z['coins'],'old_limit':z['limit'],'price':price,'limit':limit,'goods_usd':z['goods_usd'],'usd_per_coin':achieved,'roi':None if achieved is None else achieved/coin,'roi_vs_target':None if achieved is None else achieved/rate,'reason':why})
    priced=[z for z in rows if z['usd_per_coin'] is not None]
    value=sum(z['goods_usd']*z['limit'] for z in priced);costcoins=sum(z['price']*z['limit'] for z in priced)
    finite=sum(z['price']*z['limit'] for z in rows if z['price'] is not None and z['limit']>0)
    assert all(abs(z['roi_vs_target']-1)<.1 for z in priced)
    stagepath=ROOT/'单渔场图鉴阶段投放_20261106/图鉴阶段_当前调整.json'
    stage=json.loads(stagepath.read_text(encoding='utf-8'));stage_tokens=sum(z['target_goods'].get('52003',0) for z in stage['active_stages'])
    fish_y=[z['usd_per_token'] for z in yields if z['game']=='fish' and z['item'] in ['19003','52003','55101','11004','11024','55100','1015']]
    rebase=next(z for z in rows if z['row']==850106)['usd_per_coin']
    data={'version':'20261109_1753_uniform_main_shelf','valuation_mode':'fixed_current_coin_reference_for_candidate_comparison_not_rebased','rebased_metal_coin_usd':rebase,'rebased_stock_roi':value/(costcoins*rebase),'coin_usd':coin,'yield_rows':yields,'box_known_basket':basket,'box_known_goods_usd':totalvalue,'box_known_cost_usd':totalcost,'box_known_medals':totalcost/.048,'target_roi':roi,'target_usd_per_fish_coin':rate,'proposals':rows,
        'result':{'priced_value_usd':value,'priced_coins':costcoins,'priced_roi':value/(costcoins*coin),'priced_roi_vs_box':value/(costcoins*coin)/roi,'whole_finite_coins_including_unpriced_confirmed':finite,'fish_current_max_to_min_yield':max(fish_y)/min(fish_y),'fish_new_max_to_min_yield':max(z['usd_per_coin'] for z in priced)/min(z['usd_per_coin'] for z in priced),'store_tokens_before':130,'store_tokens_after':sum(z['quantity']*z['limit'] for z in rows if z['item']=='52003' and z['price'] is not None),'box_store_tokens':sum(z['quantity']*z['limit'] for z in peers if z['item']=='52003'),'collection_tokens':stage_tokens},
        'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [officialpath,ledgerpath,stagepath,ROOT/'收口_20261109/三方对标_1752/三方对标.json',Path(r'C:\Users\linkang\.claude\projects\C--Users-linkang\memory\reference_x3_progression_delivery_channels.md')]}}
    (OUT/'统一价模型.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');d['shop_uniform']=data
    return d

def md_section(d):
    def tbl(h,rows):return '\n'.join(['| '+' | '.join(h)+' |','| '+' | '.join(['---']*len(h))+' |']+['| '+' | '.join(str(x).replace('|','／') for x in r)+' |' for r in rows])+'\n\n'
    text='#### 17:53核实：每枚代币到底换多少价值\n\n'
    text+='技能书$2、万能传奇信物$10、金属$1.2、小时加速$1.6均沿同一面值。下面是“商品美元价值÷兑换价”，不是充值现金/币，也不能替换第1节统一成本标尺。\n\n'
    wanted=['19003','52003','55101','11004','11024','55100','1015']
    labels={'box':'福箱','slot':'老虎机','fish':'钓鱼'}
    text+=tbl(['玩法／行／道具','每份数量／币价','每枚币兑换的道具美元价值','限购'],[[labels[z['game']]+'/'+str(z['row'])+'/'+z['name'],f"{z['quantity']} / {z['price']}",f"${z['usd_per_token']:.6f}",z['limit']] for z in d['yield_rows'] if z['item'] in wanted])
    text+='**粗算核实：**钓鱼4本/125币与8本/250币都是$0.064/币，6本/200与3本/100为$0.060；信物300/400为$0.033333/$0.025；金属34/1250为$0.032640；小时加速为$0.026667。信物400币档和技能书125币档相差2.56倍；再算硬木板，最高/最低约'+f"{d['result']['fish_current_max_to_min_yield']:.3f}倍，店内确实离散。\n\n"
    text+='**两处需要纠正：**老虎机和福箱的信物是100勋章限5＋200勋章限100，合计105，不是全店只有5。折扣信物和书均$0.10/勋章，但常规信物是$0.05、金属$0.048；参照店本身也没有全店同收益。钓鱼300/400币买1信物，相当于125币技能书档的9.6/12.8本书；老虎机折扣档相当5本，常规档相当10本。不能只比钓鱼常规价和老虎机折扣价。\n\n'
    r=d['result']
    text+=f"**信物是否过量：**店内130对105，高23.81%，不是26倍。KB“独占信物是护城河”说的是专属英雄BP信物（51031/51035等），52003是商城也卖的通用信物；不能据此直接总限5。但现有图鉴稿满领还给{r['collection_tokens']}个，只看商店＋图鉴两个渠道，当前满拿上限{130+r['collection_tokens']}，候选B为{r['store_tokens_after']+r['collection_tokens']}；不是人均实得。BP/成就/榜奖及同窗活动尚须同SKU总账，不能据商店一项宣布整期投放安全，也不新增所谓独占养成线。\n\n"
    text+='#### 方案B（本轮推荐）：主货架统一单位收益，整体对齐福箱已核价篮子\n\n'
    text+='两项要求不能同时逐行成立：福箱书/折扣信物ROI2.0833、常规信物1.0417、金属1.0000，本身就不同。方案A保留“逐项照福箱”，必然保留这种差异；本轮B优先满足“店内统一”，用福箱**已核价、有限库存全兑篮子**的整体ROI作统一目标，接受个别道具不再逐项对齐福箱。这个ROI不是整活动/实际付费ROI。\n\n'
    text+=tbl(['福箱已核价商品','库存道具面值USD','库存成本USD（勋章×$0.048）'],[[z['name']+'/'+z['row'],f"${z['stock_goods_usd']:,.4f}",f"${z['stock_cost_usd']:,.4f}"] for z in d['box_known_basket']])
    text+=f"福箱11个已核价档合计价值${d['box_known_goods_usd']:,.4f}、成本${d['box_known_cost_usd']:,.4f}（{d['box_known_medals']:,.0f}勋章），目标ROI＝**{d['target_roi']:.6f}×**。未估价的头像框/互动/家具/碎片从分子与分母一起排除，不填0。用当前首节$0.03264/币作为固定比较尺，统一主货架每币兑换价值＝0.03264×{d['target_roi']:.6f}＝**${d['target_usd_per_fish_coin']:.6f}/币**；建议币价＝一份面值÷此数，再就近取整。\n\n"
    text+='**固定比较尺的限制：**0.03264原本来自现价1250币换34金属；B改成805币后，按新金属重估约为$0.050683/币。若再用这个新币价做分母，统一货架的ROI会回到约1倍，不会仍是1.55倍。因此“金属反推币价、全店同一兑出价、改价后仍有福箱1.55倍ROI”三件事不能同时作为定义成立。下面的1.55倍只作当前固定标尺下的候选横比；若最终要求按新兑换率估币，须接受新口径约1倍，或先独立确定现金取得价再算付费ROI。实施前先确定这一点并重算所有美元节，不能静默换锚。\n\n'
    def row(z):
        removed=z['price'] is None
        return [str(z['row'])+'/'+z['name'],f"{z['old_price']} / {z['old_limit']}",'暂移出' if removed else f"{z['price']} / {z['limit']}",'不编价' if z['usd_per_coin'] is None else f"${z['usd_per_coin']:.6f} / {z['roi']:.4f}×",z['reason']]
    text+=tbl(['商品／行','现价/限购','B建议价/限购','B每币价值／ROI','边界'],[row(z) for z in d['proposals']])
    text+=f"B已核价主货架的单币收益最大/最小仅{r['fish_new_max_to_min_yield']:.4f}倍；满兑价值${r['priced_value_usd']:,.4f}、币容量{r['priced_coins']:,}，整体ROI **{r['priced_roi']:.6f}×**，相对福箱偏差{r['priced_roi_vs_box']-1:+.2%}（允许±10%）。价格统一不会让无限兑换变得安全：B把两种小时加速各限20，不增设同价无限档；20是候选投放预算，不冒称来自福箱限购。期末沿已定鱼币→冒险阅历回收规则。\n\n"
    text+=f"含已定卡/互动、但不把其未知效用加进材料ROI，B全店有限币容量{r['whole_finite_coins_including_unpriced_confirmed']:,}。书合300、通用信物合{r['store_tokens_after']}、金属合95、硬木板合9932940；高级木板保持40，不因福箱300而扩投。龙骸、两项10万档及无独立价的通用碎片暂不列B可购池；小包价格只是按已核展开面值推算，异常内容量仍待核。已定卡320/800和互动2800保持，独立效用未定所以不硬套材料统一价。\n\n"
    text+='**当前推荐B供用户评审，未批准、未改TSV或98代码。**固定当前比较尺时，它满足已核价主货架统一收益和同范围整体ROI接近福箱；不声称按新金属价重估后ROI仍1.55，也不声称完整商店未知效用、真实购买组合或超R供需已通过。下方A保留逐项对齐的备选，不能把A的无限兜底与B价格拼在一起实施。\n\n'
    return text

def render_piece(d):
    text='# 钓鱼商店｜单位收益核实与统一价建议\n\n'+md_section(d)
    (OUT/'单位收益统一价_审稿.md').write_text(text,encoding='utf-8')
    soup=BeautifulSoup(markdown.markdown(text,extensions=['tables']),'html.parser')
    for i,t in enumerate(soup.find_all('table')):
        if i==0:t['style']='min-width:760px;table-layout:fixed'
        t.wrap(soup.new_tag('div',attrs={'class':'table-wrap'}))
    css='body{background:#f4f1e9;color:#183047;font:16px/1.8 "Microsoft YaHei",sans-serif;margin:0}main{max-width:1380px;margin:30px auto;padding:32px;background:#fffdf8}h1{font-family:serif}h4,strong{color:#805e25}.table-wrap{overflow-x:auto;margin:25px 0}table{border-collapse:collapse;min-width:1000px;width:100%;font-size:14px}td,th{border:1px solid #ded5c6;padding:12px;text-align:left;vertical-align:top}th{background:#e9e3d6}tr:nth-child(even){background:#f8f5ef}@media(max-width:600px){main{margin:12px;padding:18px}h1{font-size:27px}}'
    model=json.dumps(d,ensure_ascii=False).replace('</',r'<\/')
    (OUT/'单位收益统一价_审稿.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼商店统一价审稿</title><style>'+css+'</style><main>'+str(soup)+'</main><script id="uniform-data" type="application/json">'+model+'</script></html>',encoding='utf-8')

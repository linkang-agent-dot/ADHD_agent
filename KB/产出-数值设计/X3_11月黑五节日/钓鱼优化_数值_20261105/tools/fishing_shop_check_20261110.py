"""17:52 factual supplement, delivered under later approved copy-shop policy."""
from pathlib import Path
import csv,json,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/统一币价与投放_2020';SRC=ROOT/'收口_20261109/三方对标_1752/sources'
def rows(path):
 with path.open(encoding='utf-8-sig',newline='') as f:
  a=csv.reader(f,delimiter='\t')
  for _ in range(6):head=next(a)
  ix=[(i,k) for i,k in enumerate(head) if k and not k.startswith('列')]
  return [{k:r[i] for i,k in ix if i<len(r) and r[i]} for r in a if r and r[0].isdigit()]
def table(h,rs):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rs)+'\n\n'
def main():
 paths=[SRC/'fishing_ActvExchange.tsv',SRC/'slot_box_ActvExchange.tsv'];old={x['ID']:x for x in rows(paths[0]) if x['ContentID']=='8502'};peer=rows(paths[1]);box={x['ID']:x for x in peer if x['ContentID']=='1357'};slot={x['ID']:x for x in peer if x['ContentID']=='103791'}
 m=json.loads((OUT/'反推共享预算候选.json').read_text(encoding='utf-8'));new=m['shop'];unit={'19003':2.,'52003':10.,'55101':1.2,'11004':1.6,'11024':1.6,'1015':.03/500,'55100':.6};facts=[]
 for i in ['850107','850109','850117','850121','850108','850118','850106','850114','850122','850110','850111','850112','850119','850120']:
  z=old[i];item=z['ChangeItem'];qty=int(z['ChangeItemNum']);price=int(z['NeedItemNum']);limit=int(z['Limit']);facts.append({'row':i,'item':item,'quantity':qty,'price':price,'limit':limit,'total_item':qty*limit,'goods_usd_per_fish_coin':qty*unit[item]/price})
 totals={item:sum(z['total_item'] for z in facts if z['item']==item) for item in ['19003','52003','55101','1015','55100']};newtot={item:sum(z['quantity']*z['limit'] for z in new if z['item']==item and z['limit']>0) for item in totals}
 priced=[z for z in new if z['limit']>0 and z['goods_usd'] is not None];value=sum(z['goods_usd']*z['limit'] for z in priced);cost=sum(z['cost_usd']*z['limit'] for z in priced);finite=sum(z['price']*z['limit'] for z in new if z['limit']>0)
 checks=[{'name':'token discount and regular both exist in box/slot','passed':all(int(z['Limit'])==lim and int(z['NeedItemNum'])==p for store,ids in [(box,['135701','135707']),(slot,['3791001','3791007'])] for z,lim,p in [(store[ids[0]],5,100),(store[ids[1]],100,200)])},{'name':'old totals exact','passed':totals=={'19003':730,'52003':130,'55101':2572,'1015':166909994,'55100':40}},{'name':'copy totals exact','passed':newtot=={'19003':300,'52003':105,'55101':100,'1015':9999000,'55100':300}}]
 d={'status':'FACT_CHECK_ONLY_COPY_SHOP_POLICY_PRESERVED','coin_usd':.048,'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'old_rows':facts,'old_total_items':totals,'new_total_items':newtot,'peer_token_total':105,'old_token_excess_ratio':130/105-1,'old_token_book_equivalent':[300/(125/4),400/(125/4)],'peer_token_book_equivalent':[100/20,200/20],'old_book_vs_regular_token_yield_ratio':(.064/.025),'old_core_max_min_including_wood':max(z['goods_usd_per_fish_coin'] for z in facts)/min(z['goods_usd_per_fish_coin'] for z in facts),'finite_pool_coin':finite,'priced_finite_goods_usd':value,'priced_finite_cost_usd':cost,'priced_finite_basket_roi':value/cost,'minute_sink_unlimited':any(z['item']=='11001' and z['price']==1 and z['limit']==0 for z in new),'checks':checks,'configuration_written':False}
 text='### 0. 三方对标补核：旧店价（作废）与照抄建议\n\n建议仍按已拍板的照抄方案，不恢复旧店独立调价。**下表旧店列仅为作废历史，供核实粗算，不能作为当前货架或币价输入。**“美元兑出值/币”是商品价值÷该行代币价，用于看性价比，不是鱼币单价。所有三方兑换成本和ROI仍用唯一$.048标尺。\n\n'
 text+=table(['商品','福箱','老虎机','钓鱼旧店','旧店兑出值/币','建议钓鱼价／限购'],[
 ['传奇技能书（$2/本）','1本/20勋章，限300','同福箱','4本125币限60；另有8/250、6/200、3/100；合730本','主档$.064','照抄1本20币、限300'],
 ['万能传奇信物（$10/个）','100限5＋200限100，总105','同福箱','300限30＋400限100，总130','$.033333／$.025','照抄100限5＋200限100，总105'],
 ['神秘金属（$1.2/个）','1个25勋章、限100','同福箱','34个1250限38；41个1500限30；10个375限5；合2572个','$.03264／$.0328／$.032','照抄1个25币、限100'],
 ['通用加速','无同款兑换档','1分钟1勋章、无限','1小时60币、限100小时','按整小时$1.6为$.026667','老虎机可选1分钟1币、无限，未默认加入；等时1小时60币，不称收紧限购'],
 ['招募加速','无同款','无同款','1小时60币、限9999小时','按$1.6/小时为$.026667','不在照抄店中，不擅自给它另造同价位'],
 ['硬木板','1000个1勋章、限9999份','同福箱','16666个15币限9999＋13333个12币限20','约$.066664～.066665','照抄1000个1币、限9999份'],
 ['高级木板','1个8勋章、限300','同福箱','2个25币、限20份，总40个','$.048','照抄1个8币、限300；该项总量会提高，不是假称全部收紧']])
 text+='**性价比离散成立，但比较档位要一致。**旧125币4本书的兑出值为$.064/币，400币信物为$.025/币，相差2.56倍；加上旧硬木板，已核核心档最高/最低约2.667倍。钓鱼300/400币的1信物，分别相当9.6/12.8本主档书；参照店折扣/常规信物分别相当5/10本。信物在旧店相对书偏贵的方向成立，不能只拿钓鱼常规档与参照折扣档比较。\n\n'
 text+='**“老虎机只有5个信物”需要纠正：5是折扣库存，还有100个常规库存，总105。**旧钓鱼130比105高23.81%，不是130对5。照抄后总105；是否整期过投还要合并图鉴、成就、BP、榜奖、累充等渠道，不把商店库存当人均实得。52003是万能传奇信物，不能直接套用针对专属英雄信物的“独占护城河”判断而把通用库存压到5。\n\n'
 text+=table(['同物总量上限','旧钓鱼','照抄后','应怎样读'],[['书',730,300,'按每份数量×限购合计，不只看60/50这些次数'],['通用信物',130,105,'折扣5＋常规100，两档必须一起算'],['金属',2572,100,'旧每份34/41/10导致总量远超参照'],['硬木板',166909994,9999000,'两边都有9999份，但每份数量不同；旧量约16.69倍'],['高级木板',40,300,'照抄会增加7.5倍，应在全渠道预算中特别标出']])
 text+=f'**统一币价不等于所有商品的ROI相同。**源店书/折扣信物的兑出值是$.10/勋章，常规信物$.05、金属$.048；按$.048成本，ROI分别约2.0833/1.0417/1.0000。照抄保留源店这种促销层次，不再另造统一兑出率B。按同一估值边界，11个已核价有限档整份库存合计价值${value:,.4f}、成本${cost:,.4f}，篮子ROI={value/cost:.9f}×，钓鱼与福箱相同；4个未知资产不填0，分钟无限档不硬算进有限篮子。这不是整活动现金ROI或玩家实际兑换ROI。\n\n'
 text+=f'福箱15档主表有限池深{finite:,}币，老虎机分钟兜底仅列未选可选项，若选中则为无限。当前最高已测候选约7,945币，只能作为该预算下体验例，不能据此宣布全部超R消耗与全渠道投放已经安全；更高付费段和偏好采购仍须另核。后面的新店表给出最终建议价/限购，不再使用本节旧店兑出值反推币价。\n\n'
 (OUT/'三方对标补核.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');(OUT/'三方对标补核.md').write_text(text,encoding='utf-8');assert all(x['passed'] for x in checks);print(json.dumps({'passed':True,'old_totals':totals,'new_totals':newtot,'priced_basket_roi':value/cost,'finite_pool':finite},ensure_ascii=False))
if __name__=='__main__':main()

"""Component pricing: verified shop units, sales facts and explicitly conditional forecasts."""
from pathlib import Path
import csv,json,hashlib,datetime,markdown
from bs4 import BeautifulSoup
from fishing_daily_clone_20261110 import tab
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/组件定价_2048';REPO=ROOT.parent/'第3包_20261030/_sources'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(h,rs):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+''.join('| '+' | '.join(map(str,r))+' |\n' for r in rs)+'\n'
def J(n):return json.loads((OUT/(n+'.json')).read_text('utf8'))
def build():
 OUT.mkdir(exist_ok=True);shop=list(csv.DictReader((ROOT/'sources/p2/2116_live.csv').open(encoding='utf-8-sig')));sel=[x for x in shop if x['A_INT_id'] in [str(i) for i in range(21165100,21165110)]]
 ap=ROOT/'sources/p2/value_anchor_20261106_authorized.json';a=json.loads(ap.read_text('utf8'));ids={'11119595','11119599','11119603','111111018','11116305','11116391'};v={str(x[0]):x for x in a['rows'] if x and str(x[0]) in ids}
 usd=lambda i:100/float(v[i][3]);coin1=usd('11116305')/56;coin2=usd('11116391')/28;assert abs(coin1-coin2)<1e-12
 p2=J('p2_component_full')['data'];den=next(x['users'] for x in p2 if x['asset_id']=='111111018' and x['change_type']=='2');components=[]
 pairs=J('p2_price_pairs')['data']
 for item,cost in [('11119595',5000),('11119599',5000),('11119603',5000),('11116305',56),('11116391',28)]:
  prices={x['observed_unit_price'] for x in pairs if x['asset_id']==item};assert prices=={cost},(item,prices)
 for item,slot,label in [('11119595','21165102','翅膀·小鱼'),('11119599','21165103','炮台·大鱼'),('11119603','21165101','主城特效')]:
  q=next(x for x in p2 if x['asset_id']==item);components.append({'item':item,'exchange_id':slot,'name':label,'price':5000,'limit':1,'users':q['users'],'quantity':q['quantity'],'rate_among_exchange_users':q['users']/den,'p2_item_valuation_usd':usd(item),'p2_store_marker_cost_usd':5000*coin1,'x3_same_marker_price':round(5000*coin1/.048/10)*10})
 rev='f32baeb0b1d5461a36b515cbfd4b76796fe02d2d';source={};hashes={}
 for n in ['Pack__Pack','Pack__PackPrice','Reward__Reward','Item__Item']:
  rr,hashes[n]=tab(rev,n)
  if n=='Pack__Pack':source['packs']=[x for x in rr if x['ID'] in ['19400','210617','210921','19264','19242','19244']]
  elif n=='Pack__PackPrice':source['prices']=[x for x in rr if x['Id'] in {'111','115','116'}]
  elif n=='Reward__Reward':source['rewards']=[x for x in rr if x['RewardID'] in {y['Content'] for y in source['packs']}]
  else:source['items']=[x for x in rr if x['ID'] in {'81001','81151','81051','5301301','5301703','53036','15175','15176'}]
 sales=J('x3_sku_totals')['data'];row=lambda period,sku:next(x for x in sales if x['p']==period and x['iap_id']==sku)
 city=row('万圣全期','19400');recent=row('近7日','19400');nineteen=J('x3_19_window')['data'];r19=next(x for x in nineteen if x['p']=='19.99首7日');n=recent['payers'];rate19=r19['buyers']/r19['payers']
 forecasts={'reference_payers':n,'reference_window':'2026-11-03..09, all servers, all valid payers; not future fishing exposure','source_19_first7_rate':rate19,'price_19':{'price':19.99,'transfer_factor':[.5,1.0],'expected_units':[round(n*rate19*.5),round(n*rate19)],'scope':'per component SKU, conditional scenario not measured price elasticity'},'price_49':{'price':49.99,'transfer_factor':[.25,.5],'expected_units':[round(n*rate19*.25),round(n*rate19*.5)],'scope':'per component SKU; extra price sensitivity assumption, unvalidated'},'shop':{'reference_exchange_users':1000,'expected_units_by_component':[1000*x['rate_among_exchange_users'] for x in components[:2]],'scope':'P2 same-store conversion scenario; target X3 exchange users not known; quantities not additive unique buyers'},'rank':{'cash_sales':0,'awards_per_cross_group':2,'recipients_per_cross_group':1,'scope':'Top1 two parts, capacity not realized sales or incremental revenue'}}
 emitpath=ROOT/'收口_20261109/统一币价与投放_2020/反推共享预算候选.json';em=json.loads(emitpath.read_text('utf8'))
 history=[Path(r'C:\Users\linkang\.claude\projects\C--Users-linkang\memory\project_x3_cosmetic_price_ladder.md'),Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_主城皮肤投放对比_20261008\README.md'),Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_付费结构_20260923\皮肤线拆分_获取与深度.md')]
 warehouse={p.stem:json.loads(p.read_text('utf8')) for p in OUT.glob('*.json') if p.stem.startswith(('x3_','p2_')) and not p.stem.endswith('_error')}
 d={'status':'REVISED_COMPONENT_PROPOSAL_NOT_CONFIGURED','coin_usd':.048,'p2_reference':{'activity':'21129514','currency':'111111018','currency_is_exchange_not_entry':True,'shop_rows':sel,'anchor_rows':v,'anchor_manifest':{'path':str(ap),'sha256':sha(ap)},'marker_coin_usd':coin1,'secondary_marker_coin_usd':coin2,'raw_currency_valuation_usd':usd('111111018'),'marker_note':'P2 material purchasing-power yardstick, not actual cash cost; does not replace X3 $.048','exchange_users':den,'components':components},'x3_source':source,'x3_source_commit':rev,'x3_source_sha256':hashes,'city_sales':city,'recent_city':recent,'forecasts':forecasts,'warehouse':warehouse,'history':[{'path':str(p),'sha256':sha(p)} for p in history],'free_affordability_reference':{'status':'previous pending emission scenario, old BP/50 batch; not new all-module forecast','free_coin':em['cases']['free']['new_coin'],'old_raw_free_coin':em['cases']['free']['old_coin'],'source_path':str(emitpath),'sha256':sha(emitpath)},'recommendation':'RANK_TOP1_ONLY_PENDING','recommendation_note':'本期先仅总榜Top1各1件，不急于为组件创造现金价；不是用户已拍板','configuration_written':False}
 (OUT/'组件定价模型.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8');return d
def render_section(d):
 p=d['p2_reference'];city=d['city_sales'];f=d['forecasts'];sales=d['warehouse']['x3_sku_totals']['data'];find=lambda period,sku:next(x for x in sales if x['p']==period and x['iap_id']==sku)
 b='## 5. 组件卖不卖：按P2商店和X3真实销量重写（20:48）\n\n'
 b+='**建议本期先选方案2：组件仅总榜Top1投两件，暂不直卖。**P2确实把同款鲸鱼组件标价放在店里，但同档换到X3约3,720鱼币/件；这并非免费玩家靠本期时长就能兑到的轻档。X3的$99.99主城包有成交，但覆盖窄；$19.99组件目前也没有销量实证，不能由“更便宜”推出一定卖得动。此建议待用户选，不是已经把两件加入榜奖。 <a href="#component-options" onclick="document.getElementById(\'component-options\').scrollIntoView();return false;">直接看三方案</a>\n\n'
 b+='### P2到底怎么卖，卖了多少\n\n'
 b+='参照是**2026深海弹珠21129514**挂的高级兑换店，使用兑换币111111018；不是入场弹珠11112649，也不是此前只看过的钓鱼装饰升级道具。翅膀、炮台和特效是与X3鲸鱼船套装相应的P2主城套装部位，P2放主城、X3放船，属性和装配价值不能直接视作相同。\n\n'
 b+=table(['P2商品／兑换位','币价／限购','实际件数／买家','占本店兑换玩家','材料共同标尺USD'],[[x['name']+' '+x['item']+'／'+x['exchange_id'],'5,000／每人1',str(x['quantity'])+'件／'+str(x['users'])+'人',f"{x['rate_among_exchange_users']:.2%}",f"${x['p2_store_marker_cost_usd']:.2f}"] for x in p['components']])
 b+=f"数仓查2026-06-01～07-01全服，只取 `activity_exchange / reason_sub_id=21129514`；实际本店兑换流水出现在06-17～27，兑换玩家 **{p['exchange_users']:,}人**。两件组件共66件，24与42人可能重叠，不能相加当66个买家；特效147件不算进两件组件。此前06-24～07-01局部窗口的17/26只覆盖后半段，已被完整观察窗24/42替换。这是消耗活动币的兑换量，不是现金订单。\n\n"
 b+='**美元要分三种数，不能混用：**P2价本中组件的$100量级为2.5，单件道具估值＝$40；同店红色万能碎片$2换56币、天赋页$1换28币，两项一致给出 **P2每高级兑换币约$1/28** 的材料购买力标尺。于是5,000币＝**$178.57标尺兑换成本**，不代表玩家必须实付$178.57，也不代表组件本身价值$178.57。价本里直接给该币的$2.8面值会算出$14,000/件，与同店两项材料不一致，不能拿它当现金门槛。\n\n'
 b+='历史价格有流水交叉验证：同玩家、同created_at且只有一笔高级币扣减的配对样本，翅膀22笔、炮台34笔、特效134笔均为5,000币/件；红碎14,292笔为56币/个、天赋页1,700笔为28币/个。同一玩家同秒多次兑换等非唯一事件不纳入此价格核验，不把未配对事件当异常或零价。\n\n'
 b+='按用户指定的X3共同币价 **1鱼币＝$0.048**，严格对齐这套P2店价标尺：$178.5714÷0.048＝3,720.238，取 **3,720鱼币/件、各限1**（成本$178.56）。若只按组件$40估值定到约840鱼币，那是比P2店标尺便宜约77.4%的**另一份降价提案**，不能叫“照抄P2店价”。本页三方案先按严格同档3,720比较，未擅自降价。\n\n'
 b+='### X3的$99.99主城包，具体是哪一个\n\n'
 b+=f"近期对应SKU是 **19400「万圣主城皮肤」**：Pack19400 → Reward15921900 → Item81001「南瓜灯岬（永久）」；还含50,000钻、万能传奇信物30、VIP道具2022×500，是捆绑包，不是纯皮售价。2026-10-16～11-07全服 **{city['buyers']}个买家、{city['orders']}单、${city['revenue']:,.2f}**，占同窗全部有效付费玩家{city['payers']:,}人的 **{city['buyers']/city['payers']:.2%}**。同窗成熟服1000～1870为11/593＝1.85%；两个服段不能混着比。\n\n"
 b+='其他明确的$99.99旧主城SKU：210617金字塔之城、210921夏日柔情海湾。本轮刷新04-08～11-09的月订单：前者108单/$10,798.92，后者50单/$4,999.50，属于多月长尾，不能当一个7日活动能卖的量。旧主城报告“直购有稳定长尾”与用户说“这一期卖得少”并不冲突：61单不等于0，但也没有形成大范围渗透。\n\n'
 b+='### 外显价格阶梯：实际渗透，不拿不同商品当降价实验\n\n'
 rows=[]
 r19=next(x for x in d['warehouse']['x3_19_window']['data'] if x['p']=='19.99首7日')
 rows.append(['$19.99','19264 斯特拉皮肤礼包','09-19～25，首7日',r19['buyers'],r19['payers'],f"{r19['buyers']/r19['payers']:.2%}",'受英雄星级触发条件限制'])
 for price,sku,name in [('$49.99','19244','月影华裳本体'),('$49.99','19245','月影后续信物①'),('$49.99','19246','月影后续信物②'),('$99.99','19242','赛米拉直售')]:
  x=find('周年全期',sku);rows.append([price,sku+' '+name,'09-04～10-05，32日',x['buyers'],x['payers'],f"{x['buyers']/x['payers']:.2%}",'各SKU去重，不把三个SKU买家相加'])
 rows.append(['$99.99','19400 万圣主城','10-16～11-07，23日',city['buyers'],city['payers'],f"{city['buyers']/city['payers']:.2%}",'含钻/信物/VIP捆绑'])
 b+=table(['标价','商品','窗口','买家','同窗付费分母','实际渗透','边界'],rows)
 b+='分母统一是各行窗口×全服的全部有效付费玩家，不是礼包曝光人数，因此是渗透率，不是可见后的购买转化率。收入均 `pay_status=1 AND actual_charge>0` 后 `sum(pay_price)`；不汇总本地货币actual_charge。\n\n'
 b+='指定memory的历史结论仍保留在自己的口径下：09-04～22的96服节日付费盘子，$49.99月影197/3,236＝6.09%，$99.99赛米拉39/3,236＝1.21%；大R约27%对7.1%、超R约52%对22%。这是中期96服节日付费分母；上表是刷新全服全游戏付费分母，不能拿两表的率直接算涨跌。价格、皮肤内容、新旧款、入口、窗口都不相同，不能由此拟合“降到19.99销量必翻几倍”。\n\n'
 b+='### 三个可选方案：预期数量与代价\n\n'
 e19=f['price_19']['expected_units'];e49=f['price_49']['expected_units'];shop=f['shop']['expected_units_by_component']
 b+=table(['方案','怎么投／标价','预计数量（有条件情景）','风险与取舍'],[['1 鱼币店','15175刺豚护卫、15176蝠鲼风筝，各3,720币，限1；不同时直卖','若本期有1,000名实际兑换玩家，照P2观察率约'+f'{shop[0]:.1f}／{shop[1]:.1f}'+'件，合约19.5件；额外钓鱼收入未验证','不需要当场现金成交、能消耗币；但高价会挤占材料兑换，免费一般一期不可达，不能宣传只靠在线就能拿'],['2 仅排行榜（推荐）','总榜Top1额外两件各1；日/总原定基础、高级、底效不变','现金销量0；每跨服组每期最多1名获奖，人均2件，发量2×实际跨服组数','保留稀缺性、不必编现金单价；只照顾头部，能否拉高竞价收入未验证'],['3 低价直购','单件$19.99优先试价；$49.99仅备选，各账号每件限1；与方案1/2互斥',f"以2026-11-03～09全服{f['reference_payers']:,}有效付费盘子作预算基数，每个SKU：$19.99约{e19[0]}–{e19[1]}件（${e19[0]*19.99:.0f}–{e19[1]*19.99:.0f}）；$49.99约{e49[0]}–{e49[1]}件（${e49[0]*49.99:.0f}–{e49[1]*49.99:.0f}）",'这只是未验证销量情景，真实可为0；组件不是完整皮，缺船体/缺另一部位会弱化购买理由；同时多渠道会形成比价']])
 b+='**数量怎么来的：**商店用24/3,390、42/3,390乘1,000，这是每件数量代理，不是新增现金收入，未来X3实际兑换人数尚未知道。现金方案以SKU19264首7日2026-09-19～25全服15/3,679＝0.408%为参照；19.99组件暂按该率的0.5～1倍，49.99暂按0.25～0.5倍，再乘2026-11-03～09全服有效付费3,240人。两个折减系数是**方案假设、未验证**，不是测得的价格弹性；3,240也不是钓鱼未来曝光预测。两件SKU的件数可加，买家会重叠不能相加。没有把标尺兑换成本乘件数冒充流水。\n\n'
 free=d['free_affordability_reference']
 b+=f"**‘靠时长积累’有一个现实限制：**前轮统一币价待审投放模型免费均值只有{free['free_coin']:.2f}币/期，原始50/50基线也约{free['old_raw_free_coin']:.2f}币，都远低于3,720；这些是旧BP/50批参数下的证据，不能冒充新BP＋自动联算结果。且目前鱼币期末回收成冒险阅历，不能默认跨期攒。免费鱼饵也是有限量，不是无限在线刷。若目标是免费单期兑换组件，方案1还需另定大幅降价/免费供给/跨期保留之一，不能直接写已满足。\n\n"
 b+='**推荐理由：**本期高级船体只在总榜Top20，基础船体在日Top10，两件部位的直接可用人群也受船体投放限制；现有数据不足以证明一块组件值得$49.99，严格抄P2店又会变成高价档。先把两件合在总榜Top1作为完整套装目标，发量可控，既不承诺大众销量，也不因为一次低价试卖给所有后续组件立价。若业务目标改为拉宽而非榜首深度，再选方案3的19.99单件做一期统一试卖，用真实可见人数、船体拥有者购买率、套装完成率回验，不能拿主城99的低渗透直接当组件19的需求证明。\n\n'
 b+='英雄至尊组件（如凌霜高级皮/头像框/头衔）与鲸鱼船部位不是同一种货，旧“整套机会成本$500–600”不能拆成三个单件售价。本页不改变两件X3组件的官方估值为空这一事实，也不填0或伪造绝对ROI。\n\n'
 b+='### 需要用户选择与接手范围\n\n'
 b+='推荐方案2仅为提案，**现榜奖仍未加入组件**；若采用，原总榜1–20槽要拆为1和2–20，榜首Reward加15175/15176各1，额外Slot重新在dev/df/qa查重；当前Reward82062803仍只是候选未占号。方案1需两个新兑换位，方案3需新Pack/Reward，选定后查号。无新增整款美术，复用两件鲸鱼部位；不直接发合体Skin36，仍由现有五部位集齐链解锁。\n\n'
 b+='来源：①指定外显价位memory、主城投放对比README、周年皮肤线拆分；②P2官方2116商店/价本及X3 Pack→Reward→Item@df11 f32baeb0；③本轮Datain SQL与原始结果，均在“组件定价_2048/sql”和同名JSON。P2期配置版本未冻结，但历史唯一扣币配对支持5000/56/28单价；销量为实际流水，口径与边界见同目录“口径统一.md／组件定价模型.json”。\n\n'
 start=b.index('### P2到底');options=b.index('### 三个可选');end=b.index('### 需要用户选择')
 return b[:start]+b[options:end]+b[start:options]+b[end:]
CHOICE_CSS='''/*COMPONENT_CHOICES*/
.component-choice-table{min-width:0!important;width:100%;table-layout:fixed}.component-choice-table td,.component-choice-table th{white-space:normal;overflow-wrap:anywhere}
@media(max-width:700px){.component-choice-table,.component-choice-table tbody,.component-choice-table tr,.component-choice-table td{display:block;width:100%;box-sizing:border-box}.component-choice-table thead{display:none}.component-choice-table tr{border:1px solid #d8cbb8;margin:12px 0}.component-choice-table td{border:0;border-bottom:1px solid #e8ded0}.component-choice-table td:before{content:attr(data-label);display:block;font-weight:bold;color:#725528;margin-bottom:6px}}
'''
def fold_evidence(body):
 heading=next((x for x in body.find_all('h3') if '三个可选方案' in x.get_text()),None)
 if heading:heading['id']='component-options'
 start=next((x for x in body.find_all('h3') if 'P2到底' in x.get_text()),None)
 end=next((x for x in body.find_all('h3') if '需要用户选择' in x.get_text()),None)
 if start and end:
  detail=body.new_tag('details');detail['class']='component-evidence';summary=body.new_tag('summary');summary.string='展开P2商店、X3实际销量与价格阶梯';detail.append(summary);start.insert_before(detail)
  node=start
  while node is not None and node is not end:
   nxt=node.next_sibling;detail.append(node.extract());node=nxt
 for t in body.find_all('table'):
  heads=[x.get_text() for x in t.select('thead th')]
  if heads and heads[0]=='方案':
   t['class']=['component-choice-table']
   for row in t.select('tbody tr'):
    for i,cell in enumerate(row.find_all('td',recursive=False)):cell['data-label']=heads[i]
 return body
def main():
 d=build();b=render_section(d);(OUT/'组件定价分析.md').write_text('# 钓鱼组件：P2店价与X3销量\n\n'+b,encoding='utf8')
 from fishing_rank_2047_report import main as rank_main
 rank_main()
 s=BeautifulSoup((ROOT/'正式值_给98_20261109.html').read_text('utf8'),'html.parser');body=BeautifulSoup(markdown.markdown('# 钓鱼组件：P2店价与X3销量\n\n'+b,extensions=['tables']),'html.parser')
 for t in body.find_all('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 fold_evidence(body)
 css=s.style.string;html='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼组件｜商店、榜奖、直购三选</title><style>'+css+'main{max-width:1440px;margin:auto;padding:24px}article{overflow:visible}table{min-width:720px}</style><main><article>'+str(body)+'</article></main><script id="component-model" type="application/json">'+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'</script></html>';p=OUT/'组件定价_单文件.html';p.write_text(html,encoding='utf8');meta={'html_sha256':sha(p),'model_sha256':sha(OUT/'组件定价模型.json'),'md_sha256':sha(OUT/'组件定价分析.md'),'main_sha256':sha(ROOT/'正式值_给98_20261109.html'),'rank_sha256':sha(ROOT/'收口_20261109/排行榜_P2投放_2047/排行榜_单文件.html')};(OUT/'生成记录.json').write_text(json.dumps(meta,indent=2),encoding='utf8');print(json.dumps(meta))
if __name__=='__main__':main()

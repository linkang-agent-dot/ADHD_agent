"""BP report layer: new isolated proposal, existing baseline tabs remain labeled."""
from pathlib import Path
import json,hashlib,markdown
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/BP_大富翁对齐_2038'
def table(head,rows):return '| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n\n'
def report(d):
 rails=d['rails'];cases=d['cases'];names={**d['source_names'],'9201070':'鱼饵'}
 fmt=lambda x:'＋'.join(names.get(k,'道具'+k)+'×'+str(v) for k,v in x.items()) or '—'
 labels=['不买BP','高级','至尊','双轨都买']
 b='## BP：参考大富翁高级＋至尊双付费轨（20:38提案）\n\n'
 b+='**从单档改为两档独立付费：高级$9.99、至尊$19.99，全部购买合计$29.98；免费轨＋两条付费轨，共20级。**至尊不包含高级，至尊让“领取时还没领的免费奖励”翻倍；已领的免费奖不会追溯补一份。建议钓鱼每实际消耗1鱼饵给200分，Lv20累计36000分＝180饵，×10一批初期约升1级；不是一批只计1次，也不再叠旧日常经验。\n\n'
 b+='本页是独立候选。**罗盘$1只是旧报告面值情景**，因此51／89／326鱼饵和ROI还不是最终等价结论。经验200分/饵亦为本次节奏建议，用户尚未确认。现有单档275饵BP、免费50饵以及此前65鱼币提案，都不能在新BP上再加一次。配置和代码未改。\n\n'
 b+='### 1. 最近一期大富翁BP到底怎么配\n\n'
 b+=table(['项目','大富翁源','钓鱼旧值→本次建议'],[
 ['配置链','黑五P1 AO102268 Type22 → BP2278 → RewardGroup176；源Pack130116/130117','原AO10072107 Type22 → BP9203/Group9204，继续沿Type22，不发明新活动类型'],
 ['档数／价格','Pack130116高级$9.99、130117至尊$19.99；分别解锁，双购$29.98','原4903085单档$9.99 → 两包候选4903130/31；Price107/111，双购非一次扣$19.99'],
 ['经验来源','集结击杀Lv1～6海兽各100/150/200/250/300/400分；每采集1分钟1分；每次情报100分，来自ActvScoreTask501～506/601/602','改仅消费鱼饵；TaskType440、Parameter1=9201070、Score200；源通用任务不抄进钓鱼'],
 ['等级／门槛','20级；Count前15级2000、后5级1500，字段是“升至下一级增量”；ACCUMULATE的Lv1为0分、Lv20需36000分','沿20级门槛结构；ScoreMode0，Lv1即有奖，后续每10饵左右1级，末段7.5饵左右1级'],
 ['免费与至尊','免费轨正常领1份；至尊生效后领免费得2份，至尊自身奖励另领','同规则复制，必须先买后领才有翻倍；模拟均期初买BP，不虚构已领奖追补'],
 ['旧钓鱼经验','原每日非钓鱼290分＋消费1/5/10/20饵日任务10/50/100/200分，用9201125经验道具进账','新方案取消这些经验进BP，只保留原每日2饵等非XP奖励；旧Items.cs经验桥/存档迁移要隔离，不能继续给新轨加分'],
 ['到期／补领／买级','源BuyLv1、存在钻石买级；付费轨独立已领位及退款位','候选沿源展示/补领结构；测算不花钻买级、不计公会礼物价值。老活动已购权益不可热改覆盖，应按期次/版本迁移']])
 b+='万圣四期基础奖励同构，最新黑五P1逐级复用，仅至尊Lv1表情不同；已逐行核对经验与非外显奖励一致。本页逐级采用黑五P1的“搞定（表情）”15490作来源对照；它不是已确认的钓鱼主题外显，替换需独立确认，美元价未核，不填0。Pack原显示名残留周年及Tag2000%/2350%不是数值证据，钓鱼标题要重写，折扣文案不能机械照抄。\n\n'
 b+='### 2. 三条轨完整内容与价格对照\n\n'
 b+=table(['轨','独立售价','大富翁满级内容','钓鱼满级内容（情景）'],[[{'FreeReward':'免费','AdvanceReward':'高级','SuperReward':'至尊'}[k],{'FreeReward':'$0','AdvanceReward':'$9.99','SuperReward':'$19.99'}[k],fmt(x['source_total']),fmt({**{i:n for i,n in x['source_total'].items() if i!='1057'},'9201070':x['bait_total']})] for k,x in rails.items()])
 b+='数量换算只替罗盘，其他养成物及数量原样保留：基础表4最高竿稳态每饵$0.39238944，历史罗盘面值暂取V=$1。各轨逐级采用“累计罗盘面值÷单饵EV后四舍五入，减去前级累计”的整数法，故免费20罗盘→51饵、高级35→89饵、至尊128→326饵，不对每行独立取整而放大尾差。至尊提前购买时，免费总102饵＋至尊326饵；两付费轨全买为免费102＋高级89＋至尊326＝517饵，不能把免费翻倍两次。\n\n'
 b+='**价值统一来源：**鱼币仍1币=$0.048；鱼饵EV只引用基础表4；养成物沿同一份`官方完整道具价值摘录.json`，下表逐项列明。1057官方空值，$1只旧报告情景，13017～20是含足额钻/VIP混合包，不能据此核定净单价。外显15490未知，单列而不当0。\n\n'
 b+=table(['道具','ID','单价USD／取值状态'],[[names.get(k,k),k,'未核，V只作情景' if k=='1057' else '未核，不能按0' if not isinstance(d['valuation'].get(k,{}).get('gems'),(int,float)) else f"${d['valuation'][k]['gems']/500:.8f}"] for k in sorted(set().union(*(r['source_total'] for r in rails.values())),key=int)])
 b+='### 3. 同口径ROI：只算购买新增的价值\n\n'
 b+='令V为罗盘美元面值、E为“搞定”外显价值。高级增量价值＝89.6＋35V；至尊若先买后领免费，增量＝50.8666656＋148V＋E（自身128罗盘＋额外一份免费20罗盘及免费其他物）；两轨增量＝140.4666656＋183V＋E。免费本来就有的那一份不再放进付费增量。此处“下限”仅指排除未知E后的已知部分，V本身仍是情景，并非严格资产保值下限。\n\n'
 b+=table(['买法','新增花费','大富翁增量ROI，V=$1且E未估','钓鱼增量ROI：免费竿／最高竿（稳态已知部分）','新增鱼饵，含至尊额外一份免费'],[[labels[s['mask']],f"${s['price']:.2f}",f"{s['source_roi_at_V1_lower_bound']:.4f}×"+('＋E/售价' if s['unknown_items'] else ''),f"{s['fishing_roi_by_rod_lower_bound']['免费竿']:.4f}×／{s['fishing_roi_by_rod_lower_bound']['跳过动画竿']:.4f}×",s['bait_increment']] for s in d['schemes'][1:]])
 b+='免费轨没有投入分母，不写无限ROI。以上是满级、基础表4稳态、V=$1的设计对照，不是新50/50路径或整活动现金返还率；实际玩家只拿已到等级奖励。只比较最高竿时，情景误差小于0.1%，免费竿明显较低；统一发币若改1%，这一鱼饵估值要重算，不能乘现价继续宣称仍等价。\n\n'
 b+='### 4. 逐级：源经验、鱼饵门槛与三轨奖励一行对一行\n\n'
 b+=table(['等级','源累计积分／本级到下级','钓鱼累计消耗饵（200分/饵）','免费：源→钓鱼','高级：源→钓鱼','至尊：源→钓鱼'],[[x['Level'],str(x['cumulative_xp'])+'／'+x['Count'],x['fish_required']]+[fmt(rails[k]['source_by_level'][i])+' → '+fmt(rails[k]['fishing_by_level'][i]) for k in rails] for i,x in enumerate(d['levels'])])
 # Per-level ROI allows reviewers to inspect progression, not just the end total.
 acc={k:{'known':0.,'compass':0,'bait':0,'unknown':False} for k in rails};roi_rows=[]
 for i,x in enumerate(d['levels']):
  for k,r in rails.items():
   for item,num in r['source_by_level'][i].items():
    if item=='1057':acc[k]['compass']+=num
    elif isinstance(d['valuation'].get(item,{}).get('gems'),(int,float)):acc[k]['known']+=d['valuation'][item]['gems']*num/500
    else:acc[k]['unknown']=True
   acc[k]['bait']+=r['bait_by_level'][i]
  ar=acc['AdvanceReward'];sr=acc['SuperReward'];fr=acc['FreeReward'];v=d['bait_ev_usd']['跳过动画竿']
  roi_rows.append([i+1,f"{(ar['known']+ar['compass'])/9.99:.4f}× → {(ar['known']+ar['bait']*v)/9.99:.4f}×",f"{(sr['known']+fr['known']+sr['compass']+fr['compass'])/19.99:.4f}× → {(sr['known']+fr['known']+(sr['bait']+fr['bait'])*v)/19.99:.4f}× ＋外显未估"])
 b+='<details><summary>展开每级累计付费增量ROI：源V=$1→钓鱼最高竿稳态，非整体ROI</summary>'+markdown.markdown(table(['已到等级','高级累计增量ROI','至尊累计增量ROI（含额外免费）'],roi_rows),extensions=['tables'])+'</details>\n\n'
 b+='### 5. 免费／小额／中额一期到几级\n\n'
 b+='试算100分/饵时，免费平均'+f"{d['gate100_control']['cases']['free']['level']:.2f}"+'级、小额BP＋低竿'+f"{d['gate100_control']['cases']['small_advance']['level']:.2f}"+'级，反馈过疏；所以建议改200分/饵，前段每10条约1级，满级180条。这里“200”是为钓鱼重定的节奏提案，不冒称大富翁配置里的分数。\n\n'
 keys=['free','small_advance','medium_none','medium_advance','medium_super','medium_both'];cl=['免费','小额：高级BP＋低竿','中额：不买BP','中额：高级','中额：至尊','中额：两轨']
 b+=table(['路径／预算上限','实际实付','一期钓鱼条数','平均BP等级／满级率','实际付费轨已领鱼饵（不含免费）','50/50原始鱼币'],[[label+f"／${cases[k]['cap']:.2f}",f"${cases[k]['cash']:.2f}",f"{cases[k]['fish']:.2f}",f"{cases[k]['level']:.2f}／{cases[k]['full_rate']:.1%}",f"{cases[k]['bp_paid_bait']:.2f}",f"{cases[k]['coin']:.2f}"] for k,label in zip(keys,cl)])
 b+=table(['天','免费平均等级','小额高级平均等级','中额两轨平均等级'],[[day+1]+[f"{cases[k]['daily_level'][day]:.2f}" for k in ['free','small_advance','medium_both']] for day in range(7)])
 b+='免费平均只有5.71级、满级率0；小额约99.4%能满级，存在明显付费推进差。免费“轨道满级51饵”不代表每个免费玩家实际都能领51饵。若希望免费也稳定满级，需要另审经验或免费供饵，不能把达到满级的结果假定给免费路径。\n\n'
 b+='### 6. 最优路线重新比较四种BP买法\n\n'
 b+=d['simulation_scope']+'。先用80个购买/鱼竿/批次/辅助策略×四种BP买法×64人筛选，每种买法胜者用新种子1024人复核；这是枚举范围的兑换币候选最优，不是全局证明，也不是材料总价值最优。\n\n'
 b+=table(['BP买法','实际总实付','钓鱼条数','原始50/50鱼币','鱼币／美元','BP等级'],[[labels[i],f"${cases['best_'+str(i)]['cash']:.2f}",f"{cases['best_'+str(i)]['fish']:.2f}",f"{cases['best_'+str(i)]['coin']:.2f}",f"{cases['best_'+str(i)]['coin']/cases['best_'+str(i)]['cash']:.3f}",f"{cases['best_'+str(i)]['level']:.0f}"] for i in range(4)])
 b+='本轮枚举胜者买两轨BP，共$29.98；再买$49.99全购竿、$2.99旧罐、Lv1～5成就包，以及$4.99补给3次＋$9.99补给1次，合计$174.87，约1643.66条／11989.99原始币。采用单条手动、辅助优先补缺等目标策略，BP按等级给饵再继续钓。相比不买BP胜者约多252.58原始币；一般路线也分别列了不买、高级、至尊、两轨，未把BP排除在比较外。\n\n'
 b+='离线总账把同时购买两轨合在原目录BP槽记录$29.98，实际落地是两个新Pack各一次，不能把模型槽名4903085读成旧单档已支持双轨。上述币量未经过1%转换、65免费线币或39档累充；不更新此前商店首达美元页，也不宣称新BP仍与福箱投放同美元对齐。须在BP奖励与统一发币方案确认后，把两个新SKU加入白名单、重新求最优与一般路径。\n\n'
 b+='### 7. 新增／修改清单与三分支查重\n\n'
 b+=table(['表／模块','修改建议','约束'],[
 ['ActvOnline10072107','Content9203→新BP9230；保留Type22、同主活动窗口，更新双轨文案与现成钓鱼图','在新一期切换，不热改已付款玩家的旧轨；BaseActvID/存档迁移/到期补领由43核'],
 ['BattlePassScore9230','Pack4903130|4903131、RewardGroup9230、TaskID9300、ScoreMode0、BuyLv沿源','独立高级/至尊标记；旧DIRECT与9201125经验桥不叠加'],
 ['BattlePassScoreReward','20行923001～923020、Group9230，Level1～20；Count2000×15＋1500×5，UpgradePrice同源','原生ID=Group×100+Level；ACCUMULATE首级0分，不把Count误作累计阈值再累加'],
 ['ActvScoreTask9300','TaskType440、Parameter1=9201070、Score200','TaskID必须<10000，运行时contentID×10000+taskID编码；按成功实际消耗数量计，不按按钮点击/预览次数'],
 ['Pack4903130/31','Price107/111，PackType18、BuyCount1，其他通行证规则沿源','不另加29.98售价档；公会礼物若沿源203/204需43核，不计入本页玩家ROI'],
 ['Reward','三轨60组82062700～759；行ID41009700～799空段候选，按实际奖励项数分配','同养成物同数量；1057→9201070按逐级表；搞定15490只作源外显对照、替换需确认；不用共享源组'],
 ['每日任务与XP桥','任务3430007～16仅去BP经验9201125，保留2饵等其他奖；新旧桥按BP配置/版本隔离','避免Task440与XP道具双记；不能改共享Reward伤其他期。旧表数据、退款各轨已领位不可清空'],
 ['Text／资源／验收','正常分配高级/至尊、免费翻倍、消耗积分说明的Text键；沿现役钓鱼BP图/UI多轨模板','Text键未占号；43实机验证购买任一/两轨、先领后买不追补、跨日/断线、退款只清本轨、辅助/批量消耗、期末补领。此稿不代表已测试']])
 b+=table(['候选域','号段','查重结果'],[[x['table']+'.'+x['column'],str(x['values'][0])+('～'+str(x['values'][-1]) if len(x['values'])>1 else ''),'dev / dev_festival / dev_festival_11 / qa均空闲，未预留'] for x in d['candidate_ids']]+[['BattlePassScoreReward.ID','923001～923020','四分支单独检查20个原生编码行号，空闲']])
 b+='四个分支、七个键域共28项检查；dev/df/qa均覆盖，另加df11。只查空闲不占号，43落表前再查。快照：\n\n'+''.join(f'- `{k}`：`{v}`\n' for k,v in d['branches'].items())+'\n'
 b+='方案、逐级表、玩家总账和候选号本轮已完成。未改TSV、游戏代码、UI资源、导表或部署；旧币价不复活，基础表和此前发币模型均冻结。用户确认付费结构、200分节奏、外显及估值情景后，再由linkang-43统一BP、新罐、拼图与每日礼包联算并落入MR。\n'
 return b
def integrate():
 if not (OUT/'BP模型.json').exists():return
 d=json.loads((OUT/'BP模型.json').read_text(encoding='utf-8'));md=report(d);p=ROOT/'正式值_给98_20261109.html';s=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
 for key in ['tab-bp','panel-bp']:
  if s.select_one('#'+key):s.select_one('#'+key).decompose()
 tab=s.new_tag('button',attrs={'id':'tab-bp','role':'tab','aria-controls':'panel-bp'});tab.string='BP双档（提案）';s.select_one('#tab-piggy').insert_before(tab)
 body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in body.find_all('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 body_html=str(body);panel=s.new_tag('article',attrs={'id':'panel-bp','role':'tabpanel','aria-labelledby':'tab-bp'});panel.append(body);s.select_one('#panel-piggy').insert_before(panel)
 data=s.select_one('#fishing-emission-budget-combined');v=json.loads(data.string);v['bp_proposal']=d;data.string=json.dumps(v,ensure_ascii=False).replace('</',r'<\/');s.style.string+='\n#panel-bp table{min-width:1100px}\n'
 p.write_text(str(s),encoding='utf-8');(OUT/'BP方案.md').write_text(md,encoding='utf-8');solo='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼BP｜大富翁双档候选</title><style>'+s.style.string+'main{max-width:1440px;margin:auto;padding:24px}article{overflow:visible}article table{min-width:1100px}</style><main><article>'+body_html+'</article></main><script id="fishing-bp-model" type="application/json">'+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'</script></html>'
 sp=OUT/'钓鱼BP_单文件.html';sp.write_text(solo,encoding='utf-8');m=ROOT/'正式值_给98_20261109.md';txt=m.read_text(encoding='utf-8');mark='# 附：18:46基线（不含上方新投放参数）';assert mark in txt;m.write_text(txt.replace(mark,md+'\n\n'+mark,1),encoding='utf-8');meta={'html_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'standalone_sha256':hashlib.sha256(sp.read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'BP模型.json').read_bytes()).hexdigest()};(OUT/'生成记录.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')

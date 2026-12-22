"""Render candidate evidence from saved Datain results, no game-source writes."""
from pathlib import Path
import datetime,hashlib,json
R=Path(__file__).resolve().parents[1];O=R/'养成宝箱投放实证_2131'
def load(n):return json.loads((O/n).read_text(encoding='utf-8'))
def rows(n):
 j=load(n+'.json');assert j['ok'] and j['result']['row_count']<j['limit'];return j['result']['data']
balance={x['asset_id']:x for x in rows('balance')};assert balance['Item_19003']['quantity']>0
tot=rows('candidate_totals');recent=rows('recent');latest=rows('latest_wine_wonder');src=load('来源链_配置与代码.json')
old=json.loads((R/'养成宝箱候选_2130/候选内容_估值_约束_证据.json').read_text(encoding='utf-8'));cs={x['item_id']:x for x in old['candidates']}
def one(i,reason,ct='1'):return next(x for x in tot if x['asset_id']=='Item_'+i and x['reason_id']==reason and x['change_type']==ct)
qualified=[]
for iid,reason,event,mode in [('9201004','wine_cup_reward','万圣·船长的酒窖（猜酒杯，AO109301）','逐关通关奖励'),('4302','mail_wonder_booty','奇迹印章·战利品分配（WonderTitleBooty）','战利品经邮件领取')]:
 a=one(iid,reason);b=balance['Item_'+iid];u=one(iid,'use_item','2');v=cs[iid]['unit_gems_same_v1_ledger'];assert a['users']>0 and b['holders']>0 and u['quantity']>0
 qualified.append({'item_id':iid,'name':cs[iid]['name'],'event':event,'mode':mode,'unit_gems':v,'grant_window':'2026-10-16至2026-11-05','grant':a,'balance':b,'use':u,'same_v1_max_option_gem_exposure':a['quantity']*v,'contents':cs[iid]['contents'],'icon':cs[iid]['existing_icon']})
gt={'created_at':datetime.datetime.now().astimezone().isoformat(),'qualified_box_candidates':qualified,'bag_appendix':{'status':'确有活动投放和持有，但名称是材料袋，未做实机外观核验，不充作第三款宝箱；具体大富翁期号未核','item_id':'165905','unit_gems':300,'grant':one('165905','activity_voyage_reward'),'use':one('165905','use_item','2'),'balance':balance['Item_165905']},'latest_grant_rows':latest,'config_ref':src['ref'],'source_hashes':{n:hashlib.sha256((O/n).read_bytes()).hexdigest() for n in ['recent.json','balance.json','candidate_totals.json','latest_wine_wonder.json','来源链_配置与代码.json','权限与游戏.json','指标参考检索.json']},'live_official_valuation_refreshed':False,'config_modified':False,'qualification':'actual positive activity grants + current active-user balance + use events; static existence alone is insufficient'}
(O/'投放实证_ground_truth.json').write_text(json.dumps(gt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
fmt=lambda x:f'{x:,.0f}'
table='\n'.join(f"|{c['name']}（{c['item_id']}）|{c['event']}；{c['mode']}|{c['grant']['last_at']}|{fmt(c['grant']['quantity'])}件／{fmt(c['grant']['users'])}人／{c['grant']['servers']}服|{fmt(c['balance']['quantity'])}件／{fmt(c['balance']['holders'])}人|{fmt(c['unit_gems'])}钻|" for c in qualified)
content='\n'.join(f"- **{c['name']}（{c['item_id']}）**："+'；'.join(f"{x['name']}（{x['item_id']}）×{x['quantity']}" for x in c['contents'])+'，任选一项。原图标`'+c['icon']+'`。' for c in qualified)
br=sorted(src['wonder_rewards'],key=lambda x:int(x['MinNum']),reverse=True);bn={x['ID']:x['Name'] for x in src['wonder_booty']}
wonder='\n'.join(f"|{r['RewardID']} {bn[r['RewardID']]}|养成材料自选宝箱（4302）×{r['MinNum']}|{fmt(int(r['MinNum'])*15000)}钻|" for r in br)
rewards={x['RewardID']:x for x in src['wine_rewards']};level_rows='\n'.join(f"|{x['Level']}|{x['ID']}→{x['RewardID']}|酒窖自选箱（9201004）×{rewards[x['RewardID']]['MinNum']}|{fmt(int(rewards[x['RewardID']]['MinNum'])*6400)}钻|" for x in src['wine_levels'])
last='\n'.join(f"|{x['asset_id']}|{x['partition_date']}|{x['reason_id']} / {x['reason_sub_id'] or '空'}|{x['change_count']}|{x['events']}|{x['quantity']}|{x['users']}|" for x in latest)
exposure='\n'.join(f"|{c['name']}（{c['item_id']}）|{fmt(c['unit_gems'])}钻/件|{fmt(c['grant']['quantity'])}件|{fmt(c['same_v1_max_option_gem_exposure'])}钻|" for c in qualified)
md=f'''# 已投放过的养成宝箱：老虎机候选实证（21:31补充）

用户关心：这件宝箱是否真的上线发过、最近在哪发、玩家还在用和持有多少。

**按新限制，先交两款真正宝箱候选：酒窖自选箱9201004、养成材料自选宝箱4302。两款均有实际活动获得、开箱使用和余额阳性，不再只用静态引用证明上线。** 原165905材料袋也确实活跃，但形态是“袋”，作为附录而非凑数的第三款宝箱。用户仍未选定，道具/概率/奖励数量均未改配置。

## 可交用户选择的两款

|实际物品|最近已识别投放活动／方式|最近实际获得时间（北京时间）|回溯窗实际该渠道获得|11月5日活跃玩家持有|同v1单位估值|
|---|---|---|---|---|---:|
{table}

回溯窗为2026-10-16 00:00至11-06 00:00，X3游戏1090可查全服视图，不套未来黑五服段；两投放渠道各为82服（1170～2830）、20服（1170～1930）。获得人数在渠道全窗去重；不是日人数或子档人数相加。余额为11月5日当日活跃用户快照、全X3视图口径，非这批发放者的剩余量，**不含不活跃玩家，不能声称全体库存**。未按iGame部署名单逐服重建，也没有把开发服GM事件当来源；这里的阳性为上表正常业务渠道，并非“所有视图记录均已人工判定为生产”的声明。

## 箱内到底是什么

{content}

自选是“任选一项”，不把各选项相加。4302最大项为保护液55102×1=15000钻；9201004同v1最大项为1小时通用加速11004×8=6400钻。单位值仍沿本案20261030官方价册与当前配置钻石商店的同一标尺；实时官方价表读取401，**未刷新实时报价**。这不是现金售价或回收钻。

## 最近怎么投、每次给多少

### 酒窖自选箱：万圣猜酒杯的通关奖励

- 历史KB的首期窗口：2026-10-26 08:00～10-31 07:59；AO109301、Content9201、活动名“船长的酒窖”。本次只重算宝箱实发；并未把10-30在途报告数字当期末值。
- 本轮期末实发：{fmt(qualified[0]['grant']['quantity'])}箱给{fmt(qualified[0]['grant']['users'])}人，最后一次2026-10-31 07:56:43.136；不是酒票、挂机币或阈值放大镜。每笔实际箱数出现1/2/4/6；最后一次为×2。查询有明确Item_9201004过滤，避免同reason混投其它道具。
- 当前配置追链：AO109301→ActvWineCup9201→ActvWineCupLevel.RewardID→Reward；服务端ActivityMeta.WineCup.cs:387按levelCfg.RewardID发奖。当前23个给箱关卡完整列在下方；另3个Reward组826141～826143不在这23关，不计作关卡总量。
- **历史线上配置快照未逐版本复原**：当前dev_festival引用仅解释结构；实际历史箱数以数仓为准，不把当前第98关9箱当作历史有人领过。当前23关全通理论共122箱，也不是历史人均实发。

|当前关卡|关卡行→奖励组|实际物品与当前每次给量|同v1面值|
|---:|---|---|---:|
{level_rows}

### 养成材料自选宝箱：奇迹印章战利品，经邮件领取

- 这是联盟奇观/奇迹印章的战利品分配系统，**不是福箱、也不冒称节日奖池**。本次回溯窗最新获得在11-05 21:45:12.868，reason=mail_wonder_booty，sub=17555004，给4302×1。
- 追链：WonderTitleBooty17555001～17555004→同号Reward→Item4302。Schema5/6四档的箱数为5/3/2/1；MaxNum是联盟分配名额，不是每名玩家箱数。数仓各sub的单笔箱数分别5/3/2/1，与配置吻合。
- 此渠道全窗实发680箱给367名去重玩家，最新11月5日当天6人各领1箱、共6箱。其它共用Mail1000018的4302发放890箱未归到某一节日/榜，**未计入本渠道680箱，也未用共用邮件模板强归因**。

|WonderTitleBooty／Reward组|每个获配玩家取得|同v1面值|
|---|---|---:|
{wonder}

### 最新发放日：原始数量指纹

|资产|最新发放日|reason／sub|单笔给量|事件数|实际总量|各行去重人数（不可相加）|
|---|---|---|---:|---:|---:|---:|
{last}

## 不是废道具：使用与持有

- 酒窖自选箱9201004：本窗use_item实际使用4352箱／1757人；最后使用11-05 23:08:31.792。11-05活跃快照843人持2101箱。
- 养成材料自选宝箱4302：本窗use_item实际使用1254箱／339人；最后使用11-05 20:57:54.870。11-05活跃快照246人持1197箱。
- 使用可来自更早库存；两个渠道获得量≠全部来源获得量，**不能拿680−1254求“负库存”**。余额是另一时点/活跃口径，不用它倒算全活动发放。
- 阳性对照：同一快照传奇技能书19003有23917名活跃持有者、2724559本；分区为2026-11-05，排除“空分区全零”的误判。字段、分区、权限和TRINO_HF均本轮现查。

## 单价 → 给多少 → 历史渠道面值敞口

|道具|单位面值|本窗已识别渠道实际给量|单价×数量|
|---|---:|---:|---:|
{exposure}

这是“所有自选都取最高项”的同账理论面值，**不是玩家实际选择产出、现金成本、无限可兑现价值或整活动ROI**。680箱的奇迹渠道流通较窄，不能因为“确实发过”就认为老虎机普发几千箱也安全；原主池两同1000/三同3000钻，仍不能直接换成4302×1/×3或9201004×1/×3。

## 原材料袋与其它已查物品：全部列出用途

- 英雄装备材料袋165905确实不是未上线：本窗activity_voyage_reward给1415386袋／12977人，最近11-05 23:59:50.240；use_item使用2472539袋／7871人；11-05活跃快照17717人持4090918袋。同v1仍300钻/袋。但最新“大富翁”具体期号未逐实例归因、名称为材料袋（本轮未做实机外观核验），**不充作本轮第三款正式宝箱候选**；如果用户接受材料袋表现可继续用此前数量方案讨论。
- 深海自选箱8501003实际也有dig_keys_reward和期末补发，11-05活跃快照3237人持9101箱；内容与9201004同Reward85360，不作为第三种不同养成内容凑数。
- 幸运英雄装备宝箱166006确有万圣集市101352_135208兑换7782箱／1706人（最近11-02 07:25:31.579），11-05活跃快照959人持11183箱；但之后仍有常驻/BP通用来源，最新来源的具体活动号未核，本轮不冒充“最近一次活动已完整归因”。与166002～166005一同保留在原始探查中，不作为本轮两款正式选择。没有把这些未用行从证据删除。

## 后续选择与配置边界

两款均符合“以前实际投放过”的最低事实条件，酒窖自选箱是更直接的往期节日先例。**选哪款、怎样用整数数量对齐，仍交用户。** 原1000/3000钻对应4302的1/15、1/5箱，或9201004的5/32、15/32箱；不能写分数奖励。用户未选之前不新建箱、不改共享内容、不改外层概率；阶段379302/379305、兑换3791009里的技能书保持不动。

## 证据与复跑

①历史：`C:/ADHD_agent/KB/产出-数据分析/X3_万圣_猜酒杯船只技能碎片节点_20261030/README.md`及q_levels.py（仅用窗口与reason方法，期末数字本轮重查）；余额法参考黑五回收敞口目录q_bal.py。②配置/代码：[来源链JSON](来源链_配置与代码.json)，ref=`{src['ref']}`，当前链与历史实际的边界见上。③Datain：[recent.json](recent.json)、[candidate_totals.json](candidate_totals.json)、[latest_wine_wonder.json](latest_wine_wonder.json)、[balance.json](balance.json)，各含查询日期、SQL、行数与原始结果；[汇总唯一数源](投放实证_ground_truth.json)。

复跑先`../tools/query_growth_chest_history.py --prepare`，再`--job <名> --sql-file <本目录同名.sql>`，取数后跑`../tools/trace_growth_chest_live_sources.py`及`../tools/render_growth_chest_live_report.py`。工作区仍clean，游戏配置/代码没有修改；GUI、合并、部署不在本轮完成声明内。
'''
(O/'已投放养成宝箱_候选补充.md').write_text(md,encoding='utf-8')
print(json.dumps({'qualified':[(x['item_id'],x['grant']['quantity'],x['balance']['quantity']) for x in qualified],'report':str(O/'已投放养成宝箱_候选补充.md')},ensure_ascii=False))

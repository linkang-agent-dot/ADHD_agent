"""Regular Type22 task-score BP proposal, with bait as one extra task only."""
from pathlib import Path
import csv,json,subprocess,hashlib
import markdown
from bs4 import BeautifulSoup
from fishing_daily_clone_20261110 import tab
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261110/BP常规积分_1038';WT=Path(r'C:\x3p-wt-fishing-opt-20261105');REPO=r'C:\x3-project'
def table(h,rs):return '| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rs)+'\n\n'
def main():
 OUT.mkdir(parents=True,exist_ok=True);rev=subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD']).decode().strip();source={};hashes={}
 for name in ['ActvOnline__ActvOnline','ActvBattlePassScore__BattlePassScore','ActvBattlePassScore__BattlePassScoreReward','ActvScore__ActvScoreTask','Item__Item']:
  source[name],hashes[name]=tab(rev,name)
 ao=[x for x in source['ActvOnline__ActvOnline'] if x['ID'] in ['102263','102264','102265','102266']];bp=[x for x in source['ActvBattlePassScore__BattlePassScore'] if x['ID'] in {y['ContentID'] for y in ao}];taskids=bp[0]['TaskID'].split('|');tasks=[x for x in source['ActvScore__ActvScoreTask'] if x['ID'] in taskids]
 levels=sorted([x for x in source['ActvBattlePassScore__BattlePassScoreReward'] if x.get('Group')==bp[0]['RewardGroup']],key=lambda x:int(x['Level']));total=0;gates=[]
 for x in levels:gates.append({'level':int(x['Level']),'Count':int(x['Count']),'total_score':total});total+=int(x['Count'])
 assert gates[-1]['total_score']==36000 and len(gates)==20
 refs={b:subprocess.check_output(['git','-C',REPO,'rev-parse','origin/'+b]).decode().strip() for b in ['dev','dev_festival','dev_festival_11','qa']};refs['e8_HEAD']=rev;cache={};audit=[];ids=[]
 for name,col,start,count in [('ActvScore__ActvScoreTask','ID',9301,1),('Pack__Pack','ID',4903130,2),('ActvBattlePassScore__BattlePassScoreReward','Group',9230,1)]:
  sets={}
  for b,rv in refs.items():
   if (rv,name) not in cache:cache[rv,name]=tab(rv,name)[0]
   sets[b]={x.get(col) for x in cache[rv,name]}
  while any(str(k) in used for used in sets.values() for k in range(start,start+count)):start+=count
  vals=list(range(start,start+count));ids.append({'table':name,'column':col,'values':vals,'reserved':False})
  for b,rv in refs.items():audit.append({'branch':b,'commit':rv,'table':name,'column':col,'values':vals,'collision':any(str(k) in sets[b] for k in vals)})
 group=ids[-1]['values'][0];rowids=list(range(group*100+1,group*100+21))
 for b,rv in refs.items():
  used={x['ID'] for x in cache[rv,'ActvBattlePassScore__BattlePassScoreReward']};audit.append({'branch':b,'commit':rv,'table':'ActvBattlePassScore__BattlePassScoreReward','column':'ID','values':rowids,'collision':any(str(k) in used for k in rowids)})
 assert not any(x['collision'] for x in audit)
 # Illustrative seven-day activity budgets, not measured player distributions or an old fishing simulation.
 cases=[]
 for name,rallies,rq,intel,gather,bait,price in [('免费',3,3,5,180,50,0),('小额',5,4,8,360,200,14.98),('中大额',8,5,10,600,800,174.96)]:
  rs={1:100,2:150,3:200,4:250,5:300,6:400}[rq];daily=rallies*rs+intel*100+gather;score=7*daily+bait*20;level=max(x['level'] for x in gates if x['total_score']<=score);without=max(x['level'] for x in gates if x['total_score']<=7*daily)
  cases.append({'name':name,'example_spend_usd':price,'rallies_per_day':rallies,'rally_quality':rq,'intel_per_day':intel,'gather_minutes_per_day':gather,'bait_used_period':bait,'regular_daily_score':daily,'regular_period_score':daily*7,'bait_score':bait*20,'total_score':score,'level':level,'level_without_bait_task':without,'daily_levels':[max(x['level'] for x in gates if x['total_score']<=daily*day+20*(bait*day//7)) for day in range(1,8)]})
 taskid=ids[0]['values'][0];packs=ids[1]['values'];newtask={'ID':taskid,'TaskDesc':'每消耗1个鱼饵','Score':20,'TaskType':440,'Parameter1':9201070};mapping=[{'table':'ActvOnline__ActvOnline','ID':10072107,'field':'ActvType / ContentID','value':'22 / 9203，保持'}, {'table':'ActvBattlePassScore__BattlePassScore','ID':9203,'field':'ScoreMode','value':0},{'table':'ActvBattlePassScore__BattlePassScore','ID':9203,'field':'TaskID','value':'|'.join(taskids+[str(taskid)])},{'table':'ActvBattlePassScore__BattlePassScore','ID':9203,'field':'Pack','value':'|'.join(map(str,packs))},{'table':'ActvBattlePassScore__BattlePassScore','ID':9203,'field':'RewardGroup / BuyLv','value':f'{group} / 1'},{'table':'ActvBattlePassScore__BattlePassScoreReward','ID':rowids,'field':'Group / Level / Count','value':f'{group} / 1..20 / 按逐级表'}]
 d={'status':'REGULAR_BP_TASK_SCORE_PROPOSAL','source_commit':rev,'source_ao':ao,'source_bp':bp,'regular_tasks':tasks,'source_hashes':hashes,'levels':gates,'bait_task':newtask,'cases':cases,'case_scope':'7日显式活跃情景，非数仓均值；消耗50/200/800为输入假设，非购买/BP奖励反馈闭环模拟；花费只标案例档、不决定积分。','mapping':mapping,'candidate_ids':ids,'id_audit':audit,'cash_prices':[9.99,19.99],'score_mode':0,'reward_scope':'本次只修改积分来源/等级结构；三轨奖励及鱼饵量沿既有待审奖表另核，不把旧200XP模拟的51/89/326转作已批准现金等价。','configuration_written':False}
 (OUT/'BP常规积分模型.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
 md='# 钓鱼BP：常规任务积分＋鱼饵额外途径（10:38）\n\n**按用户拍板，主体恢复常规Type22 BP。**高级$9.99、至尊$19.99两条独立付费线、20级；按统一BP积分升级。海兽、采集、情报全部保留，再新增每消耗1个鱼饵给20 BP积分，不用鱼饵消耗量直接判等级。下列20分/饵和三类活跃节奏是本轮建议，不冒称用户逐格指定。\n\n'
 md+='付费规则沿常规源：高级和至尊独立，双购$29.98；至尊只让领取时未领的免费奖励翻倍，不自动解锁高级，也不补发购买前已领的免费奖励。付费解锁奖励线，不替代任务积分。\n\n'
 md+='## 1. 积分从哪里来\n\n万圣AO102263～102266→BP2265～2268，八条TaskID完全相同。直接复用原任务行，不改其他BP的任务分值，不新增登录/充值积分。\n\n'
 md+=table(['Task行ID','行为','每次BP积分','TaskType / Parameter1'],[[x['ID'],x['TaskDesc'],x['Score'],x['TaskType']+' / '+x.get('Parameter1','—')] for x in tasks]+[[taskid,'每实际消耗1个鱼饵（新增）',20,'440 / 9201070']])
 md+='N＝1、X＝20；×5实际扣5饵加100分，×10加200分，自动1饵加20分。按实际扣饵数量计，不按请求次数、钓到条数、充值金额或购买饵数量计。首次图鉴返饵只是获得，使用时才加分；辅助道具不计。满级需要36000分，若完全不做常规任务，仅靠鱼饵需1800个，避免变回“180饵直接满级”的旧方案。常规来源仍可独立满级，每日约5143分持续7天即可。\n\n'
 md+='为何建议20而不是旧200：鱼饵只补充活跃积分。下面三个情景中鱼饵占总分约10%／19%／36%，不是唯一升级来源。常规任务延用源表，不额外加日上限；海兽任务按实际等级命中对应一行，不把同一只6级海兽重复累计1～6级六份积分。任务实际参与资格及离线采集结算延用常规BP。\n\n'
 md+='## 2. 各级需要多少积分\n\n万圣Group171～174 Count结构相同。ScoreMode＝0（ACCUMULATE），Lv1零分，Count是“到下一级的增量”；不能把最后一行1500再加到Lv20，也不能保留旧ScoreMode＝1。\n\n'
 md+=table(['级别','到达该级累计BP积分','该行Count（升下一级）'],[[x['level'],x['total_score'],x['Count'] if x['level']<20 else '1500（沿源尾行，满级后不再开新级）'] for x in gates])
 md+='## 3. 三类玩家一期大概到几级\n\n这是7天的**明确行为假设**，不是P2/X3数仓均值或已验证满级率。付费档沿此前例子标识；购买BP不直接加积分。同样任务/耗饵量，三类玩家及是否买轨的升级门槛完全相同。鱼饵50/200/800是一期实际消耗输入，尚未把新奖励回流、其他每日/拼图/罐合并重放。\n\n'
 md+=table(['情景／示例花费','每日海兽','每日情报／采集','7日常规分','一期耗饵→加分','合计BP积分','不含鱼饵任务→含鱼饵任务'],[[x['name']+f"／${x['example_spend_usd']:.2f}",f"{x['rallies_per_day']}只{x['rally_quality']}级",f"{x['intel_per_day']}次／{x['gather_minutes_per_day']}分钟",x['regular_period_score'],f"{x['bait_used_period']}→{x['bait_score']}",x['total_score'],f"Lv{x['level_without_bait_task']}→Lv{x['level']}"] for x in cases])
 md+='逐日表仅用于展示节奏：常规行为每天相同，耗饵按7日均匀分配，至第d天累计消耗floor(一期耗饵×d/7)；不代表礼包到货、BP返饵和真实玩家上线时间已模拟。\n\n'
 md+=table(['情景','第1～7天累计可达等级'],[[x['name'],' / '.join(map(str,x['daily_levels']))] for x in cases])
 md+='免费例子约Lv5，小额约Lv11，中大额可满20；它们反映假设的任务活跃量，不能推论“花14.98美元必到11级”。同样消费、少做常规任务会更低，活跃免费玩家也可能超过付费例子。下一步以真实任务事件分布和最终饵供给闭环替换输入，再给满级率；本稿没有制造随机模拟置信度。\n\n'
 md+='## 4. 给e8的配置映射\n\n'
 md+=table(['表','行／候选行','字段','填法'],[[x['table'],x['ID'],x['field'],x['value']] for x in mapping]+[['ActvScore__ActvScoreTask',taskid,'TaskDesc / Score / TaskType / Parameter1','每消耗1个鱼饵 / 20 / 440 / 9201070'],['Pack__Pack',f'{packs[0]} / {packs[1]}','Price / PackType','107($9.99) / 111($19.99)，两行PackType=18；分别高级/至尊'],['Item__Item',9201070,'IsCount','保持1，消耗事件才会进440'],['ActvBattlePassScore__BattlePassScoreReward',f'{rowids[0]}～{rowids[-1]}','FreeReward / AdvanceReward / SuperReward','三轨奖励引用另接既有待审奖表，不再把旧单轨当双轨']])
 md+='新增TaskID必须小于10000（任务复合键=ContentID×10000+TaskID）。任务无需新的AO类型；用现有Type22任务管理器统一累加`旧BP分＋Score×本次事件增量`。Task440 Parameter1直接是鱼饵ItemID，不填每批条数，也不需要为5/10/自动分别建任务。\n\n'
 md+='查重：dev、dev_festival、dev_festival_11、qa，再加e8 HEAD；新任务、两Pack、新RewardGroup及20等级行均查，具体commit和结果见模型id_audit（不联网刷新分支、不等于预留）。已有AO10072107/BP9203是有意修改不是撞号。最终Reward行若新增，沿奖励稿完整分配并再查重，当前没有自造未确认奖量。\n\n'
 md+='## 5. 现代码接线与避免重复计分\n\n已追链：Catch.cs扣鱼饵→StorageMeta.ReduceItem→TriggerMeta.TriggerUsedItem→ItemUsedTypeTotalCount=440；鱼饵IsCount=1。BP任务管理器读TaskID，ScoreMode=0时按任务Score×本次delta累加，等级按累计门槛解锁。不是直接`caught×200`，也不是把鱼饵库存当BP经验。\n\n'
 md+='e8需同时停掉旧经验桥：FishingGame/Items.cs对9201125自动使用加BP分的路径，以及原日常/奖励发9201125带来的BP计分。本次新增分只走常规TaskManager，不能让旧经验桥、手写耗饵加分和440各算一次。保持原钓鱼日常其他奖励，经验道具的展示/回收交e8同步清理；不改共用501～602，不影响同期开的其他BP。活动同时存在时按各自ContentID路由，不能一个活动替另一个活动覆盖progressScore。\n\n'
 md+='**本次交付只改文档，不改TSV/代码。**完成积分途径、20级门槛、三类显式情景及配置行/ID查重；真实玩家等级分布、三轨奖励ROI、全套饵反馈及实机仍待后续。旧“每饵200分且只按耗饵判断等级”的BP模型和等级/满级率已作废，不再作为当前依据。\n'
 (OUT/'BP常规积分方案.md').write_text(md,encoding='utf8')
 p=ROOT/'正式值_给98_20261109.html';s=BeautifulSoup(p.read_text('utf8'),'html.parser');panel=s.select_one('#panel-bp');assert panel is not None
 old=OUT/'历史BP面板_旧耗饵驱动.html'
 if not old.exists():old.write_text(str(panel),encoding='utf8')
 panel.clear();body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in body.select('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 content=str(body);panel.append(body);s.select_one('#tab-bp').string='BP常规任务积分（新）'
 tag=s.select_one('#bp1038-model')
 if tag:tag.decompose()
 tag=s.new_tag('script',attrs={'id':'bp1038-model','type':'application/json'});tag.string=json.dumps(d,ensure_ascii=False).replace('</',r'<\/');s.append(tag)
 for sc in s.find_all('script'):
  if sc.get('type')!='application/json' and 'show(i<0?' in sc.get_text():sc.string=sc.get_text().replace("t.id==='tab-ports0957'","t.id==='tab-bp'")
 s.title.string='钓鱼数值｜BP常规任务积分';s.select_one('header h1').string=s.title.string
 s.select('header p')[-1].string='10:38 BP：常规任务积分升级，新增每消耗1鱼饵+20积分候选；20级累计36000，高级9.99/至尊19.99。旧耗饵直接驱动方案作废；未改TSV/代码。'
 p.write_text(str(s),encoding='utf8');css='\n'.join(x.get_text() for x in s.find_all('style'));(OUT/'BP常规积分_单文件.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼常规积分BP</title><style>'+css+'</style><main><article>'+content+'</article></main></html>',encoding='utf8')
 mp=ROOT/'正式值_给98_20261109.md';snap=OUT/'更新前正式稿.md'
 if not snap.exists():snap.write_bytes(mp.read_bytes())
 mp.write_text(md+'\n\n<details><summary>此前其他模块及历史稿（旧耗饵BP已作废）</summary>\n\n'+snap.read_text('utf8')+'\n</details>\n',encoding='utf8')
 legacy=ROOT/'收口_20261109/BP_大富翁对齐_2038'
 for lp in [legacy/'README.md',legacy/'钓鱼BP_单文件.html']:
  text=lp.read_text('utf8')
  if '1038_HISTORY' not in text:
   note='10:38用户已改为常规任务积分BP；本页200分/饵、耗饵直接判等级及旧满级率作废。当前看收口_20261110/BP常规积分_1038。'
   lp.write_text(('<!--1038_HISTORY-->\n> **历史方案：'+note+'**\n\n'+text) if lp.suffix=='.md' else text.replace('<main>','<main><blockquote id="1038_HISTORY">历史方案：'+note+'</blockquote>',1),encoding='utf8')
 policy=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json';v=json.loads(policy.read_text('utf8'));v.update(bp_model='../收口_20261110/BP常规积分_1038/BP常规积分模型.json',bp_scope='常规Type22任务501～506/601/602＋新440每鱼饵20分；ScoreMode0，满级36000，旧耗饵直接驱动作废；三类等级为显式情景非实测',bp_proposal_pending=True,bp_direct_consumption_level_selected=False,renderer='tools/fishing_bp_regular_1038.py');policy.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
 print(json.dumps({'cases':[(x['name'],x['total_score'],x['level']) for x in cases],'audit':len(audit),'candidate_ids':ids,'html_sha256':hashlib.sha256(p.read_bytes()).hexdigest()},ensure_ascii=False))
if __name__=='__main__':main()

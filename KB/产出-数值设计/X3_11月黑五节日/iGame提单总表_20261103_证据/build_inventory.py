"""生成只读黑五提单盘点；不包含任何iGame写接口或Unity操作。"""
import csv, datetime, hashlib, io, json, subprocess
from pathlib import Path

ROOT = Path(__file__).parent
CASE = ROOT.parent
WT = Path(r'D:/X3Worktrees/bf-wave2-audit-20261103')
SHA = '8914a697cac980b4e65ebb2b104e90cf43f6e044'
sources = {}
def table(name):
    blob = subprocess.check_output(['git', '-C', str(WT), 'show', SHA+':gdconfig/tsv/'+name])
    sources[name] = hashlib.sha256(blob).hexdigest()
    r = list(csv.reader(io.StringIO(blob.decode('utf-8-sig')), delimiter='\t'))
    return [dict(zip(r[5], x)) for x in r[6:] if x]

all_ao = {x['ID']:x for x in table('ActvOnline__ActvOnline.tsv')}
selected = {k:v for k,v in all_ao.items() if v.get('GroupId') in ['168','173']}
selected.update({k:all_ao[k] for k in ['106111','106112']})
assert len(selected) == 39
fish_ids = ['10072106','10072107','10072108','10072109']
selected.update({k:all_ao[k] for k in fish_ids})
schedules = [x for x in table('ActvOnline__ActvGroupSchedule.tsv') if x['IsOn']=='1' and (x['MainActvID'] in selected or x['ActvID'] in selected)]
children = {}
for x in schedules:
    assert x['StartTime']=='0' and x['DurationType']=='2'
    children.setdefault(x['ActvID'], []).append(x)
assert len(schedules)==18 and len(children)==15
assert all(x.get('TimeController')=='0' for x in selected.values())
cycle1519 = next(x for x in table('TimeCycle__TimeCycle.tsv') if x['ID']=='1519')
fish_cfg = next(x for x in table('ActvFishingGameCfg__ActvFishingGameCfg.tsv') if x['ID']=='21219100')
assert fish_cfg['BaitItemID']=='9201070' and all_ao['10072106']['ExchangeActvID']=='10072108'
daily = next(x for x in table('ActvPack__ActvPack.tsv') if x['ID']=='3012')
packs = {x['ID']:x for x in table('Pack__Pack.tsv')}
reward_rows = table('Reward__Reward.tsv')
daily_rewards = {}
for pid in daily['PackList'].split('|'):
    group = packs[pid]['Content']
    items = [x for x in reward_rows if x['RewardID']==group]
    assert {x['ItemID'] for x in items} >= {'1057','8501001','9201070'}
    daily_rewards[pid] = {'reward_group':group,'items':items}
schedule_source_path = 'server/GameServer.Hotfix/ServerActivityMeta/ServerActivityBasicMeta.cs'
schedule_source = subprocess.check_output(['git','-C',str(WT),'show',SHA+':'+schedule_source_path])
(ROOT/'GroupSchedule扇出源码.cs.txt').write_bytes(schedule_source)
groups = [x for x in table('ActvOnline__ActvGroup.tsv') if x['ID'] in ['168','173']]
base = datetime.date(2026,11,13)
def dates(a,b): return f'{(base+datetime.timedelta(days=a)):%m-%d}～{(base+datetime.timedelta(days=b)):%m-%d}'
meta = {}
def add(id,jira,package,start,end,dependency,basis='原相对日+7天'):
    meta[id]={'jira':jira,'package':package,'relative':f'D{start}～D{end}' if start is not None else '未定',
              'planned_dates':dates(start,end) if start is not None else '未定','date_basis':basis,'dependency':dependency}
add('101047','3755','第1包10-28',0,6,'消耗1242，产出1243；下游珍宝集市不能反向替代福箱')
add('101357','3755配套','第1包10-28',0,6,'只消耗1243；需福箱供给，独立关闭/延长尾窗未定','P1配套推导，精确尾窗待确认')
add('102267','3770','第1包10-28',0,6,'与福箱P1配套；没有GroupSchedule绑定，需单独处理开单')
add('100652','3755配套（非3753）','第1包10-28',0,6,'产出1242；自动开103912；钥匙产出必须不晚于消费窗','P1配套推导，主累充精确窗待确认')
add('103912','3755配套（非3753）','第1包10-28',0,6,'Schedule10754随100652；不再独立提单','继承100652；计划窗同上，待确认')
add('105017','3761','第1包10-28',0,6,'产出1242；福箱必须同时可消费')
add('10071708','3763','第1包10-28',0,9,'积分/排名；余额展示1242不代表可花钥匙')
add('106911','3794','第1包10-28',0,20,'预购奖励1242失效时仅该礼包按4把→1罗盘替换；要保持航海1057出口')
add('103015','3731 P1','第1包10-28',0,6,'奖励含1242、1057；对应福箱/航海消费')
add('103016','3731 P2','第2包11-04复核',7,13,'奖励含8501001铲、9201070鱼饵、1057罗盘；挖孔/钓鱼/航海要开放')
add('108502','3758','第2包11-04',7,13,'消耗8501001；自动开101845；积分送106031')
add('106031','3768（原BP作废）','第2包11-04',7,13,'依赖108502耗铲计分与两档皮肤资源；榜门槛以当前源2400为准','原段2；现行AO注释也为11-20～26')
add('101845','3758追加拼图；未查到独立Jira','第2包11-04',7,13,'Schedule10806随108502；奖出40铲与卡111，不单独提单','继承108502')
for id in ['106111','106112']:
    add(id,'3767','第2包11-04复核（提前入库）',7,13,'两条独立阶梯礼包，GroupId空；分别接Chain907/908，不可漏掉入口')
add('105609','3765','第3包11-11复核（提前入库）',14,20,'门头展示TC1519仍11-20～26，未顺延；需先确认展示与售卖时间一致','原段3+7天；与现有展示TC冲突，未定稿')
add('106113','追加集卡册，独立Jira未查到','追加模块，批次待确认',None,None,'Chain920每日礼包+Shop163；绑定鉴赏证包2081006，避免与皮肤礼包重复入口','原排期未列该新增模块，不能自行定21天')
add('101049','3733第1次；第2次见待定表','第2包11-04',8,9,'25/500把1242晚于福箱计划结束，代币出口缺口未处理；每日UTC02/10/18各2小时')
voyage = [
    ('102815','101358','101841','100653','102268','3759 P1','3769 P1',0,4,'第1包10-28'),
    ('102816','101359','101842','100654','102269','3759 P2','3769 P2',5,9,'第2包11-04复核（提前入库）'),
    ('102817','101360','101843','100655','102277','3759 P3','3769 P3',10,14,'第2包11-04复核（提前入库）'),
    ('102818','101361','101844','100656','102276','3759 P4','3769 P4',15,20,'第3包11-11复核（提前入库）'),
]
for main,market,puzzle,recharge,bp,jira,bpjira,a,b,package in voyage:
    add(main,jira,package,a,b,'消耗1057/1058；自动开集市、拼图、罗盘累充与103911；BP需另处理开单')
    for id,dep in [(market,'巡游兑换币出口'),(puzzle,'拼图投放罗盘'),(recharge,'累充投放罗盘；非3753公会累充')]:
        add(id,jira+'配套',package,a,b,f'{dep}；随{main}自动开，不单独提单','GroupSchedule继承宿主')
    add(bp,bpjira,package,a,b,f'随{main}同窗的业务计划，但配置无自动绑定，不能漏提','原4期相对日+7天；不是自动子活动')
meta['103911']={'jira':'3759 P1～P4配套','package':'随四期，跨三包复核','relative':'D0～D4 / D5～D9 / D10～D14 / D15～D20',
    'planned_dates':'11-13～17 / 11-18～22 / 11-23～27 / 11-28～12-03','date_basis':'同一AO由四个航海宿主分别自动开，不是一张21天独立单',
    'dependency':'Schedule10793/10797/10801/10805；每期随宿主，不另开同AO常驻单'}
for id in fish_ids:
    add(id,'3749（按功能/鱼饵链对应，张力确认）','第2包11-04',7,13,
        {'10072106':'Cfg21219100消耗9201070鱼饵，使用9201077鱼币；ExchangeActvID=10072108',
         '10072107':'钓鱼战令Content9203；须随主玩法，未见GroupSchedule自动绑定',
         '10072108':'鱼币兑换Content8502；主玩法指向此AO，但不是自动开活动的配置证据',
         '10072109':'每日补给Content34304；须随主玩法，未见GroupSchedule自动绑定'}[id],
        '原3749段2+7天；独立AO与黑五P2同鱼饵链，正式本期范围/提单方式需负责人确认')
assert set(meta)==set(selected) and len(meta)==43

pages = [json.loads((ROOT/f'igame_prod_page{n}.json').read_text(encoding='utf-8')) for n in range(1,5)]
igame = [x for p in pages for x in p['response']['data']]
assert len(igame)==951 and len({x['id'] for x in igame})==951 and {str(x['gameId']) for x in igame}=={'1090'}
matches=[x for x in igame if str(x.get('activityConfigId')) in selected or any(k in ((x.get('name') or '')+' '+(x.get('remark') or '')).lower() for k in ['黑五','blackfriday','black_friday','thanksgiving'])]
assert not matches
types={'5':'累计/任务领奖','6':'积分活动/榜','7':'酒馆积分赛','13':'兑换','15':'福箱','18':'拼图','22':'通行证','28':'航海大富翁','29':'每日礼包','39':'每日充值任务','50':'许愿池','56':'拜访','63':'链式礼包/入口','84':'限时抢购','85':'挖孔','88':'预购','501':'钓鱼'}
inventory=[]
for id,a in selected.items():
    inventory.append({'ao':id,'name':a['ActvName'],'group':a.get('GroupId') or '独立','type':a['ActvType'],'type_name':types[a['ActvType']], 'content_id':a['ContentID'],
      'is_on':a['IsOn'],'time_controller':a['TimeController'],'classification':'本期钓鱼关联，待负责人确认' if id in fish_ids else '黑五主题明确',
      **meta[id], 'submit_mode':'自动子活动，不单独提' if id in children else ('钓鱼开单/联动方式待负责人确认' if id in fish_ids else '独立主单候选'),
      'schedule_ids':[x['ID'] for x in children.get(id,[])],'parents':[x['MainActvID'] for x in children.get(id,[])],
      'igame_status':'已查生产活动列表，未发现；未提交草稿未查'})
report={'at':datetime.datetime.now().astimezone().isoformat(),'source':SHA,'scope':{'group_168_173':37,'outside_blackfriday':2,'fishing_linked_pending_owner':4,'total':43,'automatic_children':15,'schedule_rows':18,'independent_blackfriday_roots':24},
 'source_sha256':sources,'groups':groups,'activities':inventory,'schedules':schedules,'cycle1519':cycle1519,'fish_cfg':fish_cfg,
 'daily_p2_fishing_link':{'activity':'103016','actv_pack':daily,'pack_rewards':daily_rewards},
 'schedule_source':{'path':schedule_source_path,'sha256':hashlib.sha256(schedule_source).hexdigest(),'limit':'CreateGroupActivityIds在Master.IsGlobal时返回；运行环境/开单类型需确认，不把静态表视为生产已扇出'},
 'igame_read':{'environment':'prod','gameId':1090,'rows':951,'pages':4,'matches':matches,'scope_limit':'只查活动列表可见记录；未提交草稿和dev未查；不等于全后台不存在'},
 'forbidden_operations_performed':[]}
(ROOT/'提单盘点_结构化.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'igame_prod_黑五匹配.json').write_text(json.dumps({'at':report['at'],'environment':'prod','gameId':1090,'method':'GET only','total':951,'pages':4,'matched_ao_ids':sorted(selected,key=int),'matched_rows':matches,'limits':report['igame_read']['scope_limit']},ensure_ascii=False,indent=2),encoding='utf-8')
byid={x['ao']:x for x in inventory}
def cell(x):return str(x).replace('|','／').replace('\n',' ')
def row(id):
    x=byid[id]
    return '|'+ '|'.join(map(cell,[id,x['name'],f"{x['type']} {x['type_name']}／{x['content_id']}",x['group'],x['package'],x['jira'],x['relative'],x['planned_dates'],x['date_basis'],x['submit_mode'],x['dependency']]))+'|'
def block(title,ids):
    lines=[f'## {title}','', '|AO|活动名|类型／Content|组|进包/复核批次|Jira X3NEW-|原相对日|顺延后业务日|日期依据／确定程度|提单方式|关键依赖/风险|', '|---|---|---|---|---|---|---|---|---|---|---|']
    return '\n'.join(lines+[row(i) for i in ids])+'\n'
root_ids=[x['ao'] for x in inventory if x['ao'] not in children and x['ao'] not in fish_ids]
assert len(root_ids)==24
text=f'''# 黑五 iGame 提单总表（2026-11-03，只读盘点）

读表目的：把该开哪些活动、按什么日期开、哪些会自动随开、哪些条件未定放在一张表里，避免漏单、重复开和卖出不能消费的代币。

**39个黑五主题明确AO（组168/173共37个，组外返场礼包2个），另纳入4个与黑五P2鱼饵链相连的独立钓鱼AO供负责人确认。** 39个中15个为自动子活动，只有24个是独立主单候选；这不是最终iGame单数，同AO可分期/分服，且尚有未定位本期AO的模块。

**生产iGame只读查询：4页共951条活动列表记录中，没有上述43个AO或黑五名称匹配的单子。** 这是“当前可见活动列表未发现”，不是“整个后台绝无单子”；未提交草稿、DEV列表均**未查**。没有新建、提交、修改、撤回或下线任何单子。

盘点源：`origin/dev_festival_11@{SHA}`，开工fetch确认；自有WT `D:/X3Worktrees/bf-wave2-audit-20261103`。本次没有改TSV，不重新导表。所有原始AO、自动绑定、源SHA和清单见[结构化证据](iGame提单总表_20261103_证据/提单盘点_结构化.json)。

## 日期和归属口径

- [原三周排期](黑五三周排期_v0.2_20261013.md)的D0原为11-06；依[10-29接管](黑五进包接管_20261029.md)改成**11-13**，D20=12-03。表中日期是包含首尾的业务日，**未确定精确时分秒、服务器范围、schema和跨服分组，不能直接作为submit payload**。
- 三段为D0～D6=11-13～19、D7～D13=11-20～26、D14～D20=11-27～12-03。进包仍按10-28／11-04／11-11，不跟着顺延；“提前入库”不代替对应包的复验或正式部署。
- 原表已经作废的3762扭蛋机、3768旧BP，以及未确认的福箱P2，不按旧排期强行建单；采用[当前接管](黑五当前开发接管_20261030.md)的后续决定。
- 原排期未列出的新增集卡册不自行定成21天；“P1配套推导”“尾窗未定”均显式标明。原表与功能对应的Jira不是实时Jira状态回读；新增模块查不到独立单号写“未查到”。
- 43个AO的TimeController均为0。**这不代表其展示条件、赠品、任务和结算没有其他时间门槛**，门头TC1519即为反例。
- 以下每个AO的“iGame现状”统一为：**已查生产活动列表，未发现匹配单号/日期；未提交草稿未查**。不把配置IsOn=1当已部署。

'''
text+=block('独立主活动／待分别规划的24个AO',root_ids)+'\n'
text+=block('自动随主活动开的15个AO：不要重复独立提单',sorted(children,key=int))+'\n'
text+='''自动绑定来自ActvGroupSchedule共18行，全部IsOn=1、StartTime=0、DurationType=2（随宿主时长）。103911被四期航海分别绑定，因此18行对应15个唯一子AO。四个航海BP不在这18行里，**不能因为名字写“随航海”就漏掉开单**。福箱珍宝集市101357、福箱BP102267也没有该自动绑定。逐行见[自动链](iGame提单总表_20261103_证据/黑五自动子活动链.json)。

自动联动还须匹配正式服代码与主活动实例类型：指定提交的[服务端扇出源码](iGame提单总表_20261103_证据/GroupSchedule扇出源码.cs.txt)在Master.IsGlobal时直接返回，正常扇出继承主活动起止，并跳过已存在的重叠子活动。本表按该配置链规划，不证明生产已加载相同代码或所有实例都满足条件；提单人须先核自动联动条件，**不能一边启用联动一边再手工重复开相同子AO**。

'''
text+=block('组外独立钓鱼配套4个AO：列入候选，张力确认正式范围与开法',fish_ids)+'\n'
text+='''黑五每日P2奖励含9201070鱼饵，FishingGameCfg21219100的BaitItemID也为9201070，故不能只按GroupId漏掉钓鱼。四个AO本身未写黑五组/主题，归属3749按功能和道具链对应，**还需张力确认本期是否就用这组**。没有发现它们的GroupSchedule自动绑定；主AO的ExchangeActvID只证明界面/配置关联，不足以声称服务端会自动开战令、兑换和任务。

## 原排期存在、但尚不能给出正式提单AO的模块

|模块／Jira|进包|原相对日／机械平移结果|当前不能直接提单的原因|
|---|---|---|---|
|3736 黑五省省卡|第1包10-28|D0～D20 → 11-13～12-03|df11未定位黑五专属AO；需负责人给本期AO/配置和进包证据，不能借周年周卡AO代填|
|3753 公会累充＋礼包第1套|第1包10-28|D0～D13 → 11-13～26|未定位本期公会累充AO；不能把100652或航海100653～656当成公会累充。私密皮仅上一款，具体皮/挂哪套仍待定|
|3753 公会累充＋礼包第2套|第1包10-28|D14～D20 → 11-27～12-03|同上；两套业务排期存在不代表两套AO已配置|
|3742 累充服务器礼包第1次|第1包10-28|D0～D2 → 11-13～15|未定位本期AO；需负责人给配置、服务器范围|
|3742 累充服务器礼包第2次|第1包10-28|原11-24～26，机械+7为12-01～03|**待拍板#10：黑五正日锚点待用户定**；不能直接采用机械平移结果|
|3735 $99.99黑五特惠|第3包11-11|原11-22～26，机械+7为11-29～12-03|**待拍板#10：黑五正日锚点待用户定**；该tip未定位本期专属AO，另窗草案不算已入库|
|3733 限时抢购第2次|功能第2包，开关待定|原11-21～22，机械+7为11-28～29|**待拍板#10：黑五正日锚点待用户定**；复用101049还是另配第二期AO/货架未确认，不能把首期8210直接当二期已定|
|3755 福箱P2＋3770 BP P2|原第3包，也曾提议挪段2|原段3，机械+7为11-27～12-03；业务未定|当前接管明确“是否做/皮肤未定”，没有已确认的第二个1242消费窗口，暂不排正式单|
|3731 每日礼包P3|第3包11-11|D14～D20 → 11-27～12-03|该tip只有P1/P2，P3由另窗起草，未定位可正式提的本期AO|
|3791 星璃老虎机、3740 多倍券|第3包11-11|段3 → 11-27～12-03（按原段计划）|!4876仍在途，不能把WIP/本地QA的活动号当df11正式配置；券也不必然有独立AO，待链路确认|
|3751 主城特效|第3包11-11|原排期“待定”|奖励/售卖位置未定，不虚构独立AO和时间窗|
|黑金皮肤直购礼包（!4801相关）|追加，批次待确认|用户旧口径“主活动前7天”，若仍沿用则11-13～19，需复核最终配置|该tip未定位正式ActvType87礼包AO；9901031/9901091/9901092等属于本地夹具，禁止当生产ID。皮肤已合不代表礼包活动已有生产配置|
|OAP网页累充（平台功能2890）|平台另管|覆盖黑五，档位/起止待定|网页积分活动不是游戏AO，不塞进iGame活动单；平台后台另核|

## 必须一起核的依赖

|关系|提单前要满足的条件|
|---|---|
|抢购101049 → 1242黑五钥匙 → 福箱101047|首期抢购11-21～22晚于福箱计划结束11-19；**消费窗不覆盖，不能放行售卖**。替换铲/罗盘或延福箱待业务选，见[钥匙核查](第2包未验项_20261103/3733配置草案/万圣8208对照_黑五3733草案.md)。本表不改奖励|
|每日P1／许愿池／钥匙累充 → 1242|投放期间福箱必须能用；1243勋章集市不接受1242，不是后备出口。回收100钻和预购4:1替换也不是背包通用兑换|
|每日P2 → 铲8501001／鱼饵9201070／罗盘1057|挖孔108502、钓鱼10072106候选及当期航海均需开着；单提礼包、不提玩法会出现道具闲置|
|挖孔108502 → 积分榜106031／拼图101845|榜与玩法同窗；拼图由Schedule10806自动开。榜结算与跨服分组另核，不能用拼图领奖代替榜结算验收|
|航海四期 → 三类自动子活动＋103911／四个BP|按5/5/5/6天衔接；103911由各宿主分别开，不另开21天常驻。BP没有自动绑定须单独处理；P4才配置最终1057/1058/1202回收，避免提前回收后续还要卖的道具|
|3765拜访门头 → 展示TC1519|活动按原段3顺延应11-27～12-03，但TC1519仍从11-20 00:00 UTC持续6d23h59m59s；**展示时间未顺延，存在新活动开时展示已结束的风险**，需另窗/业务确认修法，不是只改iGame单即可|
|所有现金包 → 本期累充白名单100652～100656|现有抢购8个现金包已接；之后新增包仍要追白名单。公会累充3753不是这五个AO的同义词|
|黑金鉴赏册106113／鉴赏证／黑金皮肤礼包|正式礼包活动AO尚未定位；不要把鉴赏册入口106113当皮肤直购礼包位，勿重复绑定自动弹窗与独立部署造成双弹|

## iGame已有单子：只读结果与边界

查询生产网关`webgw-cn.tap4fun.com`、gameId=1090，`GET /ark/activity/list?pageIndex=1..4&pageSize=300`。4页success=true、HTTP成功，列表total=951，951个不同单号，gameId全部1090。按43个相关AO和名称/备注中的黑五、blackfriday、black_friday、Thanksgiving匹配，**0条**；因此没有可列出的匹配单号、状态或现有日期。

|范围|结果|
|---|---|
|生产活动列表内43个AO|已查，未发现；不是“未查”，也不是后台全域不存在的证明|
|生产活动列表名称/备注匹配|已查，未发现|
|未提交草稿/独立申请工作台|**未查**；本次已知只读列表接口不保证涵盖这些记录|
|DEV活动单|**未查**；不与生产已提数量混算|
|服组/schema/跨服匹配|**未查/未定**，没有复制旧节日分组作为本期定稿|

证据：[第1页原始返回](iGame提单总表_20261103_证据/igame_prod_page1.json)、同目录page2/3/4、[全量筛选](iGame提单总表_20261103_证据/igame_prod_黑五匹配.json)。读取认证未改认证文件，未输出token。该时点列表无匹配符合10-26“先不提单”的背景，不能据此跳过以后正式部署回读。

## 已排除的同名/共用配置

- AO109003～109006“黑金争夺战”为常规AC战场，按开服/双周节奏，非本期黑五。不能只因“黑金”两字算进节日。
- AO150301“联盟团购”使用Thanksgiving图标，但没有黑五组/日期归属；不是3753公会累充的已确认AO。当前接管也写团购不在10-13十一月清单，故不计入39个黑五AO，待业务另定才加入。
- 常规17类夜下垂钓、周年109101/109102节日周卡、万圣AO与本地990xxxx测试夹具均不借用填空。

本轮只读配置/API并写此表，未连接Unity、未执行GM、未改运行环境。**3733实机验收仍排队待交接，GUI验收记录未通过**；本表不是录屏或部署放行证据。
'''
(CASE/'iGame提单总表_20261103.md').write_text(text,encoding='utf-8',newline='\n')
print(json.dumps({'source':SHA,'scope':report['scope'],'prod_visible_matches':len(matches),'document':str(CASE/'iGame提单总表_20261103.md'),'source_files':len(sources),'writes':'KB only'},ensure_ascii=False))

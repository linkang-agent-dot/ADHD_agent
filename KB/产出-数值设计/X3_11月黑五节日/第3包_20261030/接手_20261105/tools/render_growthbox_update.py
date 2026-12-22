"""Small reviewable MD + self-contained HTML from the actual four-table change evidence."""
from pathlib import Path
from fractions import Fraction as F
import json,csv,io,subprocess,base64,html,datetime
R=Path(__file__).resolve().parents[1];O=R/'随机养成箱与船只技能_用户调整';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
e=json.loads((O/'配置落表证据.json').read_text(encoding='utf-8'));freeze=json.loads((O/'冻结输入.json').read_text(encoding='utf-8'))
def table(name):
 p=next(p for p in subprocess.check_output(['git','-C',str(W),'ls-tree','-r','--name-only',e['base'],'--','gdconfig/tsv'],text=True).splitlines() if p.endswith('__'+name+'.tsv'));a=list(csv.reader(io.StringIO((W/p).read_text(encoding='utf-8')),delimiter='\t'));return [dict(zip(a[5],x)) for x in a[6:] if x and x[0]]
pool=[r for r in table('ActvSlotMachineReward') if r['Group']=='103791'];total=sum(int(r['Weight']) for r in pool);assert total==1000000
weights={g:sum(int(r['Weight']) for r in pool if r['RewardID']==g) for g in ['379204','379205','379206','379207']}
boat_ev=F(weights['379204']*2+weights['379205']*6,total);box_ev=F(weights['379206']+weights['379207']*2,total)
old_book_ev=F(weights['379204']+weights['379205']*3,total);assert boat_ev==old_book_ev*2
v=sum(F(str(x['outcome_USD']))*x['weight']/10000 for x in e['box_contents']);assert v==F(8,5)
delta=boat_ev-old_book_ev*2+box_ev*(v-F(8,5));assert delta==0
scenarios=[]
for spins in [100,500,1000,2500,4000]:
 boxes=spins*box_ev;outputs={str(x['item_id']):float(boxes*x['weight']/10000*x['quantity']) for x in e['box_contents']}
 scenarios.append({'spins':spins,'boat_fragments_EV':float(spins*boat_ev),'box_quantity_EV':float(boxes),'box_outputs_EV':outputs,'boat_value_USD':float(spins*boat_ev),'box_value_USD':float(boxes*v)})
baseline=json.loads((R/'福箱期望返还_2042/福箱对老虎机_期望返还测算.json').read_text(encoding='utf-8'));slot_USD=baseline['slot']['EV_gems']/500;ref_USD=baseline['box']['EV_gems']/500
gt={'at':datetime.datetime.now().astimezone().isoformat(),'frozen_tree':freeze['tree'],'parent_commit':e['base'],'boat_unit_USD':1,'boat_price_source':'用户明确：价值按1刀1个投放，不要看钻石价值；本次不反查/折算55015钻价。','main_group_weights':weights,'probabilities':{k:v/total for k,v in weights.items()},'boat_fragments_EV_per_spin':float(boat_ev),'boxes_EV_per_spin':float(box_ev),'box_EV_USD':float(v),'pool_EV_delta_USD':float(delta),'same_v1_slot_EV_USD':slot_USD,'same_v1_box_EV_USD':ref_USD,'slot_tighter_fraction':1-slot_USD/ref_USD,'scenarios':scenarios,'skin_path_invariant':'供币/币消耗/阶段门槛/主池返币和勋章均未改变；替换组和箱内都不产入场币/勋章，原采购路径仍同解。未把BP待选两案强行混入。','source_policy':'本次只差量核算改动组；其它材料沿v1原价值标尺，55015单独直接按用户美元价。共同勋章标尺的总EV不是现金回收价，也不是完整活动ROI。'}
(O/'关键数值复核.json').write_text(json.dumps(gt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
symbols=[('星璃兑换币宝箱',3791003,'原专属转轮图'),('同舟共济碎片',55015,'现有图标；两同2片／三同6片'),('星璃养成资源箱',3791005,'本次新图；两同1箱／三同2箱'),('星璃纪念勋章',3791002,'原专属转轮图'),('万能传奇信物',52003,'现有图标'),('星璃老虎机币',3791001,'原专属转轮图')]
st='\n'.join(f'|{n+1}|{name}（{iid}）|{note}|' for n,(name,iid,note) in enumerate(symbols))
ct='\n'.join(f"|{x['name']}（{x['item_id']}）×{x['quantity']}|{x['weight']/100:g}%|${x['outcome_USD']:g}|" for x in e['box_contents'])
sc='\n'.join(f"|{x['spins']}|{x['boat_fragments_EV']:.3f}|{x['box_quantity_EV']:.3f}|{x['box_outputs_EV']['19003']:.3f}|{x['box_outputs_EV']['52003']:.3f}|{x['box_outputs_EV']['55100']:.3f}／{x['box_outputs_EV']['55101']:.3f}|{x['box_outputs_EV']['1142']:.0f}|{x['box_outputs_EV']['11004']:.3f}|" for x in scenarios)
md=f'''# 星璃老虎机：同舟共济＋随机养成资源箱（配置增量 v1）

用户关心：六个图案改成什么、每次给多少、资源箱里有什么，以及是否放大整体投放。

## 已定与已落表

- 用户指定第2位为**同舟共济碎片（55015）**，并明确**$1/片**；直接使用这个美元标尺，不再查询它的钻石单价。原槽两同／三同投放盘为$2／$6，因此改成**2片／6片**。
- 第3位纯加速改成**星璃养成资源箱（3791005）**，包含加速、船只、英雄、海妖四条养成线；两同1箱、三同2箱。新宝箱图参考用户给的开箱结构，并匹配星璃深蓝＋金＋紫色月星包装。
- 改动已在WT `D:/X3Worktrees/bf-slot-df-b776-20261105` 的4张TSV：Item新增3791005；Reward修改4行、新增6行；ActvSlotMachine103791修改SymbolItems；Text新增名称/描述2个key，16语完整。没有改schema、客户端/服务端源码或共享环境；尚未提交、推送、合入、部署。

## 当前六个图案

|顺序|实际道具|图标与奖励|
|---:|---|---|
{st}

SymbolDKs保持六位，2/3/5为空串：第2位回落同舟共济原图`DK_img_cm_ship_skill_14_1`，第3位回落新Item图`DK_icon_item_bf_celeste_growthbox`。不改系统已有图标。外层结果概率、SReward四个三同、3740倍率/双倍券规则、阶段和兑换里的技能书/加速均不动。

## 随机养成资源箱：每箱随机一项

|实际物品和给量|概率|沿本v1标尺的该项价值|
|---|---:|---:|
{ct}

类别合计：加速20%、船只36%、英雄30%、海妖14%。**每箱随机其中一项，不是六项全给，也不是自选**。Reward379702内权重合计10000；单箱期望**$1.60**，与原1小时通用加速的本v1预算相同。新箱没有入场币、勋章、皮肤或循环返币；Item没有限时寿命，不按抽奖入场道具回收，活动后仍能开。该处理为本轮推荐值，若需活动结束强制回收须另定规则，不把养成资源误回收成1钻。

本箱的其它材料沿已有v1标尺；新增海妖驯养经验1142的来源为当前钻石商店Shop1000047（30钻/1000经验），只用于该新增材料的单位价格，不拿它覆盖用户给同舟共济的$1定价。未改官方价册或既有其它道具价值。

## 关键数值：单价 → 给量 → 敞口

- 同舟共济：两同概率{weights['379204']/10000:g}%×2片＋三同概率{weights['379205']/10000:g}%×6片＝**{float(boat_ev):g}片/次**，即${float(boat_ev):g}/次，与原技能书槽相同。
- 资源箱：两同概率{weights['379206']/10000:g}%×1箱＋三同概率{weights['379207']/10000:g}%×2箱＝**{float(box_ev):g}箱/次**；乘$1.60＝${float(box_ev*v):g}/次，与原纯加速槽相同。
- 两处改动**期望返还差量$0/次**。其余主池不动，沿现有共同勋章标尺单次总期望仍${slot_USD:.8f}；福箱同账${ref_USD:.8f}，老虎机比福箱紧{(1-slot_USD/ref_USD)*100:.4f}%。这是比较标尺，不是可兑换现金或全活动ROI。
- 返还的结构发生变化：同舟共济替代直接英雄技能书；箱子把纯加速拆向四条养成线。新箱方差为$²{e['box_variance_USD2']:g}，期望不变但波动增加；单箱最高为万能传奇信物×1的本v1 $10，两箱最高$20，原两小时加速为$3.20。大奖/皮肤路径不计入这两槽差量。

下表按**实际消耗次数**展示期望，不冒称各R级真实人均，不是每人保证拿到；箱内选项互斥，列的是各物品各自期望。

|消耗次数|同舟共济片数|资源箱数量|箱内技能书|箱内传奇信物|木板／金属|海妖经验|1h加速|
|---:|---:|---:|---:|---:|---:|---:|---:|
{sc}

普通皮2500次、私密皮4000次的门槛，以及所有供币货架/免费来源、主池返币/勋章都不变；本次材料组与箱内均不产入场币/勋章。因此既有取皮采购路径和最低采购的输入没有变化，不把仍待选的BP两案混入这次改动。用户已定普通皮约$500、私密皮约$800、至尊只走排行榜的目标保持原样。

## 美术与接入

主会话已查看1024母版及256图标：月星金属箱完整、无文字、人像金币未选；四类物品可读。真实透明验证已通过，256图边框透明100%。[256图标](美术/icon_item_bf_celeste_growthbox.png)／[1024母版](美术/icon_item_bf_celeste_growthbox_MASTER_1024.png)。来源任务20261106-100452-ccce，未选候选仍保存在媒体台账。

**ed负责注册新DK及界面回落读取**，本窗按既定分工不改客户端资源。配置与ed界面资源必须配套，不能单独发布；新DK尚未在本基座注册，不声称实机图已生效。旧基座的协议/活动类型整合、共享测试环境交接与GUI录屏缺口仍独立待办。

## 最短测试路径

集成环境就绪后：从老虎机103791入口确认第2/3符号、规则页和大奖记录分别显示同舟共济与新资源箱；确认两同/三同数量2/6及1/2。背包使用新箱，核六项中随机一项、批量开箱数量正常、没有返入场币或勋章；同舟共济10片可走既有船技合成，禁止用通用碎片兑换的限制保留。阶段和兑换商店原技能书/加速做一次回归。本轮未占用共享Unity、未执行GM或真实购买。

## 状态与依据

本地落表证据：[配置落表证据](配置落表证据.json)；数值差量与情景：[关键数值复核](关键数值复核.json)；冻结树`{freeze['tree']}`，父提交`{e['base']}`。官方导表、bytes核对与标准配置审查在本目录分别留回执；审查与用户看图/测数值并行，不把未核资源/运行项写成已通过。中央翻译表未写回（此前OAuth401），本地Text两key的16语已补，不碰ed的UI文案key。
'''
(O/'配置调整说明.md').write_text(md,encoding='utf-8')
# A small static report: one embedded icon plus actual tables. No external assets or scripts.
img=base64.b64encode((O/'美术/icon_item_bf_celeste_growthbox.png').read_bytes()).decode()
lines=md.splitlines();body=[];in_table=False
for line in lines:
 if line.startswith('|'):
  if set(line.replace('|','').replace('-','').replace(':','').replace(' ',''))==set():continue
  cells=[x.strip() for x in line.strip('|').split('|')]
  if not in_table:body.append('<div class="scroll"><table>');in_table=True
  body.append('<tr>'+''.join('<td>'+html.escape(x)+'</td>' for x in cells)+'</tr>');continue
 if in_table:body.append('</table></div>');in_table=False
 if line.startswith('# '):continue
 if line.startswith('## '):body.append('<h2>'+html.escape(line[3:])+'</h2>')
 elif line.strip():body.append('<p>'+html.escape(line).replace('**','')+'</p>')
if in_table:body.append('</table></div>')
page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>星璃老虎机·随机养成资源箱</title><style>body{margin:0;background:#111827;color:#e5e7eb;font:16px/1.75 system-ui,"Microsoft YaHei",sans-serif}main{max-width:1080px;margin:auto;padding:32px}header{display:flex;align-items:center;gap:24px;border-bottom:1px solid #5b4a27;padding-bottom:24px}img{width:220px;height:220px;object-fit:contain}h1{font-size:30px;color:#f6d38d}h2{font-size:23px;margin-top:38px;color:#edc67d}p{overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;white-space:normal}td{border:1px solid #374151;padding:10px 12px;min-width:75px}tr:first-child{background:#293348;font-weight:700}.scroll{overflow-x:auto}@media(max-width:600px){main{padding:18px}header{display:block}img{width:180px;height:180px}h1{font-size:25px}}</style><main><header><img alt="星璃养成资源箱" src="data:image/png;base64,'+img+'"><div><h1>星璃老虎机<br>同舟共济＋随机养成资源箱</h1><p>本地配置增量 v1 · 同舟共济 $1/片 · 四线资源箱 $1.60/箱期望</p><p>未合入／未部署，资源接入由ed配套。</p></div></header>'+''.join(body)+'</main></html>'
(O/'配置调整说明.html').write_text(page,encoding='utf-8');print(json.dumps({'MD':str(O/'配置调整说明.md'),'HTML':str(O/'配置调整说明.html'),'box_EV_USD':float(v),'slot_EV_delta_USD':float(delta),'boat_per_spin':float(boat_ev),'box_per_spin':float(box_ev)},ensure_ascii=False))

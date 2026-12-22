"""Refresh the existing procurement model without modifying game configuration."""
from pathlib import Path
from collections import Counter
import csv, io, json, copy, hashlib, subprocess, datetime
import markdown
import calculate_coin_unit_value as model
from slot_bp_plan_model import path as purchase_path

R = Path(__file__).resolve().parents[1]
D = R / 'BP累充_无拜访推荐_v2_20261106'
D.mkdir(exist_ok=True)
W = Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
A = Path('D:/X3Worktrees/bf-slot-bp-cum-a-20261106')

def table(root, name):
    data = list(csv.reader(io.StringIO((root/'gdconfig/tsv'/f'{name}.tsv').read_text(encoding='utf-8-sig')), delimiter='\t'))
    return {x[0]:dict(zip(data[5], x)) for x in data[6:] if x and x[0]}

plan = copy.deepcopy(model.PLANS['A'])
plan.update(label='无拜访：保留2500/4000门槛，主链/抢购80%，累充5000分档240币')
plan['cum_coins'][5] = 240
model.LEVEL_GATES = [1+100*i for i in range(20)]
paid = model.procurement()
all_options = model.option_arrays(plan, paid, 7)
skin = {}
for iid, gate in [('5304403',2500),('5304405',4000)]:
    row = model.choose(all_options, gate=gate)
    cost, steps = purchase_path(row['base_paid_coins']*5//2)
    assert row['wine']==0
    assert cost+row['adv']*999+row['sup']*1999+row['common']*499 == row['cash']
    row['purchase_steps'] = steps
    row['medal_mean_main_only'] = row['coins']*5.478445
    row['owned75_incremental'] = model.choose(model.option_arrays(plan,paid,7,owned=75),gate=gate)
    skin[iid] = row
assert [skin[i]['cash'] for i in ['5304403','5304405']]==[49965,79960]
budgets = []
for label,b in [('免费',0),('小R',499),('中R',4999),('中R深度',19996),('大R起步',29997),('普通皮预算',50000),('私密皮预算',80000),('超R',199999),('货架买满',350000)]:
    q=model.choose(all_options,budget=b)
    q.update(label=label,budget=b,medal_mean=q['coins']*5.478445,skin='普通＋私密' if q['coins']>=4000 else '普通' if q['coins']>=2500 else '未到皮肤档')
    budgets.append(q)
tiers = {}
for kind in ['pure','cum','bp_cum']:
    p=copy.deepcopy(plan)
    if kind=='pure':p['cum_points']=[];p['cum_coins']=[]
    arr=model.option_arrays(p,paid,0,allow_bp=kind=='bp_cum')
    if kind=='bp_cum':
        keep=(arr['adv']==1)&(arr['sup']==1)
        arr={k:v[keep] for k,v in arr.items()}
    tiers[kind]=[]
    for b in [50000,80000,200000]:
        q=model.choose(arr,budget=b);q['USD_per_coin']=q['cash']/100/q['coins'];q['budget']=b;tiers[kind].append(q)
late=[]
for days in [1,3,5,7]:
    opts=model.option_arrays(plan,model.procurement(days=days,windows=3*min(days,2)),days)
    late.append({'days':days,'ordinary':model.choose(opts,gate=2500),'private':model.choose(opts,gate=4000)})

items=table(W,'Item__Item');reward=table(A,'Reward__Reward')
levels=sorted([x for x in table(A,'ActvBattlePassScore__BattlePassScoreReward').values() if x['Group']=='3792'],key=lambda x:int(x['Level']))
assert len(levels)==20
def contents(g):
    out=Counter()
    for v in reward.values():
        if v['RewardID']==str(g):
            assert v['DropType']=='1' and v['DropPara']=='10000'
            out[v['ItemID']]+=int(v['MinNum'])
    return out
tracks={k:Counter() for k in ['free','advance','super']}
names=lambda inv:'；'.join(f"{items[i]['Name']}（{i}）×{n:,}" for i,n in inv.items())
bp_rows=[]
for n,lv in enumerate(levels):
    row={'level':n+1,'gate':model.LEVEL_GATES[n]}
    for k,col in [('free','FreeReward'),('advance','AdvanceReward'),('super','SuperReward')]:
        row[k]=dict(contents(lv[col]));tracks[k].update(row[k])
    bp_rows.append(row)
assert [tracks[k]['3791001'] for k in ['free','advance','super']]==[10,44,160]
def scaled(inv, n):
    return Counter({i:q*n for i,q in inv.items()})
full=scaled(tracks['free'],2)+tracks['advance']+tracks['super']
assert full['3791001']==224
for q in budgets:
    inv=Counter()
    for l in bp_rows[:q['level']]:
        inv.update(scaled(l['free'],2 if q['sup'] else 1))
        if q['adv']:inv.update(l['advance'])
        if q['sup']:inv.update(l['super'])
    q['BP_inventory']=dict(inv)
cap=13380+7+75+224+sum(plan['cum_coins'])
record={'at':datetime.datetime.now().astimezone().isoformat(),'current_base':subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode().strip(),'parameters':plan,'BP_gates':model.LEVEL_GATES,'BP_rows':bp_rows,'BP_totals':{k:dict(v) for k,v in tracks.items()},'BP_full_inventory':dict(full),'skin_paths':skin,'budget_paths':budgets,'cost_tiers':tiers,'late_entry':late,'caps':{'entry_without_preowned75':cap-75,'entry_with_preowned75':cap,'medals_mean_main_only':cap*5.478445,'medals_separate_upper':cap*40+180+175,'finite_shop_depth':152498,'all_five_cards_maxed_finite_depth':120848},'scope':['数值讨论推荐版，不改任何游戏TSV，不部署。','无拜访；七日免费7枚；未额外加固定每抽1勋章；当前主池EV/概率不变。','BP购买钱计入总支出，价格不扣附钻/VIP或养成物价值。','持有预购75枚是既有资产边际成本，不能当新现金免费发。','无概率皮肤：2500/4000固定门槛，所有可领取返币耗尽后到达；确定性采购不伪造P50/P90差异。','通用进度包800060～800064每款1次；共五个；白名单仍为推荐、须复核正式在售窗口。','主链及抢购顺序/限购沿旧验证模型；记录具体购买步骤，缺SKU或时段则不保证可达。','完整活动ROI、真实需求/人口、正式环境与BuyLv服务端拒绝不在本数学通过范围。']}
(D/'数值测算.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')

bp_table='\n'.join('|'+str(x['level'])+' / '+str(x['gate'])+'|'+'|'.join(names(x[k]) for k in ['free','advance','super'])+'|' for x in bp_rows)
cum=[];total=0
for i,(pts,q) in enumerate(zip(plan['cum_points'],plan['cum_coins'])):
    total+=q;cum.append(f'|约${pts/10:g}档 / {pts}充值积分|星璃老虎机币（3791001）×{q}|{total}|'+('177→240，补无拜访缺口' if i==5 else '沿旧推荐案')+'|')
budget_table='\n'.join(f"|{q['label']}|${q['cash']/100:,.2f}|{'双BP' if q['adv'] and q['sup'] else '至尊BP' if q['sup'] else '高级BP' if q['adv'] else '仅免费轨'} / Lv{q['level']}|{q['base_paid_coins']}＋{q['cum']}＋{q['bp']}＋{q['free']}|{q['coins']:,}|{q['skin']}|{q['medal_mean']:,.2f}|" for q in budgets)
cost_table='\n'.join('|'+label+'|'+'|'.join(f"${q['USD_per_coin']:.4f}（{q['coins']:,}枚；实付${q['cash']/100:.2f}）" for q in tiers[k])+'|' for k,label in [('pure','纯直购锚点'),('cum','直购＋累充，不领BP'),('bp_cum','直购＋双BP＋累充')])
late_table='\n'.join(f"|{x['days']}天|${x['ordinary']['cash']/100:.2f}|${x['private']['cash']/100:.2f}|" for x in late)
rows500=skin['5304403'];rows800=skin['5304405']
md=f'''# 星璃老虎机：BP＋专属累充数值 v2

**推荐讨论版 · 无拜访 · 11-30～12-06七天。** 用户已定普通皮约$500、私密皮约$800、至尊皮只走排行榜；本页把BP与累充补进同一现金模型。游戏配置尚未改成本方案。

## 先看结论与必须配套的调整

|项目|推荐值|定位|
|---|---|---|
|普通皮：星夜女巫·星璃（5304403）×1|2500耗币；最低现金 **$499.65**，可耗2506枚|保留用户目标|
|私密皮：星夜私语·星璃（5304405）×1|4000耗币；最低现金 **$799.60**，可耗4006枚|保留用户目标|
|通行证（Battle Pass，BP）|20级；高级$9.99／至尊$19.99；全买$29.98|两购买位独立；至尊BP不发至尊皮|
|专属累充|10档，合计星璃老虎机币（3791001）×2295|旧推荐2232枚→2295枚，只加63枚|
|**必要配套：主链和抢购**|**入场币数量调至当前80%，纯直购约$0.25/币**|不改这项就会叠加免费供币、降低两皮现金价；未默默改正式配置|
|首档BP进度|推荐消耗1枚达Lv1，以后每100枚一级；满级1901枚|旧首档25枚会让纯免费7枚连第1级也领不到；改为参与即可领首档|

旧无拜访案最低$514.65/$814.60。累充5000分档的**单档**返币177→240，累积从332→395；7000分档单档仍300，累计变695。由此补齐无拜访缺口，不改变主奖池、兑换价格、箱内概率和皮肤门槛。BP满级门槛1925→1901只调整首档可参与性，取皮路径两种门槛都能满级。

## 1. BP逐级奖励

每实际消耗1枚星璃老虎机币（3791001）记1分；5倍/10倍按真实耗币记5/10分。只用专属消耗任务，不接集结、采集、情报等可刷通用任务。免费轨不收费，高级包3791201=$9.99，至尊包3791202=$19.99，均本期限购1。

**至尊不包含高级轨。** 至尊生效后新领取的免费奖励翻倍，早领免费后再买不追补。下列免费列为未翻倍基数；模型按最省路线及先买后领上界计算。不得把BP付费现金从总预算里漏掉。

|等级 / 累计耗币|免费轨|高级轨 $9.99|至尊轨 $19.99|
|---|---|---|---|
{bp_table}

币总量：免费10枚，高级44枚，至尊160枚；至尊额外翻倍免费10枚。全买全领 **224枚**，其中付费新增214枚。高级4.4044枚/$；至尊含新增免费8.5043枚/$；双BP付费新增7.1381枚/$。这些是币数量效率，不是完整ROI。

双BP满级全部实物：{names(full)}。

对照福箱BP102267/内容2269：同为20级、$9.99/$19.99，钥匙1242为免费7／高级35／至尊128（新领免费另加7）；本方案币10／44／160，非币实物逐档沿福箱，未凭空给材料定价。福箱是通用任务积分，这期专属耗币积分，不直接复制其28500末级分数。来源为既有《往期BP与累充_原始证据.json》冻结dev_festival@114838bf63f0。

## 2. 专属累充：十档

“约美元档”仅便于读数。程序读取PackPrice.Points，例如$4.99包=50积分；不是美元美分。每档奖励单独领取，相邻两档都给，不把“本档给币”当“累计给币”。

|金额档 / 积分门槛|本档给多少实际物品|累计入场币|与旧推荐案区别|
|---|---|---:|---|
{chr(10).join(cum)}

对照挖孔累充101048：9档4460铲，20000积分末档；本期保留到约$2000的深度，增加7000积分过渡档，合计2295枚，末档按约$2000为1.1475枚/$。旧推荐2232枚为1.116枚/$。这是领取的入场币数量；铲与币期望产出不同，不据枚数宣称同ROI。

白名单推荐仍为17款：主链3791101～3791106；BP3791201／3791202；末期抢购211241／211242／211246／211248；黑五通用进度包800060～800064。BP支付可计入同一期累充；累充返币本身不产生充值积分，不形成付费自循环。3735特惠包不擅自加入专属白名单；是否同时进全节日累充另按原通用口径。通用包会占本预算，不额外白送现金额度。

## 3. 供币货架要一起对齐

主链币档：25／50／100／250／500 → **20／40／80／200／400**；最高币档原限购2次保留。七天主链共7980币。末期抢购25／100／500／500 → **20／80／400／400**；六场共5400币。其它商品、价格、限购不借本次数值重做。主链末档美酒券不是入场币，不按20%削减。

旧推荐案为保持SKU名义账，少1枚币补100钻：主链每份分别补钻石（1002）×500／1000／2000／5000／10000；抢购同理×500／2000／10000／10000。该补钻只对照旧配置名义100钻/币，**不等于**本期抽1次期望$0.703307。按期望产出衡量，少发20%币仍会降低主池与勋章的投放；它通过BP与累充重分配，不把补钻伪称全部活动价值守恒。七天全部买满新增补钻334500枚，须与BP额外钻和主池发量一起看。

### 单抽成本三口径

以下不含拜访、预购及每日免费；第三行含BP免费轨，但BP的$29.98计入现金。已知材料/附钻不从售价扣价。

|供币口径|约$500预算|约$800预算|约$2000预算|
|---|---|---|---|
{cost_table}

核心内在价值仍按福箱算法逐项展开主池：当前老虎机$0.70330736/耗币，福箱$0.77939358/钥匙；皮肤/阶段另算。以纯锚$0.25衡量约2.8132倍；这是主池同标尺比值，不能代替包含商店限购和全部阶段的完整ROI。

## 4. 两皮完整现金路线

|固定皮肤|全部实付|主链/抢购币|累充币|双BP币|七日免费币|共可耗币|
|---|---:|---:|---:|---:|---:|---:|
|星夜女巫·星璃5304403×1|$499.65|1880|395|224|7|2506|
|星夜私语·星璃5304405×1|$799.60|3080|695|224|7|4006|

全部实付已含BP$29.98。两条BP返币都按真实逐级领取再投入，固定点有限收敛；不假定未到等级就领满BP。所有币来源确定后，皮肤是累计固定档，无随机中奖P50/P90差异；表为七天合法顺序/限购下的最低采购路线，不是运营平均花费。未计预购既有75枚；若玩家已持有，当前阶段边际现金可降至普通${skin['5304403']['owned75_incremental']['cash']/100:.2f}、私密${skin['5304405']['owned75_incremental']['cash']/100:.2f}，不能隐瞒，也不能把此前购预购的成本说成0。

逐笔购买步骤与现金对账见数值测算.json的skin_paths.purchase_steps，可复现；窗口/限购少开会改变最省采购。

## 5. 各R级能走到哪里

列内拆分依次为付费直购＋累充＋BP（含免费轨）＋每日。每行自动选本预算最省供币路径，**小R不会被强迫买双BP**。

|预算代表|实际付费|最省购轨 / BP等级|入场币来源拆分|总耗币|皮肤|主池勋章3791002期望|
|---|---:|---|---|---:|---|---:|
{budget_table}

免费七天共8抽，BP只到Lv1。$50档到Lv3，$200档至尊BP约Lv10，$300档约Lv15；满BP主要服务中大R，不能宣传成“免费七天满级”。若希望免费满级，应另设通用任务及减少返币并重算，不能直接把1901门槛降低到7。

普通皮与私密皮预算覆盖$300～800进度深度；超R的额外目标是排行榜至尊皮和兑换稀有物，不承诺有无限加速就必然继续消费。BP属于同预算内分流，不能把$29.98再叠到这张表的付费收入上。3735若分走20%现金，老虎机同样少20%可用预算，不能两边各记全份。

## 6. 投放与兑换池深

每耗币主池期望：同舟共济55015×0.108，传奇技能书19003×0.013453275，万能传奇信物52003×0.027189975，1小时加速11004×0.007799，勋章3791002×5.478445。宝箱已展开，不再重复计宝箱本体价值；未加固定每抽1勋章。

|固定耗币路径|同舟共济碎片55015|传奇技能书19003|万能信物52003|1h加速11004|主池勋章3791002|
|---|---:|---:|---:|---:|---:|
|2500枚拿普通皮|270|33.6332|67.9749|19.4975|13696.1125|
|4000枚拿私密皮|432|53.8131|108.7599|31.196|21913.7800|

上表不含BP、阶段、商店、每日和榜奖；BP满级额外物资见第1节，不能把未知价值当0。兑换店共21档（20档有限购＋1档无限加速），其中有限商品买满共152498勋章；五张返场卡全满级者有效有限池120848。推荐最大新供币15906枚（主链7980＋抢购5400＋每日7＋BP224＋累充2295），主池勋章期望{(cap-75)*5.478445:,.2f}，约占全有限池{(cap-75)*5.478445/152498:.1%}／全满卡有限池{(cap-75)*5.478445/120848:.1%}；另有不限次1勋章换1分钟加速。若已有预购75枚，上限15981枚，主池勋章期望{cap*5.478445:,.2f}。这是每号买满上界与均值，不是全服实际发行或真实余额。

兑换币极端结果独立上界（含阶段180/每日175）为{cap*40+180+175:,}勋章；不与其它道具各自最坏值相加。总体美元ROI仍缺部分外显/自选物和真实需求，不能给出“完整ROI已通过”。

## 7. 七天与晚入场

BP103794、专属累充103795与主玩法同服同结束秒；都需要独立iGame提单（当前仅待办、未部署）。11-30～12-04以主链/BP推进，12-05～06叠六场末期抢购；没有老虎机拜访。

|最后连续参与|普通皮最低现金|私密皮最低现金|
|---|---:|---:|
{late_table}

晚入场均假设最后一天12-06仍可参与，并覆盖能参加的末期抢购（每天3场，最多两天）；不同离场时间不能套用。同样需要在结束前领取BP/累充、开兑换币箱并兑换。

## 8. 配置落地与程序边界

本版仅出数值；主分支当前仍eec0f714928，没有把推荐草案覆盖进去。后续按业务键重放BP/累充专属表，不能拿旧草案整表覆盖当前新箱/回收/视频。新增AO103794／103795、内容组3792／3793与奖励块沿此前已核空号草案；正式落地前重核三分支，不把昨日核空当永久空闲。

- BP累计模式ScoreMode=1；首档Count25→1，后19档Count100；全满1901。真实Storage消耗事件、失败返还/回收/退款不重复记分，待运行验证。
- BuyLv=0当前只隐藏客户端买级入口，服务端未检查开关；必须协调代码拒绝，TSV不能假装修好了。取皮必过满BP，允许买级敏感性不改变这两条最低路线，但可能改变低R路径。
- BP/累充AO各有3791001→R2100回收；每日勋章→R82062012。未领邮件只看自身AO映射；禁止提前单关任一子AO以免清掉仍可用背包币。主/子AO同服同实际结束秒，在线/离线结算次序需实测。
- 预购D14未领礼包进入邮件的采集链仍待程序确认，不能凭本次方案宣称自动补发打通。
- 新养成箱、图片DK与视频仍需界面资源配套，至尊皮只在排行榜，BP至尊档名不改变皮肤投放。

## 9. 这版建议定的点

|影响顺序|推荐值|当前状态|
|---|---|---|
|1|保留2500/4000皮肤门槛；主链/抢购80%给币＋旧名义补钻|数值推荐，正式配置未改|
|2|累充10档2295币，5000分档单档240币|数值推荐，取皮回到$499.65/$799.60|
|3|BP20级，$9.99/$19.99，币10/44/160，首档1分满级1901|数值推荐；首档改动给免费参与入口|
|4|17款专属白名单含BP和通用包，不混3735|推荐，正式货架窗口需再对齐|
|5|禁止钻买级、同服同秒结束、补发映射|程序/环境联调项，未运行验收|

来源：既有福箱/挖孔/周年对照冻结证据与旧推荐草案；当前已定主池来自eec0f714928。复算脚本tools/build_slot_bp_cum_no_visit_v2.py只生成本报告与JSON，复用既有procurement/option_arrays/choose，不修改游戏TSV、不触共享Unity、不部署。独立复查单独附在本目录，未完成前不冒称通过。
'''
review = D/'独立复查摘要.md'
if review.exists():
    md += '\n' + review.read_text(encoding='utf-8')
(D/'BP累充数值_v2.md').write_text(md,encoding='utf-8')
body=markdown.markdown(md,extensions=['tables'])
css='''body{max-width:1440px;margin:0 auto;padding:40px 36px 100px;background:#f5f1e8;color:#23313a;font:17px/1.7 "Microsoft YaHei",sans-serif}h1{font-size:34px;line-height:1.4;color:#102e3b;border-bottom:5px solid #bd8c42;padding-bottom:20px}h2{margin-top:54px;color:#102e3b;font-size:25px}table{border-collapse:collapse;width:100%;margin:20px 0;background:#fffdf8}th,td{border:1px solid #dcd3c2;text-align:left;padding:12px 14px;vertical-align:top}th{background:#153b49;color:#fff}tr:nth-child(even){background:#f0eadf}strong{color:#8c3717}code{overflow-wrap:anywhere}p,li{max-width:1350px}a{color:#175a78}@media(max-width:1000px){body{padding:24px 16px}table{display:block;overflow:auto}th,td{min-width:110px}}'''
(D/'BP累充数值_v2.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>星璃老虎机 BP＋累充 v2</title><style>'+css+'</style><body>'+body+'</body></html>',encoding='utf-8')
print(json.dumps({'report':str(D/'BP累充数值_v2.html'),'skin_cash':[skin[i]['cash']/100 for i in ['5304403','5304405']],'BP_free_advance_super':[10,44,160],'cum_total':sum(plan['cum_coins']),'source_changed':False},ensure_ascii=False))

"""18:15 report: BP paths on frozen copy-shop/reward proposal."""
from pathlib import Path
import json,html
from render_medal_alignment_20261109 import table,report as old_report
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/BP纳入路径_1815'
def buys(counts,cat):
 return '；'.join(f"{z['name']}（{z['sku']}）×{n:g}" for z,n in zip(cat,counts) if n>0) or '不买礼包，只用免费鱼饵'
def chart(cases):
 colors=['#805e25','#087f8c','#bf4c36','#3762a0'];keys=['free','bp_only','general_bp','best_bp']
 top=max(cases[k]['coin'] for k in keys)*1.08
 svg=['<svg style="min-width:720px;width:100%" viewBox="0 0 1000 350" role="img" aria-label="七日期末累计鱼币，含实际到账的BP与礼包币"><rect width="1000" height="350" fill="#fffdf8"/>']
 for j in range(5):
  y=280-j*60;v=top*j/4;svg.append(f'<path d="M80 {y} H960" stroke="#ddd5c5"/><text x="10" y="{y+5}" font-size="14">{v:.0f}</text>')
 for i in range(7):svg.append(f'<text x="{80+i*145}" y="310" font-size="14">D{i+1}</text>')
 for k,col in zip(keys,colors):
  pts=' '.join(f'{80+i*145},{280-v/top*240}' for i,v in enumerate(cases[k]['daily_coin']))
  svg.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3"/>')
  for i,v in enumerate(cases[k]['daily_coin']):svg.append(f'<circle cx="{80+i*145}" cy="{280-v/top*240}" r="4" fill="{col}"/>')
 svg.append('</svg>')
 return '\n\n<div class="table-wrap">'+''.join(svg)+'</div>\n\n金＝免费；青＝BP单买；红＝一般含BP；蓝＝候选最优含BP。礼包赠币会形成阶跃；窄屏可横向查看曲线。\n\n'
def report(d):
 c=d['cases'];p=d['proposal'];cat=p['pack_coin'];parts=[]
 def add(key,label,title,body):parts.append({'key':key,'label':label,'md':'## '+title+'\n\n'+body})
 bp=c['bp_only'];free=c['free'];winner=c[d['winner']]
 b='**本轮只补BP购买策略与美元测算。商店、礼包给量、10 Point换1币、三目标每条1币／集齐3币均冻结17:54提案；50%／50%暂不调整，等待后续通知。没有改TSV或98代码。**\n\n'
 b+=table(['计价对象','统一取值','如何使用／来源'],[['鱼币的道具价值标尺','$0.048／币','与勋章同价；神秘金属1个=600钻=$1.20，兑换25币。属于价值标尺，不是玩家固定购币价。'],['BP价格和内容','$9.99：275饵＋5辅助＋240直接币','4903085；275/5来自原BP20级表；240来自17:54投放提案，一次发放；免费BP另50饵＋23币。'],['BP鱼饵的全价毛成本',f"${9.99/275:.5f}／饵；{275/9.99:.3f}饵／美元",'全价仅摊到饵作比较，未扣240币/辅助价值，不把同一笔9.99美元多次当独立成本。'],['普通补给毛成本','$0.1996～$0.19998／饵','4.99/25、9.99/50、19.99/100、49.99/250、99.99/500；赠币和辅助另列，不能假定全价都是饵的净成本。'],['鱼竿礼包毛成本','$0.998／0.9995／0.83317／0.58812每饵','依次4.99/5、19.99/20、49.99/60、一键49.99/85；同时购买永久权益，不能仅按饵判断鱼竿ROI。'],['皮肤互动道具','10000币，按标尺$480','此数是兑换成本估值，并非独立售卖价或效用价值；新内容ID/效果由内容窗口确定。'],['纪念卡','150／300币，即$7.20／$14.40','3张低档＋7张常规档，共2550币、标尺$122.40；满级20后禁兑。']])
 b+='### 含免费累计均价与扣免费后的付费成本\n\n这里是“实际花费÷获得鱼币”的购买成本；后续货架价值仍统一用$0.048。免费币按真实领取时间进入钱包，未先预支一期免费额度。\n\n'
 b+=table(['路径','实付','期末鱼币','含免费累计均价USD／币','扣免费后的成本USD／新增币','币／美元'],[[z['label'],f"${z['cash']:.2f}",f"{z['coin']:.2f}",'免费' if not z['cash'] else f"${z['cash']/z['coin']:.5f}",'—' if not z['cash'] else f"${z['cash']/(z['coin']-free['coin']):.5f}",'—' if not z['cash'] else f"{z['coins_per_usd']:.3f}"] for z in c.values()])
 b+='来源：原始钓鱼BP20级配置 evidence/x3_design_v2.json；礼包价/饵量为兑换美元成本_模型.json；本轮新增币沿同店同币反推_1754/对齐模型.json。免费BP在达级时发币，礼包币在购买时到账；未用饵按R2100回收1钻＝$0.002仍是另一条互斥选择，未纳入“用完鱼饵”路径。\n\n'
 add('value','代币价值','先看单价与BP内容',b)
 b=f"**同为$174.96预算上限，本轮候选中选出：{winner['label']}，实付${winner['cash']:.2f}，一期{winner['coin']:.2f}币。**预算上限与实付分别写；余额不足下一个完整礼包时不强花、不补虚拟零头。\n\n"
 b+=table(['比较','是否BP','实付','鱼饵实际钓鱼条数','完成轮数','一期币','币／美元','预算余额'],[[z['label'],'先买BP' if z['bp_mode']==1 else '禁买BP',f"${z['cash']:.2f}",f"{z['fish']:.1f}",f"{z['rounds']:.2f}",f"{z['coin']:.2f}",f"{z['coins_per_usd']:.3f}",f"${(z['cap']/100-z['cash']):.2f}"] for k,z in c.items() if k in ['general_no_bp','general_bp','best_no_bp','best_bp']])
 b+='### 一般玩家为什么保留BP与非BP两条\n\n'
 b+=table(['P2期次','人群（期前30日R级）','BP买家／活动买家','渗透率'],[[x['period'],x['cohort'],str(x['bp_buyers'])+'/'+str(x['activity_buyers']),f"{x['penetration']:.2%}"] for x in d['p2_bp_penetration'] if x['cohort'] in ['ALL','3中R','4小R']])
 b+='春节2026-01-20～01-27、深海2026-06-24～07-01，各8天；数仓成功订单SKU 2013450075，分母是活动付费人数，不是所有参与者。两期总体52%～67%可支持“一般付费示例含BP”，但中小R并非都买，故保留无BP分支。这些数据证明渗透，不证明真实购买顺序；本稿的一般顺序是假设：预算够时BP先买，之后逐档鱼竿、剩余礼包按价从低到高，成就须真实解锁。\n\n'
 b+='### 各条路径具体怎么买\n\n'
 for key,z in c.items():
  b+=f"**{z['label']}**：{buys(z['purchases'],cat)}。{'逐条手动' if not z['policy'][1] else '按当前竿1／5／10／50条分批'}；辅助优先{'目标鱼' if z['policy'][3] else '图鉴缺鱼'}。实付${z['cash']:.2f}，BP{'计入总花费并优先买' if z['bp_mode']==1 else '不买'}。\n\n"
 b+=f"一期策略先在独立筛选样本比较102购买规则×含／不含BP，并保留上一版已知组合、现金／鱼饵／辅助加权的{d['search']['portfolio_count']}种合法候选配额，共{d['search']['period_candidates']}个候选；选定规则后用另一个seed的2048人复算。此处“最优”指已列候选，不是全部组合的数学全局最优。\n\n"
 add('bp','BP买／不买','同预算下比较两种策略',b)
 b='总表的兑换列是互斥选择，不能把技能书、纪念卡、互动同时相加。纪念卡从未满级起算；本表不把图鉴6卡、成就6卡混作商店卡。\n\n'
 b+=table(['路径','实付','钓鱼条数','目标命中次数','完成轮数','期末币P10／P50／P90','可兑换（按期望币预算，独立选择）'],[[z['label'],f"${z['cash']:.2f}",f"{z['fish']:.1f}",f"{z['target_hits']:.2f}",f"{z['rounds']:.2f}",'／'.join(f'{v:.0f}' for v in z['coin_quantiles']),f"{min(300,int(z['coin'])//20)}本书或{min(100,int(z['coin'])//25)}个金属；商店卡P50 {z['cards_quantile'][1]:.0f}张；单兑互动概率{z['interaction_rate']:.1%}"] for z in c.values()])
 b+='### 付费相对免费的增量\n\n'+table(['路径','新增鱼数','多完成轮数','新增鱼币','扣免费后币／美元'],[[z['label'],f"{z['fish']-free['fish']:.1f}",f"{z['rounds']-free['rounds']:.2f}",f"{z['coin']-free['coin']:.2f}",f"{(z['coin']-free['coin'])/z['cash']:.2f}"] for z in c.values() if z['cash']])
 b+='### 鱼币来源与福箱完整来源对照\n\n'+table(['路径','普通鱼','目标基础／集齐','免费BP','所有付费直接币（含BP240）','图鉴币','总币','福箱同预算币／实付','每美元发行差'],[[z['label'],f"{z['ordinary']:.2f}",f"{z['base']:.2f}／{z['complete']:.2f}",f"{z['free_coin']:.2f}",f"{z['pack_coin']:.2f}",f"{z['graph_coin']:.2f}",f"{z['coin']:.2f}",f"{z['reference']['medals']:.2f}／${z['reference']['cash']:.2f}",'免费总币'+f"{z['coin']/z['reference']['medals']-1:+.1%}" if not z['cash'] else f"{z['coins_per_usd']/(z['reference']['medals']/z['reference']['cash'])-1:+.1%}"] for z in c.values()])
 b+='福箱固定114838bf，按钓鱼实际花费设同预算：主链＋BP候选＋629白名单累充（含BP100/200积分）＋开箱阶段；一期10日，钓鱼7日。老虎机仍只作同店与发行上沿参照。**本轮没有重新拟合赠币；纳入BP并改选组合后，原“代表路径约±3%对齐”不能继续套用，以上是新偏差。**\n\n'
 add('paths','免费／付费总表','BP纳入后的整期体验与发行',b)
 b='**每轮随机给3种不重复的目标鱼，钓到就自动打勾并给基础鱼币。同一种鱼一批只算一次；第三种也给基础币，另触发集齐奖励和大反馈。完成后下一批刷新下一轮。普通鱼照常按Point发币，推进目标的那条不重复出售。**\n\n'
 b+='例如目标为海蚌、海星、鲭鱼：钓到海蚌给1鱼币，海星再1，鲭鱼给基础1＋集齐3；一轮共6鱼币（$0.288），三条基础合3（$0.144）、集齐另3（$0.144）。最高竿分别2、2、8，整轮12（$0.576）。本轮仅引用这一暂存分配，未重新定数。\n\n'
 b+=chart(c)
 from fishing_experience_20261109 import inputs
 _,levels,_,_,args=inputs()
 expectations=args[1]@args[3]/10
 b+='### 钓一条／一批的普通鱼期望\n\n只计算不推进目标时的普通鱼收益；目标鱼改走基础／集齐，不把这一份再叠加。不同批量沿既定竿倍率，普通鱼每条期望只由当前概率池与倍率决定，批次不改变鱼种概率。下表每格为本批鱼币／标尺美元。\n\n'
 b+=table(['钓鱼等级／累计鱼数门槛','单条手动（默认竿）','×5（低竿×1.2）','×10（中竿×1.6）','跳过×50（最高竿×2）'],[[f"{i+1}级／{levels[i]['threshold']}条"]+[f"{e*n*m:.3f}币／${e*n*m*.048:.4f}" for n,m in [(1,1),(5,1.2),(10,1.6),(50,2)]] for i,e in enumerate(expectations)])
 b+='最高竿手动仍最多10条：同池普通鱼为单条默认值×20，不用50条动画上限替代手动规则；整数余数跨批保留。\n\n'
 b+='### 当前目标反馈相当于平时钓几条\n\n'+table(['当前池等级','单命中1币≈普通鱼条数','集齐另3币≈普通鱼条数','完整轮6币≈普通鱼条数'],[[i+1,f'{1/e:.2f}',f'{3/e:.2f}',f'{6/e:.2f}'] for i,e in enumerate(expectations)])
 b+='上述是预算对照，不是新的奖励建议；同一竿倍率同时乘普通鱼与目标奖励，所以相对条数不变。完整回合等待与实际普通收益看下面逐批数据；三目标比例本轮暂不改。\n\n'
 b+='### 每日累计曲线数据（已纳BP分级领取）\n\n'+table(['路径','日','实付累计','鱼数累计','轮数累计','鱼币累计','BP免费／付费等级'],[[c[k]['label'],i+1,f"${c[k]['daily_cash'][i]/100:.2f}",f"{c[k]['daily_fish'][i]:.1f}",f"{c[k]['daily_rounds'][i]:.2f}",f"{c[k]['daily_coin'][i]:.2f}",'／'.join(f'{v:.1f}' for v in c[k]['bp_levels_daily'][i])] for k in ['free','bp_only','general_bp','best_bp'] for i in range(7)])
 b+='### 命中需要钓多少条\n\n第1／2／3种都是“从本轮开始累计条数”，不是三段相加；第3种就是完成一轮。本表按已观察到的对应命中统计，期末没完成的长尾轮被截尾，所以不能把鱼数直接除以该均值当整期轮数。整期轮数以逐批模拟为准。\n\n'
 b+=table(['路径','首种命中','第二种命中','集齐一轮','平均每日完成','一期完成'],[[z['label']]+[f'{v:.2f}条' for v in z['waits']]+[f"{z['rounds']/7:.2f}",f"{z['rounds']:.2f}"] for z in c.values()])
 b+='### 逐批体验：一条可复现轨迹的命中与完成位置\n\n每路用验证样本第1人；只摘前12次钓鱼及首轮命中／完成节点，完整逐批钱包见BP逐批总账.npz。累计币包含此前实际购买／达级／图鉴币，不能只把本批普通币相加。\n\n'
 for key in ['free','bp_only','general_bp','best_bp']:
  z=c[key];tr=z['trace'];events=z['events'];rows=[]
  for t in tr:
   if t[1]>12 and not(t[14]==1 and t[7]>0):continue
   same=[e for e in events if e[1]==t[1] and e[2]==t[3]]
   wallet=same[0][11] if same else t[12]
   rows.append([int(t[0]),int(t[1]),int(t[5]),int(t[3]),int(t[7]),'集齐' if t[8] else '—',f'{t[9]:.0f}／{t[10]:.0f}／{t[11]:.0f}',f'{wallet:.0f}'])
  b+='**'+z['label']+'**\n\n'+table(['日','批次','本批条数','累计鱼数','新目标数','节点','本批普通／基础／集齐币','到账累计币'],rows)
 b+=f"1. BP单买比旧$9.98小额多钓{bp['fish']-c['old_small']['fish']:.0f}条、多完成{bp['rounds']-c['old_small']['rounds']:.2f}轮，现金只多$0.01；鱼币只多{bp['coin']-c['old_small']['coin']:.2f}，主要增量在钓鱼体验。\n\n"
 b+='2. BP275饵不是购买瞬间全部可用，逐日表显示实际等级；免费日常也推动XP，所有路径均按20级上限领取一次。\n\n3. 最高竿一次最多50条，一批最多一轮，单条和大批的三目标效率不同；优化没有改变鱼种概率，也没有把批量条数当作重复刷轮数。\n\n4. 普通、基础、集齐分别跨批留余数，鱼竿只取最高倍率；基础合3与集齐3的50%／50%仍是完整轮预算，期末残轮的累计比例可以不同。\n\n'
 add('experience','钓鱼体验曲线','BP领取、逐批命中与完成反馈',b)
 b='**以下美元是预计实际付费，不是鱼币标价×$0.048。**先用真实免费供给，再看付费；达到目标时记录已付现金、鱼数和日。20／25币免费可达，所以额外现金为0有明确含义；货架价值仍分别为$0.96／$1.20。每行是单独攒该商品，不预先花掉余额买别的。\n\n'
 labels={20:'技能书1本',25:'神秘金属1个',100:'促销通用传奇信物1个',150:'低档纪念卡1张',300:'常规纪念卡1张',1000:'头像框／家具1个',2550:'商店10张纪念卡',10000:'新皮肤互动1个',12550:'商店10卡＋新互动'}
 def col(x):return '候选内未达' if x is None else f"${x['expected_cash']:.2f}；{x['hit_rate']:.1%}；{'含BP' if x['bp_mode']==1 else '不含BP'}"
 b+=table(['兑换目标','需要币','标尺美元价值／成本','最优候选：预计实付／期内达成率／BP','一般顺序：同口径'],[[labels[x['goal']],x['goal'],f"${x['goal']*.048:.2f}",col(x['optimal']),col(x['general'])] for x in d['goal_rows']])
 b+='### 具体买到哪一步（验证第1人）\n\n期望实付是2048人的平均；下面示例是其中1人的真实购买前缀和花费，可能与平均略有差别。达成即停继续付费；未达样本计入实际已花金额，同时显示达成率，不把它们扔掉后只算成功者。\n\n'
 for row in d['goal_rows']:
  b+='**'+labels[row['goal']]+'**\n\n'
  for kind,label in [('optimal','最优候选'),('general','一般顺序')]:
   x=row[kind]
   if x is None:continue
   b+=f"{label}：{buys(x['sample_prefix_counts'],cat)}；示例${x['sample_cash']:.2f}；平均第{x['day_at_hit']:.2f}日、{x['fish_at_hit']:.1f}条达成；{'先购买BP' if x['bp_mode']==1 else '本目标比较后不购买BP'}。\n\n"
 b+=f"筛选口径：{len(d['search']['goal_budgets'])}档整包预算0～$399.96、{d['search']['goal_policies']}条规则、两种BP策略及额外组合，共{d['search']['goal_candidates']}候选；筛选达成率至少90%，再择预计首达花费最低者，冻结规则后另2048人验证。**不是任意礼包组合的全局最低价，也不保证每人必达；高R行沿既定赠币参数试算，未代表高R投放已获批。**最优目标不同可以选不同买法，包含BP参与比较，不要求每一档都强买BP。\n\n"
 add('exchange','兑换要花多少','各档实际美元与购买路径',b)
 oldparts=old_report(json.loads(Path(d['frozen_model']).read_text(encoding='utf-8')))
 parts += [z for z in oldparts if z['key'] in ['shop','emission']]
 b='本轮已完成BP纳入后的文档试算；商店定价和17:54提案参数保持不变，未写配置、未导表、未修改游戏代码。三目标分配等待leader后续通知。\n\n'
 b+='旧17:54“指定代表路径约±3%”属于旧购买组合，现为历史，不再用于本版的对齐声明。本版把原已知组合、BP优先和更多配额放在同预算比较，发行偏差在总表逐条列出。**不能把本版称作“全渠道同美元供币已对齐”或“整活动ROI已通过”；新增最优组合反而暴露出静态投放还要重校准。**本轮按指令未调数掩盖偏差。\n\n'
 b+='100%成功、每日登录与任务做满、当日可连续钓完是情景假设，不是P2实测留存/在线时长；普通路径的购买顺序也是示例。P2实测只用于BP渗透依据。完整奖励含原图鉴30信物、卡、钻石、VIP、外观等另账；本稿币对齐不等于材料总ROI对齐。\n\n'
 b+='接管入口：BP路径模型.json＋BP逐批总账.npz；生成工具 fishing_bp_paths_20261109.py；渲染 render_bp_paths_20261109.py；原17:54模型及源114838bf快照保留。任何后续三目标分配改动都须重新运行此模型和渲染，不能只手改单表。\n\n'
 add('scope','边界与未决','本轮改了什么、还不能宣称什么',b)
 return parts

import markdown,hashlib
from bs4 import BeautifulSoup
def main():
    active=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('revision')=='BASIS_1846':
        if json.loads(active.read_text(encoding='utf-8')).get('emission_budget_candidate'):
            from render_fishing_emission_budget_20261110 import main as render_current
            return render_current()
        if json.loads(active.read_text(encoding='utf-8')).get('daily_clone_proposal_pending'):
            from render_fishing_daily_clone_20261110 import main as render_current
            return render_current()
        if json.loads(active.read_text(encoding='utf-8')).get('daily_proposal_pending'):
            from render_fishing_with_daily_20261109 import main as render_current
            return render_current()
        if json.loads(active.read_text(encoding='utf-8')).get('puzzle_proposal_pending'):
            from render_fishing_with_puzzle_20261109 import main as render_current
            return render_current()
        from render_fishing_basis_20261109 import main as render_current
        return render_current()
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('downstream_paused'):
        from render_shop_only_20261109 import main as render_shop
        return render_shop()
    d=json.loads((OUT/'BP路径模型.json').read_text(encoding='utf-8'));parts=report(d)
    md='# 钓鱼数值｜同店同币，反推投放（18:15 BP重算稿）\n\n'+ '\n\n'.join(x['md'] for x in parts)
    (ROOT/'正式值_给98_20261109.md').write_text(md,encoding='utf-8');(OUT/'BP路径_审稿.md').write_text(md,encoding='utf-8')
    tabs=''.join(f'<button role="tab" id="tab-{z["key"]}" aria-controls="panel-{z["key"]}">{z["label"]}</button>' for z in parts);panels=[]
    for z in parts:
        soup=BeautifulSoup(markdown.markdown(z['md'],extensions=['tables']),'html.parser')
        for t in soup.find_all('table'):t.wrap(soup.new_tag('div',attrs={'class':'table-wrap'}))
        panels.append(f'<article role="tabpanel" id="panel-{z["key"]}" aria-labelledby="tab-{z["key"]}">'+str(soup)+'</article>')
    css='body{margin:0;background:#f4f1e9;color:#183047;font:16px/1.85 "Microsoft YaHei",sans-serif}header,main{max-width:1400px;margin:0 auto;padding:32px}header{padding-top:48px}h1{font:42px/1.3 serif}h2{font:30px/1.5 serif}h3,strong{color:#805e25}article{background:#fffdf8;border:1px solid #ded5c6;padding:28px}nav{position:sticky;top:0;background:#f4f1e9;padding:10px 0;display:flex;gap:8px;overflow:auto}button{cursor:pointer;background:transparent;border:0;padding:14px;color:#183047;white-space:nowrap;font:inherit}button[aria-selected=true]{background:#183047;color:white}.table-wrap{overflow:auto;margin:24px 0}table{border-collapse:collapse;min-width:1100px;width:100%;font-size:14px}td,th{padding:12px;border:1px solid #ded5c6;vertical-align:top}th{background:#e9e3d6}tr:nth-child(even){background:#f8f5ef}[hidden]{display:none!important}@media(max-width:600px){header,main{padding:12px}article{padding:18px}h1{font-size:30px}}@media print{nav,header button{display:none}article[hidden]{display:block!important}article{break-before:page}table{min-width:0;font-size:10px}td,th{padding:4px}}'
    js="const tabs=[...document.querySelectorAll('[role=tab]')],panels=[...document.querySelectorAll('[role=tabpanel]')];function show(i){tabs.forEach((t,j)=>{t.setAttribute('aria-selected',String(i===j));t.tabIndex=i===j?0:-1;panels[j].hidden=i!==j;});}function route(){let i=tabs.findIndex(t=>t.id==='tab-'+location.hash.slice(1));show(i<0?0:i);}tabs.forEach((t,i)=>{t.onclick=()=>{show(i);history.replaceState(null,'','#'+t.id.slice(4));};t.onkeydown=e=>{let n=i;if(e.key==='ArrowRight')n=(i+1)%tabs.length;else if(e.key==='ArrowLeft')n=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')n=0;else if(e.key==='End')n=tabs.length-1;else return;e.preventDefault();tabs[n].click();tabs[n].focus();};});route();addEventListener('hashchange',route);"
    embedded=json.dumps(d,ensure_ascii=False).replace('</',r'<\/')
    doc='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼同店同币数值稿</title><style>'+css+'</style><header><h1>钓鱼同店同币<br>付费BP纳入购买路径</h1><p>1鱼币＝1勋章 · BP买／不买同预算比较 · 投放参数保持17:54提案</p><p>本版更新所有路径和兑换美元；三目标分配暂不改。未改TSV或98代码。</p></header><main><nav role="tablist">'+tabs+'</nav>'+''.join(panels)+'</main><script id="bp-path-model" type="application/json">'+embedded+'</script><script>'+js+'</script></html>'
    target=ROOT/'正式值_给98_20261109.html';target.write_text(doc,encoding='utf-8');(OUT/'BP路径_审稿.html').write_text(doc,encoding='utf-8')
    meta={'html_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'md_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.md').read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'BP路径模型.json').read_bytes()).hexdigest(),'panels':[z['key'] for z in parts]}
    (OUT/'生成记录.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(meta,ensure_ascii=False))

if __name__=='__main__':main()

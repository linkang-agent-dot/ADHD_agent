"""免费与付费四种情况同源展示；单钱包兑换与付费增量优先。"""
from pathlib import Path
import json
import markdown
from fishing_experience_report import chart
from exchange_cost_report import policy_text
from token_value_basis import coin_reference_usd

ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'收口_20261109/免费付费体验_1722/免费付费模型.json'
def load():return json.loads(MODEL.read_text(encoding='utf-8'))

def md_section(data=None):
    d=data or load();cases=d['cases'];free=cases['free'];unit=coin_reference_usd();lines=[]
    def p(s):lines.append(s+'\n')
    def table(head,rows):
        lines.append('| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |')
        for row in rows:lines.append('| '+' | '.join(str(x).replace('|','／').replace('\n','；') for x in row)+' |')
        lines.append('')
    def outcome(z):
        e=z['exchange'];q=e['cards_first']['card_p10_p50_p90']
        return f"卡优先中位{q[1]:.0f}张（P10～P90 {q[0]:.0f}～{q[2]:.0f}张）；买卡后再兑互动概率{e['cards_first']['interaction_after_cards_rate']:.1%}"
    p('### 先看免费够不够玩，再看付费多拿多少')
    p('**四种情况均为7天体验模拟，三目标具体数量尚未定稿。**只在付费类比较一般购买和收益优化；免费不购买任何礼包。每种2048条轨迹，100%成功、每天其他任务做满、BP按实际已达等级领取，不预领未来鱼饵。没有真实X3逐单和操作耗时日志，以下是明确购买脚本，不是玩家行为实测均值。')
    p('### 总表：路径 × 花费 × 鱼数 × 集齐 × 可兑换档')
    table(['类别／路径','一期实际平均花费','一期钓鱼数','操作批数','目标命中次数','集齐轮数','一期鱼币均值／中位数','同一钱包可兑换结果'],[
        [('免费' if z['category']=='free' else '付费')+'／'+z['label'],f"${z['cash_cents']/100:.2f}",f"{z['fish']:.1f}",f"{z['actions']:.1f}",f"{z['target_hits_per_player']:.2f}",f"{z['rounds']:.2f}",f"{z['coin']:.1f}／{z['coin_p10_p50_p90'][1]:.0f}",outcome(z)] for z in (cases[k] for k in d['order'])])
    p('上表兑换按每条轨迹计算：先320币卡最多3张，再800币卡最多7张，用同一余额买卡后才检查是否还能付2800币换互动。卡数是**商店兑换卡**，不把图鉴/成就卡混进来；均值与中位数不是保证。另一选择是先兑换互动，下面单独展示，不能把两种选择的所得相加。英雄皮肤只最高竿/全购，2800币互动不等于皮肤本体，互动使用前置待内容窗口确认。')
    p('### 一、免费路径：来源、每天节奏与最终兑换')
    table(['免费来源','7天实际计入','说明'],[
        ['每日登录／补给','14鱼饵','每天2，已是任务给饵，不另重复记一份'],
        ['BP免费线','50鱼饵','每100XP一级；按已达等级发，不一次预借到第1天'],
        ['图鉴首次新鱼返饵',f"平均{free['rebate_bait']:.2f}鱼饵",'钓到该鱼后才领取一次；图鉴阶段卡/信物不再重复换算为鱼饵'],
        ['其他免费任务','290XP/日；钓鱼1/5/10/20条另给10/50/100/200XP','这些XP推动同一条BP，不当额外鱼饵重复累计'],
        ['成就礼包','0免费鱼饵','当前六档成就是付费礼包；免费路径不购买，不把付费成就赠饵列免费'],
        ['合计',f"平均钓{free['fish']:.2f}条，日末余饵{free['stock']:.2f}",'登录＋免费BP＋实际首次返饵－未用饵；不含付费罐、竿或补给']])
    p(f"免费一期平均命中{free['target_hits_per_player']:.2f}种次、集齐{free['rounds']:.2f}轮；平均每条实际总收益{free['coin_per_fish_weighted']:.3f}鱼币（含目标基础与集齐），一期普通鱼{free['ordinary']:.1f}＋目标基础{free['base']:.1f}＋集齐{free['completion']:.1f}＝{free['coin']:.1f}鱼币。这里的每条是总币/总成功鱼的加权均值，不是每条必发固定金额。")
    p(f"按第1节统一金属标尺${unit:.6f}/币，免费每条总收益参考约${free['coin_per_fish_weighted']*unit:.4f}、一期币用途参考约${free['coin']*unit:.2f}。这是同款神秘金属换算的用途比例，不是现金、固定币价、实际花费或ROI承诺；实际可换物由币数、商品整份和限购决定。")
    e=free['exchange']['independent_coin_goal_reach']
    table(['免费一期的独立选择','所需币','样本达到比例'],[
        ['第一张低价纪念卡',320,f"{e['320']:.1%}"],['两张低价纪念卡',640,f"{e['640']:.1%}"],
        ['一张800币档纪念卡',800,f"{e['800']:.1%}"],['互动道具单独兑换',2800,f"{e['2800']:.1%}"]])
    p('320币卡与800币卡是同一张纪念卡的不同价格档；有低价额度时先低价。800币行用于看是否够到这个币档，不能在已经花完低价卡预算后再把它当额外所得。')
    p('### 二、付费路径：小额、中大额一般与收益优化')
    table(['付费路径','具体怎么买','实际平均现金','到账付费鱼饵','比免费多钓','比免费多命中','比免费多集齐','比免费多鱼币'],[
        [z['label'],z['plan'],f"${z['cash_cents']/100:.2f}",f"{z['paid_bait']:.1f}",f"{z['increment_vs_free']['fish']:+.2f}条",f"{z['increment_vs_free']['target_hits_per_player']:+.2f}种次",f"{z['increment_vs_free']['rounds']:+.2f}轮",f"{z['increment_vs_free']['coin']:+.1f}币"] for z in (cases[k] for k in ['small','general','optimal'])])
    p('付费多出的鱼数包括买到的鱼饵和由更多新鱼带出的首次免费返饵；不是简单把赠饵数量加到免费平均上。三档逐买$74.97，与一键全购$49.99权益相同；一般路线刻意按逐档购买、已购竿批量，收益优化可全购并手动单条，因此两者同时改变购买、辅助与操作方式，不能把全部增量归因于三目标占比。')
    p('付费美元比较只在这一类里做：中大额两条均以$174.96为预算上限，表内列实际现金。收益优化是在102条可执行策略内筛“整期总鱼币最多”，不是每个兑换目标都花钱最少，也不是操作时间最少；最终三目标数值定下后，正式最低兑换美元表需另行重算，旧17:18成本仍只作历史。')
    p('收益优化具体规则：'+policy_text(cases['optimal']['policy']).replace('缺饵才补，够本目标鱼币即停。','缺饵才补，按每日已到手的免费和付费供给执行；不超整期预算。'))
    table(['路径','实际总币/鱼','普通部分/鱼','基础累计币','集齐累计币','总累计币'],[
        [z['label'],f"{z['coin_per_fish_weighted']:.3f}",f"{z['ordinary_coin_per_fish_weighted']:.3f}",f"{z['base']:.1f}",f"{z['completion']:.1f}",f"{z['coin']:.1f}"] for z in (cases[k] for k in ['small','general','optimal'])])
    p('### 三、最终兑换：同一钱包，选卡还是选互动')
    table(['路径','320币／800币独立到达率','2800币互动独立到达率','先买卡：商店卡P50','买卡后再买互动概率','先买互动：剩余可买商店卡P50'],[
        [z['label'],f"{z['exchange']['independent_coin_goal_reach']['320']:.1%}／{z['exchange']['independent_coin_goal_reach']['800']:.1%}",
         f"{z['exchange']['interaction_first']['interaction_rate']:.1%}",f"{z['exchange']['cards_first']['card_p10_p50_p90'][1]:.0f}张",f"{z['exchange']['cards_first']['interaction_after_cards_rate']:.1%}",
         f"{z['exchange']['interaction_first']['card_p10_p50_p90'][1]:.0f}张"] for z in (cases[k] for k in d['order'])])
    p('“先买互动”行若该样本不到2800币，就直接按余额买卡；不是先借币换互动。本次总预算低于六档成就包$186.94，实际最多3张付费成就卡＋6张图鉴卡，另买10张商店卡也不满20，仍不会绕过已定满级禁兑规则；此处不宣称纪念卡可满级。')
    p('### 四、四条路径的每日节奏、命中位置和逐批曲线')
    for key in d['order']:
        z=cases[key];rep=z['representative'];p('#### '+z['label'])
        table(['日','登录＋免费BP饵','首次返饵','付费到账饵','当日现金','鱼数／操作','当日集齐','当日鱼币'],[
            [i+1,f"{x['login_bait']:.1f}＋{x['free_bp_bait']:.1f}",f"{x['rebate_bait']:.1f}",f"{x['paid_bait']:.1f}",f"${x['cash_cents']/100:.2f}",f"{x['fish']:.1f}／{x['actions']:.1f}",
             f"集齐{x['rounds']:.2f}轮",f"{x['coin']:.1f}"] for i,x in enumerate(z['daily'])])
        p('首轮第1／2／3种命中平均位置：'+'／'.join(f"{w['first_round_mean']:.2f}条" for w in z['waits'])+f"，首轮第3种到达率{z['waits'][2]['first_round_reach_rate']:.1%}；所有期内已到达轮（含首轮）分别为"+'／'.join(f"{w['mean_fish_among_reached']:.2f}条" for w in z['waits'])+f"，第3种到达率{z['waits'][2]['reach_rate']:.1%}。两种等待均值都只对已到达样本计算，未到达属于期末右删失，不是无限供饵下无条件均值。")
        purchases='＋'.join(f"{x['name']}×{x['n']}" for x in rep['purchases']) or '仅免费'
        p(f"下图是首日逐批曲线，7天节奏见上表；选择总币最接近本组中位数的一条实际模拟轨迹：{purchases}，7天实际${rep['stats']['cash_cents']/100:.2f}，不是平均曲线。蓝线为50%建议实际收入，灰线为同一批鱼全部按Point卖出的普通对照，金点为每次集齐，标注首轮命中。")
        p('<div class="table-wrap experience-chart">'+chart(rep,z['label'])+'</div>')
        selected=rep['batches'][:8]
        for row in rep['batches']:
            if row['round_number']==1 and row['new_targets'] and row not in selected:selected.append(row)
        selected.sort(key=lambda r:r['action'])
        table(['日／批','等级／本批条数','累计鱼数','反馈','普通／基础／集齐币','累计鱼币'],[
            [f"D{r['day']}／{r['action']}",f"L{r['level']}／{r['batch']}",r['fish_after'],
             ('命中第'+str(r['first_new_order'])+'～'+str(r['last_new_order'])+'种'+('；集齐' if r['round_complete'] else '')) if r['new_targets'] else '本批未推进目标',
             f"{r['ordinary']}／{r['base']}／{r['completion']}",r['coin_cumulative']] for r in selected])
    p('### 五、普通单条与批量的期望收益（不含三目标）')
    rows=[]
    for lv in range(1,9):
        z=[r for r in d['normal'] if r['level']==lv][:4]
        rows.append([lv]+[f"{r['coin_per_fish']:.3f}币/条；{r['coin_per_action']:.2f}币/批；参考${r['coin_per_fish']*unit:.4f}/条" for r in z])
    table(['等级','免费1条×1','×5竿/5条×1.2','×10竿/10条×1.6','最高竿/50条×2'],rows)
    p('按Weight×Point和整批向下取整精算；最高竿手动1条仍×2，1级4.4、8级6.25币/鱼。判定区不当成功率。美元统一引用第1节的共同金属标尺及限购约束，不是现金收入。')
    p('### 六、看完体验，再评审50%建议')
    p('建议仍保持每轮68／135／270币：稀有基础11＋11＋12＝34、集齐另34；史诗基础22＋22＋23＝67、集齐另68；传说基础45×3＝135、集齐另135。史诗135总奖无法整数精确对半，49.63%／50.37%的1币尾差仅供评审，**没有最终定数**。三次基础每次约1/6，最后一种还会同时触发集齐奖；目标鱼不重复拿普通售价。')
    table(['档位','基础合计参考USD','集齐参考USD','集齐等效普通鱼（1级→8级）'],[
        [name,f"${d['proposal']['base_total'][i]*unit:.4f}",f"${d['proposal']['completion_extra'][i]*unit:.4f}",f"{d['proposal']['completion_extra'][i]/2.2:.1f}→{d['proposal']['completion_extra'][i]/3.125:.1f}条"] for i,name in enumerate(['稀有','史诗','传说'])])
    p('### 结论：免费体验与付费增量')
    small=cases['small'];gen=cases['general'];opt=cases['optimal']
    p(f"1. 免费一期约{free['fish']:.0f}条、{free['rounds']:.2f}轮、{free['coin']:.0f}币，卡优先中位能兑{free['exchange']['cards_first']['card_p10_p50_p90'][1]:.0f}张商店卡；互动单独到达率仅{free['exchange']['interaction_first']['interaction_rate']:.1%}，免费体验主要落在持续打勾和低价卡。\n\n2. $9.98小额档比免费多{small['increment_vs_free']['fish']:.0f}条，却仅多{small['increment_vs_free']['rounds']:.2f}轮；×5批量延后刷新、逐渐解锁更大鱼池，集齐增量明显弱于鱼数增量，不能只看多送了25饵。\n\n3. $174.96逐档竿＋补给一般路线约{gen['rounds']:.2f}轮，同预算收益优化约{opt['rounds']:.2f}轮；优化用全购和单条/辅助策略，操作次数也更多，收益强不代表更省时间。\n\n4. 稀有集齐34币等效普通11～15条，但在最高竿×50结算里仅是普通一批22%～31%，应独立展示集齐反馈，再判断是否调整预算。\n\n5. 先按这四种体验评审免费是否足够、付费增量是否明显，再决定三目标数量和史诗尾差；旧17:18兑换美元不能套到本建议，最终定数后再重算正式报价。")
    p('<details><summary>计算条件与兑换口径</summary>')
    for s in d['conditions']:p('- '+s)
    p('</details>')
    return '\n'.join(lines)

def html_section():return markdown.markdown(md_section(),extensions=['tables','fenced_code'])

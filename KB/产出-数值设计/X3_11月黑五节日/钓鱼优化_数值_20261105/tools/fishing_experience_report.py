"""体验分析同源报告：先普通收益、路径和逐批曲线，后列50/50建议。"""
from pathlib import Path
import json,html
import markdown
from exchange_cost_report import policy_text
from token_value_basis import coin_reference_usd

ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'收口_20261109/钓鱼体验曲线_1721/体验模型.json'

def load():return json.loads(MODEL.read_text(encoding='utf-8'))

def chart(rep,label):
    rows=[z for z in rep['batches'] if z['day']==1]
    # End-of-batch step curve. Starting from zero, no within-batch target refresh implied.
    w=1000;h=300;left=65;right=20;top=34;bottom=48
    xmax=max(z['fish_after'] for z in rows);ymax=max(z['coin_cumulative'] for z in rows)*1.12
    X=lambda x:left+x/xmax*(w-left-right)
    Y=lambda y:h-bottom-y/ymax*(h-top-bottom)
    out=[f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}首日逐批累计鱼币曲线" style="display:block;width:100%;min-width:680px;background:#faf7f0">',
         '<text x="65" y="21" fill="#263c4d" font-size="14">累计鱼币 · 蓝：50%建议　灰：同鱼普通出售　金点：每次集齐（标注首轮）</text>']
    for i in range(5):
        y=ymax*i/4;yy=Y(y)
        out += [f'<line x1="{left}" y1="{yy:.1f}" x2="{w-right}" y2="{yy:.1f}" stroke="#e1d9ca"/>',f'<text x="56" y="{yy+4:.1f}" text-anchor="end" font-size="12" fill="#56636b">{y:.0f}</text>']
        xx=X(xmax*i/4)
        out.append(f'<text x="{xx:.1f}" y="{h-27}" text-anchor="middle" font-size="12" fill="#56636b">{xmax*i/4:.0f}</text>')
    for key,color in [('shadow_cumulative','#929c9c'),('coin_cumulative','#245f82')]:
        x=0;y=0;path=f'M {X(0):.1f} {Y(0):.1f}'
        for z in rows:
            path+=f' H {X(z["fish_after"]):.1f} V {Y(z[key]):.1f}'
        out.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.3"/>')
    for z in rows:
        if z['round_complete']:
            out.append(f'<circle cx="{X(z["fish_after"]):.1f}" cy="{Y(z["coin_cumulative"]):.1f}" r="3" fill="#b07727"/>')
    first_events=[z for z in rows if z['round_number']==1 and z['new_targets']]
    for i,z in enumerate(first_events):
        x=X(z['fish_after']);y=Y(z['coin_cumulative'])
        names=[]
        for k in range(z['first_new_order'],z['last_new_order']+1):names.append('集齐' if k==3 else f'第{k}种')
        text='＋'.join(names)+f'（第{z["fish_after"]}条结算）'
        tx=min(w-225,max(left+8,x+8));ty=top+18+i*22
        out.extend([f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#b07727"/>',
                    f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{tx}" y2="{ty+3}" stroke="#b07727" stroke-dasharray="3 3"/>',
                    f'<text x="{tx}" y="{ty}" font-size="13" fill="#855518">{text}</text>'])
    out.append(f'<text x="{w-right}" y="{h-6}" text-anchor="end" font-size="13" fill="#56636b">累计成功鱼数／消耗鱼饵（每个拐点是一批结算）</text></svg>')
    return '\n'.join(out)


def md_section(data=None):
    d=data or load();unit=coin_reference_usd();lines=[]
    def p(s):lines.append(s+'\n')
    def table(head,rows):
        lines.append('| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |')
        for row in rows:lines.append('| '+' | '.join(str(x).replace('|','／').replace('\n','；') for x in row)+' |')
        lines.append('')
    p('### 先看体验，最后再看50%怎么分')
    p('**当前是体验评审，三目标具体数量尚未定稿。**先计算没有三目标时普通钓鱼能拿多少，再沿每天实际可领取和购买的鱼饵逐批模拟，最后比较50%建议。这里的“一般”是P2竿档分布迁移＋明确的7日脚本，不是X3真实订单日志；没有实际操作秒数，也不把它写成真实在线时长。')
    p('美元列只按现有商店60鱼币换1小时通用加速（官方800钻＝$1.60，限100次）折算用途价值，**不是购买这些币的现金、固定币价或可提现金额**。实际现金在路径表单列；超过限购不能继续线性兑现。')
    p('### 1. 普通钓鱼：每条期望、每批期望分别是多少')
    p('按池内每种鱼的Weight归一化后乘Point；每批锁定开钓时等级。下面币数已计对应鱼竿倍率，并按整批发奖向下取整后求期望，不把判定区当成功率。未加三目标、榜奖、返饵或其他道具价值。')
    rows=[]
    for level in range(1,9):
        z=[x for x in d['normal'] if x['level']==level][:4]
        rows.append([level]+[f"{x['coin_per_fish']:.3f}币/条；{x['coin_per_action']:.2f}币/批；约${x['coin_per_fish']*unit:.4f}/条" for x in z])
    table(['钓鱼等级','免费手动1条（×1）','×5竿/5条（×1.2）','×10竿/10条（×1.6）','跳过动画50条（×2）'],rows)
    p('批量数和鱼竿加成要分开理解：最高竿也能手动钓1条，1级普通期望4.4币/条，8级6.25币/条，与50条批量同倍率。后文候选最优可以手动单条，代价是操作次数更多；这不是免费竿1条。')
    p('### 2. 一天和一期：免费鱼饵、付费鱼饵与操作节奏')
    p('每天先完成其他任务290XP、领登录2饵，再把可用饵钓完；钓1/5/10/20条分别完成每日10/50/100/200XP任务。BP每100XP一级，免费饵和付费饵只按已到等级领取，购买付费BP后可补领已完成等级；不在首日预领整期64免费饵或275付费BP饵。新鱼返饵钓到才给，存钱罐20鱼、成就各门槛到达后才能买。')
    p('一般路线采用P2两期2997人期最终竿档权重，缺饵先补计划鱼竿，再BP/罐、其他包从低价买；每日累计支出上限为99.93美元×天数/7取整到美分，这是匀速预算假设。优化路线允许首日买竿，在102条策略中筛选本期总币最多的一条；两者整期预算上限同为$99.93，实际花费不同。两组均100%成功、不限制操作时间，不含榜奖与商店支出。')
    p('一般的目标竿档权重：不买付费竿42.71%、×5竿40.51%、×10竿8.81%、逐档最高竿7.97%；每次按当时已购竿批量1／5／10／50，余饵不足时按剩余量钓。它是四类人的加权，不能把某一条代表轨迹的操作方式说成所有一般玩家。')
    rows=[]
    for label,key in [('一般路线','general'),('候选最优路线','optimal')]:
        z=d[key];day=z['daily'][0]
        rows.append([label,f"${z['cash_cents']/100:.2f}",f"{day['fish']:.1f}条／{day['actions']:.1f}批",f"{z['fish']:.1f}条／{z['actions']:.1f}批",f"{z['rounds']:.2f}轮",f"{z['shadow_ordinary']:.1f}币",f"{z['ordinary']:.1f}＋{z['base']:.1f}＋{z['completion']:.1f}＝{z['coin']:.1f}币"])
    table(['7天路线','实际平均现金','首日鱼数／操作','整期鱼数／操作','集齐轮数','同批鱼只按Point卖的普通对照','50%建议：普通＋基础＋集齐'],rows)
    p('普通对照与三目标路线共用同一批鱼：目标路线的推进鱼不再领普通售价，所以不能把普通对照与完整三目标奖相加。两行是独立模拟均值，下面代表轨迹只用于看结算节奏，不冒充平均轨迹。')
    p('候选最优怎么买：'+policy_text(d['optimal_policy']).replace('缺饵才补，够本目标鱼币即停。','缺饵才补；按当日已解锁供给钓完，整期不超过$99.93。'))
    for label,key in [('一般路线','general'),('候选最优路线','optimal')]:
        table([label+'·日','登录＋免费BP饵','首次新鱼返饵','当日到账付费饵','当日现金','成功鱼／批','集齐轮','当日鱼币','日末余饵'],[
            [i+1,f"{z['login_bait']:.1f}＋{z['free_bp_bait']:.1f}",f"{z['rebate_bait']:.1f}",f"{z['paid_bait']:.1f}",f"${z['cash_cents']/100:.2f}",f"{z['fish']:.1f}／{z['actions']:.1f}",f"{z['rounds']:.2f}",f"{z['coin']:.1f}",f"{z['stock']:.1f}"] for i,z in enumerate(d[key]['daily'])])
    p('### 3. 命中第一、第二、第三种，分别要等多少条')
    table(['路线','首轮第1种','首轮第2种','首轮第3种＝首轮集齐','所有已到达轮（含首轮）：第1种／第2种／第3种（从该轮开始累计）','集齐到达率'],[
        [label]+[f"{w['first_round_mean']:.2f}条" for w in d[key]['waits']]+['／'.join(f"{w['mean_fish_among_reached']:.2f}条" for w in d[key]['waits']),f"{d[key]['waits'][2]['reach_rate']:.1%}"] for label,key in [('一般','general'),('候选最优','optimal')]])
    p('第一／第二／第三指第几个不同目标被打勾，不是固定鱼名的排列。批量时同一批可以打勾多个，所以多个位置可能落在同一结算点；批内余鱼不投入下一轮。所有轮等待统计只对期内已到达该位置的轮求均值，期末没到达的轮属于右删失，不能当作无限鱼饵下的无条件均值；首轮全部样本到达，单独列出避免只看已完成轮误判。')
    p('### 4. 逐批收益曲线：目标反馈落在哪一次结算')
    p('每条代表轨迹按“总鱼币最接近本组中位数、并列取样本序号最小”选取，不挑看起来最顺的曲线。图画首日每批的累计鱼币，蓝线是50%整数建议、灰线是同批鱼只按Point出售；金色标出首轮命中与集齐。图后表列前12批，并补齐首轮集齐所在批。完整7日逐批数据内嵌单文件，原始CSV归档在本节数据目录。')
    for label,key in [('一般路线','general'),('候选最优路线','optimal')]:
        rep=d['representatives'][key];p('#### '+label+' · 首日代表轨迹')
        p('这条样本的规则：'+policy_text(rep['policy']).replace('缺饵才补，够本目标鱼币即停。','缺饵才补，按每日到账的供给和预算执行。'))
        p('这条样本7日实付：'+ '＋'.join(f"{z['name']}×{z['n']}" for z in rep['purchases'])+f"＝${rep['stats']['cash_cents']/100:.2f}；只是单条样本，不是整组平均现金。")
        p('<div class="table-wrap experience-chart">'+chart(rep,label)+'</div>')
        rows=rep['batches'];chosen=rows[:12]
        for z in rows:
            if z['round_number']==1 and z['new_targets'] and z not in chosen:chosen.append(z)
        chosen=sorted(chosen,key=lambda z:z['action'])
        table(['日／批','本批等级／鱼数','累计鱼数','目标反馈','普通鱼币','基础币','集齐币','本路线累计币','普通对照累计币'],[
            [f"D{z['day']}／{z['action']}",f"L{z['level']}／{z['batch']}条",z['fish_after'],
             (f"第{z['first_new_order']}～{z['last_new_order']}种打勾"+('，本轮集齐' if z['round_complete'] else '')) if z['new_targets'] else '本批未推进目标',
             z['ordinary'],z['base'],z['completion'],z['coin_cumulative'],z['shadow_cumulative']] for z in chosen])
    p('### 5. 再看50%建议：奖励相当于平常钓几条')
    p('以下是体验比较用的整数建议，**不是最终定数**。整轮68／135／270预算沿用；稀有与传说基础合计／集齐精确各50%，史诗135无法整数对半，暂列基础67、集齐68（49.63%／50.37%）供评审，不能称史诗单轮精确50%。稀有基础34分成11、11、12，1币尾差归第三种基础奖。')
    prop=d['proposal']
    table(['奖励档','三次基础命中（鱼币）','基础合计／集齐额外','基础参考美元合计／集齐参考美元','每次基础≈普通鱼条数（1级→8级）','集齐奖≈普通鱼条数（1级→8级）','最高竿集齐奖／普通50条批次（1级→8级）'],[
        [name,f"{prop['first_two'][i]}＋{prop['first_two'][i]}＋{prop['last_base'][i]}",f"{prop['base_total'][i]}／{prop['completion_extra'][i]}",
         f"${prop['base_total'][i]*unit:.4f}／${prop['completion_extra'][i]*unit:.4f}",
         f"{prop['first_two'][i]/2.2:.1f}～{prop['last_base'][i]/2.2:.1f}条 → {prop['first_two'][i]/3.125:.1f}～{prop['last_base'][i]/3.125:.1f}条",
         f"{prop['completion_extra'][i]/2.2:.1f} → {prop['completion_extra'][i]/3.125:.1f}条",
         f"{prop['completion_extra'][i]/(50*2.2):.1%} → {prop['completion_extra'][i]/(50*3.125):.1%}"] for i,name in enumerate(['稀有','史诗','传说'])])
    p('等效条数按同一鱼竿、取整前的普通期望比较，所以倍率相消；它衡量奖励大小，不是实际凑目标所需鱼数。单条实际显示仍按本批统一结算取整；曲线和逐批表已经使用实际取整口径。稀有例：海蚌11、海星11、鲭鱼基础12＋集齐34＝46，整轮68；不再加三条普通鱼售价。')
    p('### 结论（供用户看体验后定数）')
    g=d['general'];o=d['optimal']
    p(f"1. 普通鱼期望由1级2.20币/条升到8级3.125币/条（鱼竿前）；不能把×50批量收益直接当成单条收益，也不能把判定区当成功概率。\n\n2. 一般首轮约第{g['waits'][0]['first_round_mean']:.2f}／{g['waits'][1]['first_round_mean']:.2f}／{g['waits'][2]['first_round_mean']:.2f}条打勾；候选最优用前置鱼竿的辅助道具，首轮约1／2／3条即完成，早期体验差异首先来自道具与操作路径。\n\n3. 按相同$99.93上限，7天一般约{g['rounds']:.2f}轮、实际${g['cash_cents']/100:.2f}；候选最优约{o['rounds']:.2f}轮、实际${o['cash_cents']/100:.2f}，但需约{o['actions']:.0f}次操作，对比一般约{g['actions']:.0f}次；这是收益优化情景，不是轻松程度最优。\n\n4. 50%建议下，稀有集齐奖约等于普通钓11～15条，手动反馈可辨；放进最高竿50条结算，仅约为普通一批的22%～31%，价值反馈会被整批收入稀释，建议独立展示集齐奖励后再决定是否改金额。\n\n5. 先保留现有整轮预算供体验评审，三目标只列50%建议；135币的1币尾差和最终金额等用户看过后再定，17:18旧成本不得当成本次建议的兑换报价。")
    p('<details><summary>模拟条件与可复算边界</summary>')
    for s in d['conditions']:p('- '+s)
    p('</details>')
    return '\n'.join(lines)


def html_section():
    return markdown.markdown(md_section(),extensions=['tables','fenced_code'])

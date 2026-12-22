from collections import Counter
from decimal import Decimal as D
from html import escape
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parent
NAMES = {'fish':'钓鱼大师', 'box':'黑五福箱', 'dig':'深渊探宝', 'voyage':'航海之路 P3'}
METRICS = {'fish':'钓鱼积分', 'box':'开箱数', 'dig':'耗铲量', 'voyage':'耗罗盘量'}
WINDOWS = {'fish':'11-25 至 11-26', 'box':'11-13 至 11-14', 'dig':'11-23 至 11-24', 'voyage':'11-25 至 11-26'}


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf8'))


def money(n):
    return f'${D(n):,.2f}'


def money_range(lo, hi):
    return money(lo) if D(lo)==D(hi) else f'{money(lo)}–{money(hi)}'


def roi(lo, hi):
    return f'{D(lo):.2f}×' if D(lo)==D(hi) else f'{D(lo):.2f}–{D(hi):.2f}×'


def pct(n, base):
    return f'{D(n)*100/D(base):.1f}%'


def panel(data, key, mode):
    rows=[]
    tr=[]
    axis=''.join(f'<span style="left:{D(x)*100/13:.5f}%">{x}×</span>' for x in (0,3,6,9,12))
    for k, name in NAMES.items():
        x=data[k][mode]
        lo,hi=D(x['roi_low']),D(x['roi_high'])
        label=roi(lo,hi)
        style=f'--lo:{lo*100/13:.5f}%;--hi:{hi*100/13:.5f}%'
        ext='<span class="extension"></span>' if lo!=hi else ''
        rows.append(f'<div class="chart-row {k}"><span class="chart-name">{name}</span>'
                    f'<div class="rail" style="{style}" aria-hidden="true"><span class="bar"></span>{ext}</div>'
                    f'<span class="chart-value">{label}</span></div>')
        tr.append(f'<tr class="{k}"><td>{name}</td><td class="num">{x["players"]}</td>'
                  f'<td class="num">{money(x["spend"])}</td>'
                  f'<td class="num">{money_range(x["reward_low"],x["reward_high"])}</td>'
                  f'<td class="num"><b>{label}</b></td></tr>')
    note=('挖孔条纹表示自选箱五个选项造成的估值区间。' if key=='all' else
          '实付 $50 ≤ 金额 < $150。各玩法只有 4–10 人，仅用于看方向。条纹为估值区间。')
    hidden='' if key=='all' else ' hidden'
    return (f'<div role="tabpanel" id="panel-{key}" aria-labelledby="tab-{key}"{hidden}>'
            f'<div class="chart" aria-label="四玩法核心奖励 ROI">'
            f'<div class="chart-row" aria-hidden="true"><span></span><div class="chart-axis">{axis}</div><span></span></div>'
            f'{"".join(rows)}</div><p class="chart-note">{escape(note)}</p>'
            '<div class="table-wrap"><table class="core-table"><thead><tr><th>玩法</th><th>人数</th>'
            '<th>活动实付</th><th>核心奖励</th><th>ROI</th></tr></thead>'
            f'<tbody>{"".join(tr)}</tbody></table></div></div>')


def details(data):
    all_sections=[]
    for k,name in NAMES.items():
        rows=[]
        for r in data[k]['detail']:
            lo,hi,paid=map(D,(r['reward_low'],r['reward_high'],r['spend']))
            rows.append(f'<tr><td>{r["rnk"]}</td><td class="num">{escape(r["server"])} / {escape(r["uid"])}</td>'
                        f'<td class="num">{r["usage"]:,}</td><td class="num">{money(paid)}</td>'
                        f'<td class="num">{money_range(lo,hi)}</td><td class="num">{roi(lo/paid,hi/paid)}</td></tr>')
        note=f'{WINDOWS[k]}，北京时间 08:00 起的前 24 小时 · 共同 82 服。'
        if k=='fish':
            note+='这里不含上一份钓鱼表里的免费战令、拼图、榜奖。'
        all_sections.append(f'<details id="detail-{k}"><summary>{name} · 前 20</summary><div class="detail-body">'
                            f'<p>{note}</p><div class="table-wrap" tabindex="0" aria-label="逐人明细，窄屏可左右滚动">'
                            f'<table class="detail-table"><thead><tr><th>序位</th><th>服 / 玩家 ID</th><th>{METRICS[k]}</th>'
                            '<th>活动实付</th><th>核心奖励价值</th><th>ROI</th></tr></thead>'
                            f'<tbody>{"".join(rows)}</tbody></table></div></div></details>')
    return ''.join(all_sections)


def explanation(data):
    def assets(k):
        er={}
        for player in data[k]['detail']:
            for i in player['items']:
                a=er.setdefault(i['asset'],[0,D(0),D(0)])
                a[0]+=i['qty']; a[1]+=D(i['known_usd_low'] or 0); a[2]+=D(i['known_usd_high'] or 0)
        return er

    va,da=assets('voyage'),assets('dig')
    def entry_sources(mode):
        inp=Counter(); mixed=eligible=used=0
        for r in read(f'{mode}_entry_sources.json'):
            if r['change_type']=='1':
                inp[r['reason_id']]+=r['qty']
                if r['reason_id']=='buy_gift':
                    if r['reason_sub_id'] in ('800055','800056','800057'):
                        mixed+=r['qty']
                    else:
                        eligible+=r['qty']
            else:
                used+=r['qty']
        assert used==sum(x['usage'] for x in data[mode]['detail'])
        assert eligible+mixed==inp['buy_gift']
        return inp, mixed, eligible, used
    vi,vm,vp,vu=entry_sources('voyage')
    di,dm,dp,du=entry_sources('dig')
    assert va['52003'][0]==543 and da['52003'][0]==613 and da['8501003'][0]==307
    assert (vu,vp,vm,du,dp,dm)==(9454,1735,100,18431,5812,180)
    def line(label, cost):
        return f'<li><span>{label}</span><b class="num">{cost}</b></li>'
    vlines=[line('万能传奇信物 · 543 个',money(va['52003'][1])),
            line('英雄装备材料袋 · 4,415 个',money(va['165905'][1])),
            line('高级木板 · 4,053 个',money(va['55100'][1]))]
    dlines=[line('万能传奇信物 · 613 个',money(da['52003'][1])),
            line('深海自选箱 · 307 个',money_range(*da['8501003'][1:])),
            line('传奇技能书与神秘金属',money(da['19003'][1]+da['55101'][1]))]
    vs=sum(va[i][1] for i in ('52003','165905','55100'))
    ds=da['52003'][1]+da['8501003'][1]
    return f'''<div class="why-grid">
    <article class="why-card voyage"><h3>航海之路 <span class="num">12.01×</span></h3>
    <p class="sub">11-25 至 11-26 · 北京时间 08:00 日切 · 82 服</p>
    <p class="call">信物、装备材料袋和高级木板三项合计 {money(vs)}，占已估价值 {pct(vs,data['voyage']['all']['reward_low'])}。信物既来自掷骰产出，也来自里程碑。</p>
    <ul class="break">{''.join(vlines)}</ul>
    <p class="basis"><b>入场道具能继续滚。</b> 首日消耗 {vu:,} 枚罗盘，专属礼包直发 {vp:,} 枚。同窗另到账战令 {vi['activity_battle_pass_score_reward']:,} 枚、航海掉落 {vi['activity_voyage_reward']:,} 枚、活动奖励 {vi['activity_reward']:,} 枚，节日混合礼包另给 {vm:,} 枚。</p></article>
    <article class="why-card dig"><h3>深渊探宝 <span class="num">9.10–9.78×</span></h3>
    <p class="sub">11-23 至 11-24 · 北京时间 08:00 日切 · 82 服</p>
    <p class="call">万能传奇信物加深海自选箱，约占可估奖励的八成。自选箱是玩家已经拿到的奖励，价格区间只对应五选一，不把开箱后物品再算一份。</p>
    <ul class="break">{''.join(dlines)}</ul>
    <p class="basis"><b>铲子主要靠多路补给。</b> 首日耗铲 {du:,} 把，专属礼包直发 {dp:,} 把。同窗战令到账 {di['activity_battle_pass_score_reward']:,} 把、活动奖励 {di['activity_reward']:,} 把，玩法本身还返了 {di['dig_keys_reward']:,} 把，节日混合礼包另给 {dm:,} 把。</p></article>
    </div><p class="limit">到账来源是流量，不等于每一枚罗盘或每一把铲都能追到具体消耗。战令到账含免费与付费线路，不等于免费。高 ROI 说明这批玩家用当日专属支出带出的实领奖励多，不能把全部回报归因为当天购买，也不能据此判定整期投放偏高。</p>'''


data=read('comparison.json')
assert set(data)==set(NAMES) and all(len(m['detail'])==20 for m in data.values())
template=(ROOT/'report.template').read_text(encoding='utf8')
for tag,content in {'PANELS':panel(data,'all','all')+panel(data,'band','spend_50_to_150'),
                    'WHY':explanation(data),'DETAILS':details(data)}.items():
    key=f'@@{tag}@@'
    assert template.count(key)==1
    template=template.replace(key,content)
assert '@@' not in template
(ROOT/'黑五首日_四玩法ROI对比报告.html').write_text(template,encoding='utf8')

"""同源生成兑换所需美元章节、表格列与购包明细。"""
from pathlib import Path
import json
import markdown

ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json'

def load():return json.loads(MODEL.read_text(encoding='utf-8'))

def row_for(amount,data=None):
    data=data or load()
    return next(z for z in data['rows'] if z['goal_kind']==0 and z['coin_target']==int(amount))

def money(stat):
    if stat.get('mean_cash_usd') is None:return '当前限购样本未达'
    text=f"约${stat['mean_cash_usd']:.2f}"
    if stat['reach_rate']<1:text+=f"（仅{stat['reach_rate']:.1%}样本达成；条件均值）"
    return text

def pair(amount,data=None):
    z=row_for(amount,data)
    return money(z['optimal']),money(z['general'])

def policy_text(p):
    rod=['不买竿','购买×5竿$4.99','按$4.99→$19.99买到×10竿','直接全购竿$49.99','按$4.99→$19.99→$49.99逐档买满'][p[0]]
    timing='先购竿，用赠饵与免费饵开钓' if p[4] else '先用免费，缺饵才买竿或其他包'
    order=['可买礼包按鱼饵/USD选效率高者','其余包按低价到高价，同价先成就','单位效率优先，同效率偏大包','先BP、罐，其他可解锁成就/补给按低价到高价'][p[2]]
    operation='手动1条' if not p[1] else '按已购竿上限批量钓'
    aid='辅助优先当前目标，随后补新鱼' if p[3] else '辅助优先未收集的稀有新鱼'
    return f'{timing}；{rod}；{order}；{operation}；{aid}。缺饵才补，够本目标鱼币即停。'

def portfolio_text(p):
    if not p['purchases']:return '仅免费供给，$0'
    parts=[f"{z['name']}×{z['count']}" for z in p['purchases']]
    return '＋'.join(parts)+f"＝${p['cash_usd']:.2f}（占达成样本{p['fraction_of_reached']:.1%}）"

def md_section(data=None):
    data=data or load()
    m=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
    lines=[]
    def p(text):lines.append(text+'\n')
    def table(head,rows):
        lines.append('| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |')
        for row in rows:lines.append('| '+' | '.join(str(x).replace('|','／').replace('\n','；') for x in row)+' |')
        lines.append('')
    p('## 8. 兑换预期美元：最优路径与一般路径')
    p('**17:18历史成本，非50%建议报价。** 用户17:21要求先看“钓鱼体验曲线”再定最终数值；本节沿此前2/5/10基础＋62/120/240集齐的历史模型保留，待最终金额选定后再重算，不能把下面美元数字套到50%建议。')
    p('每档从零余额独立计算“取得足够鱼币”的整包现金；不把鱼币按固定美元单价换算，也不把两行免费供给重复相加。期望不是每个玩家的固定账单，下面同时给中位/P90和购包示例。已按17:18用户口径重算：单条命中2/5/10币，集齐另给62/120/240币；整轮68/135/270币不变，但未完成轮小奖减少，不能沿用旧兑换成本。')
    p('当前有效鱼竿包、BP、存钱罐和补给主要投鱼饵，不直接打包鱼币；本节计算“买包取得鱼饵→钓鱼产币→兑换商品”的完整现金。两条路径均按100%成功钓获，判定区不当作胜率；真实失败耗饵、少登录或任务未满会提高成本，尚未作行为预测。')
    p('**2800币是新制作的皮肤互动道具，已不是英雄皮肤本体。**英雄皮肤仅最高档鱼竿/全购获得，全购现金$49.99；互动兑换成本不自动包含拥有皮肤的成本，具体使用前置由互动内容窗口定义。')
    p('### 两条路径怎么算')
    table(['路径','购买和操作规则','能声称什么'],[
      ['最优路径（本次候选策略内）','比较102条合法策略：是否买竿/全购或逐档、先买或免费耗尽后买、鱼饵/USD或低价优先、手动1条或批量、辅助补目标或新鱼；先比较384样本均值，再对选定策略用独立2048样本估计成本。','是已比较策略内最低样本期望，不是全局理论最优，也不是逐轨迹看见未来再选最低。省钱可用手动单条，不限制操作时间。'],
      ['一般路径（P2竿档迁移情景）','先免费；按P2最终竿档分布决定不买/×5/×10/逐档满竿。缺饵先BP、罐，再可解锁成就与补给按价从低往高，同价先成就；使用已购竿批量和辅助补新鱼。','明确的非优化购包脚本，按历史分布加权；不是P2真实订单序列，也不是X3实际行为预测。'],
    ])
    p('免费先计7天登录14饵＋满免费BP50饵，再计钓到新鱼后才发的首次返饵（最多196）。**成就礼包需要付费**，不当免费；图鉴免费卡与已购买成就卡只在“20张满级”联合目标中抵缺卡，不抵现金。所有路线都按解锁和限购逐步购买，赠送的钻石/VIP点不从账单中扣除。榜奖不保证、其他活动累充未核，不预支它们。')
    p('### 重点兑换档：需要多少币、预计花多少美元')
    focus=[('第一张低价纪念卡',320),('单张800币档纪念卡',800),('低价3张纪念卡合计',960),('新皮肤互动道具',2800),('连续兑换前8张卡',4960),('商店10张卡全部',6560),('前8张卡＋互动',7760),('商店10张卡＋互动',9360)]
    rows=[]
    for name,amount in focus:
        z=row_for(amount,data);a=z['optimal'];b=z['general']
        rows.append([name,amount,money(a),money(b),f"O{z['optimal_policy_id']:02d}",f"${a['p50_cash_usd']:.2f}／${a['p90_cash_usd']:.2f}" if a['mean_cash_usd'] is not None else '样本未达'])
    table(['兑换目标','需要鱼币','最优期望总花费','一般期望总花费','最优路线编号','最优现金P50／P90'],rows)
    z=row_for(320,data)
    p(f"例如320币：最优情景约{z['optimal'].get('free_rate',0):.1%}样本完全免费达到；极少数需补包，所以期望不是硬写$0。每行都先使用该行自己的免费预算；不能把各行平均花费相加当合购价。表中9360币是买足10张后再换互动的预算；满级后禁兑仍生效。")
    p('### 满级纪念卡：不能只看4960币')
    rows=[]
    for z in data['rows']:
        if z['goal_kind']:
            rows.append([z['goal'],money(z['optimal']),money(z['general']),f"O{z['optimal_policy_id']:02d}"])
    table(['联合目标','最优期望总花费','一般期望总花费','最优路线'],rows)
    p('联合目标在每个时点检查：图鉴卡＋已经付费购得的成就卡＋可兑卡≥20；商店最多10张，缺口大于10就继续推进图鉴/成就。需要的鱼币按先买320档最多3张，再买800档最多7张计算。另一联合目标再加2800币互动，同一钱包只扣一次。两目标期望若接近，是成就/收集门槛主导、达标时余币已够，不是漏算互动。')
    p('### 纪念卡连续兑换各档（不含其他消费）')
    table(['累计兑换卡数','累计鱼币','最优期望美元','一般期望美元'],[[n,320*min(3,n)+800*max(0,n-3),*pair(320*min(3,n)+800*max(0,n-3),data)] for n in range(1,11)])
    p('### 其他商店主要档位：每份独立兑换')
    rows=[]
    for z in m['exchange']:
        name=z['x3_name']
        if name.startswith(('TXT_','Text_')):name=f"道具{z['x3_item']}（名称待接入）"
        a,b=pair(z['x3_price'],data)
        rows.append([z['id'],name,z['x3_quantity'],z['x3_price'],z['x3_limit'],a,b])
    table(['兑换行','每份所得','数量','所需币','全期限购','最优期望美元','一般期望美元'],rows)
    p('100000币主城档在本次有限购、无榜奖、无初始库存的策略样本中未达到，不写一个虚构美元保证价。若要依赖日榜发币，必须另列实际名次与奖励条件，不能默认人人拿榜奖。')
    p('### 这两条路径分别怎么买')
    ids=sorted({z['optimal_policy_id'] for z in data['rows'] if z['optimal']['mean_cash_usd'] is not None})
    table(['最优路线编号','可执行规则'],[[f'O{i:02d}',policy_text(data['policies'][i])] for i in ids])
    for name,amount in focus[:4]:
        z=row_for(amount,data)
        p('#### '+name+'：'+str(amount)+'币')
        p('最优规则：'+policy_text(z['optimal_policy']))
        p('最优常见整包组合：'+('；'.join(portfolio_text(v) for v in z['optimal']['portfolios']) or '当前限购样本未达'))
        p('一般路径常见整包组合：'+('；'.join(portfolio_text(v) for v in z['general']['portfolios']) or '当前限购样本未达'))
    p('### 每一档的购包明细与抽样范围')
    p('下面每档都列策略与达成样本中最常见的三种购包组合；组合是示例，不等同平均账单。达到目标即停，所以实际有人少买或多买一个包。最优均值的±范围仅是蒙特卡洛均值的95%近似抽样误差，不包含真实命中率、任务完成率与行为差异。')
    for z in data['rows']:
        lines.append('<details><summary>'+z['goal']+' · '+money(z['optimal'])+' / '+money(z['general'])+'</summary>\n')
        p('最优：'+policy_text(z['optimal_policy']))
        a=z['optimal'];b=z['general']
        if a['mean_cash_usd'] is not None:p(f"最优：均值${a['mean_cash_usd']:.2f}，均值抽样误差约±${1.96*a['mean_mc_se_usd']:.2f}，现金P50/P90=${a['p50_cash_usd']:.2f}/${a['p90_cash_usd']:.2f}，样本达成率{a['reach_rate']:.1%}。")
        p('最优组合：'+('；'.join(portfolio_text(v) for v in a['portfolios']) or '未达到'))
        if b['mean_cash_usd'] is not None:p(f"一般：均值${b['mean_cash_usd']:.2f}，现金P50/P90=${b['p50_cash_usd']:.2f}/${b['p90_cash_usd']:.2f}，样本达成率{b['reach_rate']:.1%}。")
        p('一般组合：'+('；'.join(portfolio_text(v) for v in b['portfolios']) or '未达到'))
        lines.append('</details>\n')
    p('### 一般路径的P2依据')
    basis=data['general_basis'];weights=basis['mapped_weights']
    table(['P2付费参与者最终最高竿档','映射到本次X3路线','两期合计占比'],[['未买付费竿','不买竿',f'{weights[0]:.2%}'],['P2 2/3级竿','X3 ×5',f'{weights[1]:.2%}'],['P2 4/5级竿','X3 ×10，逐档买',f'{weights[2]:.2%}'],['P2 6级竿','X3最高竿，逐档买',f'{weights[3]:.2%}']])
    p('来源：既有春节1417、深海1580名钓鱼付费参与者，共2997人期，可能跨期重复，不称2997独立玩家。最终竿档边际分布不能恢复真实购买先后；因此本节明确采用规则化顺序。P2档位6→X3三档的映射是本次比较假设，不当成X3实测分群。')
    p('复算：`python -X utf8 tools/exchange_cost_20261109.py`，输出`收口_20261109/兑换美元成本/兑换美元成本_模型.json`；随后运行`render_closeout_20261109.py`生成同源MD和分页HTML。本节仅补兑换成本，不修改礼包/鱼币/商店配置。')
    text='\n'.join(lines)
    start=text.index('### 重点兑换档：')
    end=text.index('### 满级纪念卡：')
    focus=text[start:end]
    text=text[:start]+text[end:]
    insert=text.index('### 两条路径怎么算')
    return text[:insert]+focus+text[insert:]

def html_section(data=None):
    return markdown.markdown(md_section(data),extensions=['tables','fenced_code','md_in_html'])

if __name__=='__main__':
    s=md_section()
    (MODEL.parent/'兑换预期美元_说明.md').write_text(s,encoding='utf-8')
    print('exchange cost section generated',len(s))

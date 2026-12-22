import json,sys,html,collections
sys.stdout.reconfigure(encoding='utf-8')
A=json.load(open('ana.json',encoding='utf-8'))
CS=json.load(open('coinsum.json',encoding='utf-8'))
BAL=json.load(open('bal.json',encoding='utf-8'))
SQL_BASE=open('base_sql_example.sql',encoding='utf-8').read().strip()
OUT_DIR=sys.argv[1]
NAMES={'90':'周年W1 月下定心(90)','85':'周年W2 星海私宴(85)','87':'周年W3 周年私誓(87)','91':'周年W4 黑潮旗舰(91)','93':'万圣P1 绯月假面(93)','94':'万圣P2 南瓜夜咒(94)','95':'万圣P3 花冠归途(95)*','96':'万圣P4 月蚀猎场(96)*'}
ORDER=['90','85','87','91','93','94','95','96']
AO={'90':'101348','85':'101349','87':'101350','91':'101351','93':'101353','94':'101354','95':'101355','96':'101356'}
RO=['超R','大R','中R','小R','非R']
CH=['阶段奖','成就礼包','拼图终奖','集市主档','集市尾档']
def f1(x): return f"{x:,.1f}" if isinstance(x,float) else f"{x:,}"
def pc(a,b): return f"{a/b*100:.1f}%" if b else '-'
md=[]; H=[]
def both(s_md, s_html=None):
    md.append(s_md)
    if s_html is not None: H.append(s_html)
def table(head,rows):
    m='| '+' | '.join(head)+' |\n|'+'---|'*len(head)+'\n'+'\n'.join('| '+' | '.join(str(c) for c in r)+' |' for r in rows)
    h='<div class="tw"><table><thead><tr>'+''.join(f'<th>{html.escape(str(c))}</th>' for c in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{html.escape(str(c))}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
    md.append(m); H.append(h)
COL=['var(--c1)','var(--c2)','var(--c3)','var(--c4)','var(--c5)','var(--c6)','var(--c7)']
def stack_svg(title,labels,series_names,data,pct=True,unit=''):
    # data[i][j] for label i, series j
    W=760; rh=26; top=34; left=190; bw=W-left-20
    h=top+rh*len(labels)+40
    s=[f'<figure><figcaption>{html.escape(title)}</figcaption><svg viewBox="0 0 {W} {h}" role="img" aria-label="{html.escape(title)}">']
    for j,n in enumerate(series_names):
        x=left+j*(bw/len(series_names))
        s.append(f'<rect x="{x:.0f}" y="6" width="12" height="12" fill="{COL[j%7]}"/><text x="{x+16:.0f}" y="16" class="lg">{html.escape(n)}</text>')
    for i,lab in enumerate(labels):
        y=top+i*rh; tot=sum(data[i]) or 1; x=left
        s.append(f'<text x="{left-8}" y="{y+16}" text-anchor="end" class="lb">{html.escape(lab)}</text>')
        for j,v in enumerate(data[i]):
            w=bw*v/tot
            if w<=0: continue
            tip=f'{lab} · {series_names[j]}: {v:,}{unit} ({v/tot*100:.1f}%)'
            s.append(f'<rect x="{x:.1f}" y="{y+3}" width="{w:.1f}" height="{rh-8}" fill="{COL[j%7]}"><title>{html.escape(tip)}</title></rect>')
            if w>34: s.append(f'<text x="{x+w/2:.1f}" y="{y+17}" text-anchor="middle" class="in">{v/tot*100:.0f}%</text>')
            x+=w
    s.append('</svg></figure>')
    H.append(''.join(s))

def vc(t):
    md.append('> 图要点：'+t); H.append('<p class="vc">'+html.escape(t)+'</p>')
WIN={'90':'09-07~10-02','85':'09-16~10-09','87':'09-21~10-16','91':'09-28~10-23','93':'10-19~11-03','94':'10-24~11-02','95':'10-29~（进行中）','96':'11-02~（进行中）'}
def winnote(extra=''):
    t='本章窗口：每张卡用各自的实际获得窗口（首末获得流水日期，见独立核查第三节）：'+'；'.join(f"{c} {WIN[c]}" for c in ORDER)+'。服段：全服，凡在窗口内有流水的服都计入（部署服段以 iGame 为准，本报告未按服段筛选）。'+extra
    md.append('*'+t+'*'); H.append('<p class="k">'+html.escape(t)+'</p>')
# ---------- aggregates for conclusions
tot_h=sum(A[c]['holders'] for c in ORDER)
lv6=sum(A[c]['lvdist']['全部']['lv'][6] for c in ORDER)
lv13=sum(sum(A[c]['lvdist']['全部']['lv'][1:4]) for c in ORDER)
tail_u=sum(A[c]['ex']['tail_buyers'] for c in ORDER); main_u=sum(A[c]['ex']['main_buyers'] for c in ORDER)
ch_sum={k:sum(A[c]['ch'][k]['sum'] for c in ORDER) for k in CH}; allc=sum(ch_sum.values())
n20=sum(A[c]['n20'] for c in ORDER)
mxR=collections.Counter()
for c in ORDER: mxR.update(A[c]['mx_R'])
wex=sum(A[c]['ex']['waste_ex_cards'] for c in ORDER); wexu=sum(A[c]['ex']['waste_ex_users'] for c in ORDER); woth=sum(A[c]['ex']['waste_oth_cards'] for c in ORDER)
pack_u=sum(A[c]['ch']['成就礼包']['users'] for c in ORDER)
mx_ex=sum(A[c]['mx_avg']['集市主档']*A[c]['n20']+A[c]['mx_avg']['集市尾档']*A[c]['n20'] for c in ORDER)/max(1,n20)
mx_comp={k:sum(A[c]['mx_avg'][k]*A[c]['n20'] for c in ORDER)/n20 for k in CH}
tail_sh=[A[c]['ch']['集市尾档']['share_users'] for c in ORDER]; main_sh=[A[c]['ch']['集市主档']['share_users'] for c in ORDER]
card_sh=[A[c]['ex']['coin_card_share'] for c in ORDER]
lowR_sh=[A[c]['ex_byR'][R]['share'] for c in ORDER for R in ['小R','非R'] if R in A[c]['ex_byR']]
hiR_sh=[A[c]['ex_byR'][R]['share'] for c in ORDER for R in ['超R','大R'] if R in A[c]['ex_byR']]
wall=wex+woth
bal_now=sum(x['bal'] or 0 for x in BAL['2026-11-04'])

both('# 大富翁纪念卡：玩家实际集卡路径与等级分布（数据回归）','<h1>大富翁纪念卡：玩家集卡路径与等级分布</h1>')
both('> 只读分析，没改配置。数据截至 **2026-11-05 14:00**（ods 最新分区）。万圣 P3（95）和 P4（96）还在进行中，标 * 的数字以后还会涨。黑五还没开，不在数据里。',
     '<p class="note">只读分析，没改配置。数据截至 <b>2026-11-05 14:00</b>（ods 最新分区）。万圣 P3（95）、P4（96）还在进行中（标 *），数字还会涨。黑五未开。</p>')

concl=[
 f"[→一] **几乎没人练满。** 8 张卡共 {tot_h:,} 人次拿到卡，只有 **{lv6} 人次到 6 级（{pc(lv6,tot_h)}）**；{pc(lv13,tot_h)} 停在 1-3 级。每张卡拿到卡的人里，中位数只有 1-2 张。实际等级来自升级埋点，和「按手里张数算出的应有等级」只差约 1%，所以基本不存在「有卡没点升级」。",
 f"[→二] **卡主要来自集市尾档（1000 币的 3 张）。** 全部发出的卡里，尾档占 **{pc(ch_sum['集市尾档'],allc)}**，阶段奖占 {pc(ch_sum['阶段奖'],allc)}，拼图占 {pc(ch_sum['拼图终奖'],allc)}，集市主档（2500 币）占 {pc(ch_sum['集市主档'],allc)}，成就礼包只占 **{pc(ch_sum['成就礼包'],allc)}**。{min(tail_sh):.0f}-{max(tail_sh):.0f}% 的持卡人买了尾档（最低是卡 91 的 {min(tail_sh)}%），只有 {min(main_sh):.0f}-{max(main_sh):.0f}% 碰过主档。",
 f"[→三] **练满的是付费头部。** 到满级共 {n20} 人次：超R {mxR['超R']}、中R {mxR['中R']}、大R {mxR['大R']}、非R {mxR['非R']}、小R {mxR['小R']}。他们平均每人：阶段奖 {mx_comp['阶段奖']:.1f} + 成就礼包 {mx_comp['成就礼包']:.2f} + 拼图 {mx_comp['拼图终奖']:.1f} + 集市主档 {mx_comp['集市主档']:.1f} + 尾档 {mx_comp['集市尾档']:.1f}。**大约一半的卡靠集市兑换补齐**，尾档 3 张全部买满。",
 f"[→四] **满级后浪费的卡，按张数算六成来自集市，但只集中在少数人身上。** 满级后多拿的卡共 {wall} 张，其中集市兑换 {wex} 张（{pc(wex,wall)}），只涉及 {wexu} 人次；另外 {woth} 张来自阶段奖或礼包。「满级后禁止兑换」能拦住集市这 {wex} 张，阶段奖和礼包那 {woth} 张拦不住。",
 f"[→五] **航海代币不是本期用不完就作废。** 1202 没有活动结束回收，余额会一直留着带到下一期。在买过卡的玩家里，买卡花的币占他们本期集市总花费的 {min(card_sh)}-{max(card_sh)}%；按 R 级看，小R 和非R 是 {min(lowR_sh)}-{max(lowR_sh)}%，超R 和大R 是 {min(hiR_sh)}-{max(hiR_sh)}%。不买卡的币主要花在：限购 1 件的返场皮肤（买的人 100% 买满）、诅咒的龙骸、万能传奇信物、传奇装备宝箱（买满率 36-51%）。如果卡位缩小，多出来的币可能会攒着（11-04 活跃玩家存量约 {bal_now/1e4:,.0f} 万），也可能转去买这些养成商品；本报告没有验证是哪一种。",
 "[→七] **设计和实际差距很大。** 配置上每张卡最多能拿 37 张、满级只要 20 张（见独立核查）；但实际持卡人的中位数只有 1-2 张，到满级的只有约 0.5%。超发的空间只被极少数玩家用到：以超R、中R、大R 为主，也有 7 人次非R。",
]
both('## 结论','<section class="concl"><h2>结论</h2>')
ANC={'[→一]':'s1','[→二]':'s2','[→三]':'s3','[→四]':'s4','[→五]':'s5','[→七]':'s7'}
for x in concl:
    tag=x[:4]; body=x[5:]; a=ANC[tag]
    md.append('- '+body+f'（详见第{tag[2]}章）')
    H.append('<p>'+html.escape(body.replace('**',''))+f' <a href="#{a}">→ 第{tag[2]}章</a></p>')
H.append('</section>')

# ---------- 口径
both('## 口径', '<h2>口径</h2>')
kj=['本案全部口径（服段、窗口、R 级快照、人次与人、满级 138 与 139、余额口径、途径拆分）以同目录 `口径统一.md` 为准，下面只列要点。',
 '服段：全服，不按部署服段筛选。窗口：每张卡取各自的首末获得流水日期，95、96 还在进行中。',
 '满级：「Lv6 埋点」138 人次（第一章）和「累计 ≥20 张」139 人次（第三、六、七章）；差的 1 人次在卡 93，卡够了但没点升级。',
 'R 级：周年四期用 09-03 快照，万圣四期用 10-18 快照。快照有滞后，最长是周年 W4（用到 10-23，约 7 周）。余额：只算活跃玩家，09-03 余额配 09-03 快照，10-18 及以后的余额都配 10-18 快照。']
for x in kj: both('- '+x,'<p class="k">'+html.escape(x)+'</p>')
H.append('<p class="k"><a href="口径统一.md">→ 口径统一.md</a></p>')

# ---------- 1 等级分布
both('## 一、实际等级分布（0-6 级）','<h2 id="s1">一、实际等级分布</h2>'); winnote('满级用「Lv6 埋点」口径。')
rows=[]
for c in ORDER:
    d=A[c]['lvdist']['全部']; n=d['n']
    rows.append([NAMES[c],f"{n:,}"]+[f"{d['lv'][i]:,}（{pc(d['lv'][i],n)}）" for i in range(1,7)]+[d['under']])
both('每张卡拿到卡的人里，各等级人数（括号内是占比）。持卡人至少是 1 级，因为第一次拿卡会自动点亮 1 级，所以 0 级都是 0。「没点升级」= 实际等级低于按张数应有的等级。')
H.append('<p>每张卡持卡人的实际等级（持卡即自动点亮 Lv1，故 0 级为 0）。</p>')
table(['卡','持卡人','Lv1','Lv2','Lv3','Lv4','Lv5','Lv6(满)','没点升级'],rows)
vc('每张卡都是 1-2 级占大多数；6 级在任何一张卡上都不超过 0.6%。越后期的卡 1 级占比越高（90 是 41%，96 是 70%）。')
stack_svg('实际等级分布（占持卡人）',[NAMES[c] for c in ORDER],['Lv1','Lv2','Lv3','Lv4','Lv5','Lv6'],[A[c]['lvdist']['全部']['lv'][1:7] for c in ORDER])
both('### 按 R 级：Lv4 及以上 / 满级 占该 R 级持卡人','<h3>按 R 级：Lv4+ / 满级</h3>')
rows=[]
for c in ORDER:
    r=[NAMES[c]]
    for R in RO:
        d=A[c]['lvdist'].get(R)
        if not d: r.append('-'); continue
        n=d['n']; l4=sum(d['lv'][4:7]); l6=d['lv'][6]
        r.append(f"{n:,}人 · Lv4+ {pc(l4,n)} · 满 {l6}（{pc(l6,n)}）")
    rows.append(r)
table(['卡']+RO,rows)
# R-level full distribution for one representative and aggregate
agg={R:[0]*7 for R in RO}
for c in ORDER:
    for R in RO:
        d=A[c]['lvdist'].get(R)
        if d:
            for i in range(7): agg[R][i]+=d['lv'][i]
both('八张卡合计，按 R 级的等级分布（人次）：','<p>八张卡合计，按 R 级等级分布（人次）：</p>')
table(['R级','持卡人次']+[f'Lv{i}' for i in range(1,7)],[[R,f"{sum(agg[R]):,}"]+[f"{agg[R][i]:,}（{pc(agg[R][i],sum(agg[R]))}）" for i in range(1,7)] for R in RO])
vc(f"满级几乎只出现在超R（{pc(agg['超R'][6],sum(agg['超R']))}）和大R（{pc(agg['大R'][6],sum(agg['大R']))}）；小R 和非R 85% 以上停在 1-2 级。")
stack_svg('按 R 级等级分布（8 卡合计）',RO,['Lv1','Lv2','Lv3','Lv4','Lv5','Lv6'],[agg[R][1:7] for R in RO])

# ---------- 2 集卡路径
both('## 二、玩家通过什么途径集卡','<h2 id="s2">二、集卡途径</h2>'); winnote()
both('「拿到的人」= 从这条途径拿到至少 1 张的人；人均、中位数、P90 都只在这些人里算。','<p>「拿到的人」=该途径≥1张的持卡人；人均/中位/P90 只在这些人里算。</p>')
rows=[]
for c in ORDER:
    for k in CH:
        v=A[c]['ch'][k]
        rows.append([NAMES[c],k,f"{v['users']:,}",f"{v['share_users']}%",f"{v['sum']:,}",v['avg_pos'],v['p50_pos'],v['p90_pos']])
table(['卡','途径','拿到的人','占持卡人','张数合计','人均','中位','P90'],rows)
vc(f"每张卡发出的卡里，集市尾档都是最大头（8 卡合计 {pc(ch_sum['集市尾档'],allc)}）；成就礼包只占 {pc(ch_sum['成就礼包'],allc)}。")
stack_svg('各途径发出的卡张数占比',[NAMES[c] for c in ORDER],CH,[[A[c]['ch'][k]['sum'] for k in CH] for c in ORDER],unit='张')
both('### 成就礼包各档购买人数（第 4 档 $19.99 给 1 张 / 第 5 档 $49.99 给 2 张 / 第 6 档 $99.99 给 3 张；第 1-3 档不给卡）','<h3>成就礼包各档购买人数</h3>')
table(['卡','第4档 $19.99','第5档 $49.99','第6档 $99.99','礼包拿卡人数占持卡人'],[[NAMES[c],A[c]['pack_tiers']['k4'],A[c]['pack_tiers']['k5'],A[c]['pack_tiers']['k6'],f"{A[c]['ch']['成就礼包']['share_users']}%"] for c in ORDER])
both('### 按 R 级：每个持卡人平均从各途径拿到几张','<h3>按 R 级人均张数</h3>')
rows=[]
for c in ORDER:
    for R in RO:
        d=A[c]['byR'].get(R)
        if d: rows.append([NAMES[c],R,f"{d['n']:,}",d['阶段奖'],d['成就礼包'],d['拼图终奖'],d['集市主档'],d['集市尾档'],d['合计'],d['p50'],d['p90']])
table(['卡','R级','持卡人','阶段','礼包','拼图','主档','尾档','合计','合计中位','合计P90'],rows)

# ---------- 3 满级路径
both('## 三、到满级（累计 ≥20 张）的人是怎么凑齐的','<h2 id="s3">三、满级玩家的路径</h2>'); winnote('满级用「累计 ≥20 张」口径。')
rows=[[NAMES[c],A[c]['n20'],' / '.join(f"{R}{A[c]['mx_R'].get(R,0)}" for R in RO),A[c]['mx_avg']['阶段奖'],A[c]['mx_avg']['成就礼包'],A[c]['mx_avg']['拼图终奖'],A[c]['mx_avg']['集市主档'],A[c]['mx_avg']['集市尾档'],A[c]['mx_avg']['合计'],f"{A[c]['mx_ex_share']}%",A[c]['mx_nopay']] for c in ORDER]
table(['卡','满级人数','R级构成','阶段','礼包','拼图','主档','尾档','合计','集市占比','没买礼包的人数'],rows)
vc(f"满级玩家平均每人：阶段奖 {mx_comp['阶段奖']:.1f}、礼包 {mx_comp['成就礼包']:.2f}、拼图 {mx_comp['拼图终奖']:.1f}、集市 {mx_comp['集市主档']+mx_comp['集市尾档']:.1f} 张，集市大约占一半。")
stack_svg('满级玩家的平均张数构成',[NAMES[c] for c in ORDER],CH,[[A[c]['mx_avg'][k] for k in CH] for c in ORDER],unit='张')
both('### 典型路径（满级玩家，集市张数分段合并）','<h3>典型路径</h3>')
allcombo=collections.Counter()
for c in ORDER:
    for k,v in A[c]['combos']: allcombo[k]+=v
rows=[[k,v,pc(v,n20)] for k,v in allcombo.most_common(8)]
table(['路径（阶段奖+礼包+拼图+集市合计）','人次（8 卡合计）',f'占满级 {n20} 人次'],rows)
both('满级玩家的组合很分散，排前 8 的组合只覆盖了约一半。共同点是：阶段奖 6-8 张（拿到 1000 圈以上的节点）+ 买 1-3 档成就礼包（3-6 张）+ 拼图 1 张 + 集市 6-10 张（尾档 3 + 主档 3-7）。',
     '<p class="note">组合很分散；共同骨架＝阶段 6-8 + 礼包 3-6 + 拼图 1 + 集市 6-10（尾档3+主档3-7）。</p>')

# ---------- 4 集市
both('## 四、集市买卡：多少人买、什么时候买、花了多少币','<h2 id="s4">四、集市买卡</h2>'); winnote()
rows=[]
for c in ORDER:
    e=A[c]['ex']
    rows.append([NAMES[c],f"{e['tail_buyers']:,}",f"{e['tail_full']:,}",f"{e['tail_cards']:,}",f"{e['main_buyers']:,}",f"{e['main_cards']:,}",' / '.join(f"{k}:{e['main_dist'].get(k,0)}" for k in ['1-4','5-9','10-14','15-19']),e['waste_ex_users'],e['waste_ex_cards'],f"{e['coin_card_share']}%"])
table(['卡','尾档买的人','尾档买满3张','尾档张数','主档买的人','主档张数','主档张数分布','满级后还买的人','满级后买的张数','买卡币占这些人集市总花费'],rows)
both(f'**买卡时机**：几乎所有人都是先买便宜的尾档（1000 币）。主档 2500 币有 85% 以上的买家只买了 1-4 张。**按张数算，满级后浪费的卡大部分来自集市**：满级后多拿的 {wall} 张里，集市兑换占 {wex} 张（{pc(wex,wall)}）；但按人数算只有 {wexu} 人次，每张卡都只有个位数的人。',
     f'<p>先买尾档（1000）；主档买家 85%+ 只买 1-4 张。满级后多拿的 {wall} 张里，集市占 {wex} 张（{pc(wex,wall)}），但只有 {wexu} 人次。</p>')
both('### 按 R 级：买卡花的币占这些人在本期集市总花费的比例','<h3>按 R 级买卡币占比</h3>')
rows=[]
for c in ORDER:
    rows.append([NAMES[c]]+[f"{A[c]['ex_byR'][R]['share']}%（{A[c]['ex_byR'][R]['n']}人，人均{A[c]['ex_byR'][R]['avg_ex']}张）" if R in A[c]['ex_byR'] else '-' for R in RO])
table(['卡']+RO,rows)

# ---------- 5 代币去向
both('## 五、航海代币在集市里花在哪（参考）','<h2 id="s5">五、航海代币去向（参考）</h2>'); winnote('代币花费按兑换活动 AO 归到对应的期。')
cats=['纪念卡·尾档','纪念卡·主档','外显','养成','玩法道具','资源/加速','已下架/未知']
rows=[]
for c in ORDER:
    v=CS[AO[c]]; rows.append([v['name'],f"{v['total']:,}"]+[f"{v['bycat'].get(k,[0,0])[1]}%" for k in cats])
table(['期','代币花费合计']+cats,rows)
cardcat=[CS[AO[c]]['bycat'].get('纪念卡·尾档',[0,0])[1]+CS[AO[c]]['bycat'].get('纪念卡·主档',[0,0])[1] for c in ORDER]
vc(f'每一期集市里，纪念卡尾档都是代币花费最多的单个商品（占 26-35%）。按大类算，纪念卡（主档加尾档）每期都是最大的一类（占 {min(cardcat):.0f}-{max(cardcat):.0f}%）。第二大类周年四期和万圣 P1 是养成，万圣 P2-P4 是返场皮肤（W2 起每期有一件返场皮肤，占 15-29%）。')
stack_svg('各期集市代币花费结构',[CS[AO[c]]['name'] for c in ORDER],cats,[[CS[AO[c]]['bycat'].get(k,[0,0])[0] for k in cats] for c in ORDER])
both('### 主要商品买满率（平均每个买家买的数量 ÷ 限购；限购 9999 的不算）','<h3>主要商品买满率</h3>')
rows=[]
for c in ['90','93']:
    for t in CS[AO[c]]['top'][:10]:
        rows.append([CS[AO[c]]['name'],t['name'],t['cat'],f"{t['share']}%",t['buyers'],t['price'],t['limit'],t['avg_units'],f"{t['fill']}%" if t['fill'] is not None else '不限'])
table(['期','商品','类别','占花费','买的人','单价','限购','人均买','买满率'],rows)
both('读法：返场皮肤限购 1 件，买的人 100% 买了。其他养成商品的买满率只有 9-50%，**货架本身没被买空**。所以如果卡位缩小，多出来的币可能流向这些养成商品，也可能攒着（本报告没有验证是哪一种）。1202 不会在活动结束时回收（2026-08-25 以来只有 `activity_voyage_reward` 获得和 `activity_exchange` 消耗两种流水）。',
     '<p>返场皮 100% 买满；养成类买满率 9-50%，货架没被买空。1202 无活动结束回收，会留存到下一期。</p>')
rows=[]
for d,v in BAL.items():
    t=sum(x['bal'] or 0 for x in v); rows.append([d,f"{t:,}"]+[f"{next((x['bal'] for x in v if x['rl']==k),0):,}" for k in ['chaoR','daR','zhongR','xiaoR','none']])
table(['日期（活跃玩家余额快照）','1202 存量合计','超R','大R','中R','小R','非R'],rows)

# ---------- 6 改法推演（参考）
both('## 六、改法推演（参考）','<h2 id="s6">六、改法推演（参考）</h2>'); winnote('满级用「累计 ≥20 张」口径。')
both(f'用户已经决定**不砍限购**，改成「卡满级后集市不能再兑换」（代码在另一个窗口做）。按周年和万圣的数据推算，这条规则能拦下 **{wex} 张、{wexu} 人次**的满级后兑换，按主档价估算最多省 {wex*2500:,} 币。阶段奖和礼包在满级后继续发卡的 **{woth} 张**拦不住，这部分要靠满级玩家少拿、或者改发放逻辑来处理。',
     f'<p>用户已定：不砍限购，改「满级后集市禁兑」。按周年+万圣推算可拦下 <b>{wex} 张 / {wexu} 人次</b>满级后兑换（≤{wex*2500:,} 币）；阶段奖/礼包满级后续发的 <b>{woth} 张</b>不受影响。</p>')
both('下面是原来两种砍限购方案的推演，只作参考。前提：玩家买卡愿意花的币 = 他实际在卡上花的币，先买便宜档；表里是 8 卡合计。','<p>原两种砍限购方案推演（仅参考；预算=实际买卡花的币，先买便宜档；8 卡合计）：</p>')
rows=[]
for R in RO+['全部']:
    s=collections.Counter()
    for c in ORDER:
        for k,v in A[c]['sim'].get(R,{}).items(): s[k]+=v
    if not s['n']: continue
    n=s['n']
    rows.append([R,f"{int(n):,}",f"{s['now20']:.0f}",f"{s['o1_20']:.0f}",f"{s['o2_20']:.0f}",f"{s['o1_free']:,.0f}",f"{s['o2_free']:,.0f}",f"{s['coin_card']:,.0f}"])
table(['R级','持卡人次','现状满级','主档19→2 满级','主档5+尾档0 满级','主档19→2 省下的币','主档5+尾档0 省下的币','现状买卡总币'],rows)
both(f'结论：如果砍成上限 5 张，现在 {n20} 人次满级会掉到 13-24 人次（主档19→2 剩 24，主档5+尾档0 剩 13），掉的基本都是超R、中R、大R；如果去掉尾档、主档只留 5 张，小R和非R手里的卡会大幅减少（他们本来主要靠 1000 币的尾档拿卡）。用户选择「不砍限购、满级后禁兑」，对现有的集卡体验影响最小。',
     f'<p class="note">砍到 5 张：满级从 {n20} 人次掉到 13-24，掉的是超R/中R；去尾档会让小R/非R卡量大降。「不砍限购+满级禁兑」对现有体验扰动最小。</p>')

both('## 七、设计 vs 实际','<h2 id="s7">七、设计 vs 实际</h2>')
both('设计侧数字来自同目录 `独立核查_subagent.md`：8 张卡配置的单人上限都是 **37 张**（阶段奖 8 + 礼包 6 + 拼图 1 + 集市 22），满级只要 **20 张**，超出 17 张。',
     '<p>设计侧数字见同目录 <a href="独立核查_subagent.md">独立核查_subagent.md</a>：单人上限 <b>37 张</b>（阶段8+礼包6+拼图1+集市22），满级 <b>20 张</b>，超出 17 张。</p>')
rows=[[NAMES[c],37,20,A[c]['ch']['合计']['p50_pos'],A[c]['ch']['合计']['p90_pos'],A[c]['n20'],pc(A[c]['n20'],A[c]['holders']),A[c]['ex']['waste_ex_cards']+A[c]['ex']['waste_oth_cards']] for c in ORDER]
table(['卡','配置上限','满级需求','实际持卡中位','实际 P90','累计≥20 人数','占持卡人','满级后多拿的张数'],rows)
both(f'读法：配置上每张卡留了 17 张的超发空间，但实际只有极少数玩家用到（以超R、中R、大R 为主，也有 7 人次非R）。满级后实际多拿的卡共 {wall} 张，集中在 {n20} 人次的满级玩家身上。',f'<p>配置每卡超发 17 张，实际只被极少数玩家用到（以超R/中R/大R 为主，也有 7 人次非R）：满级后多拿的卡合计 {wall} 张，集中在 {n20} 人次满级玩家身上。</p>')

# ---------- SQL
both('## 附：SQL','<h2>附：SQL</h2>')
sqls={'持卡人逐人路径（以卡 90 为例，8 张卡分别把 AO、兑换位、礼包号、R 快照日期替换后各跑一次）':SQL_BASE,
'实际等级':"""SELECT user_id, max(TRY_CAST(json_extract_scalar(event_paramter,'$.MemorialCardLevel') AS integer)) lv
FROM v1090.ods_user_event WHERE event_name='MemorialCardLevelUp' AND partition_date>='2026-08-25'
AND json_extract_scalar(event_paramter,'$.MemorialCardID')='90' GROUP BY 1""",
'代币按兑换位和 R 级分（逐个 AO 跑）':"""WITH x AS (SELECT a.user_id, split_part(a.reason_sub_id,'_',2) pos, TRY_CAST(a.change_count AS bigint) amt
 FROM v1090.ods_user_asset a WHERE a.asset_id='Item_1202' AND a.change_type='2' AND a.reason_id='activity_exchange'
 AND a.partition_date>='2026-08-25' AND split_part(a.reason_sub_id,'_',1)='101348'),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='2026-09-03')
SELECT x.pos, COALESCE(rl.rlevel,'none') rl, count(distinct x.user_id) u, sum(x.amt) amt, count(*) tx
FROM x LEFT JOIN rl ON x.user_id=rl.user_id GROUP BY 1,2""",
'代币余额快照':"""WITH b AS (SELECT user_id, TRY_CAST(balance AS bigint) bal FROM v1090.dl_active_user_asset_balance_d WHERE partition_date='2026-11-04' AND asset_id='Item_1202'),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='2026-10-18')
SELECT COALESCE(rl.rlevel,'none') rl, count_if(b.bal>0) holders, sum(b.bal) bal FROM b LEFT JOIN rl ON b.user_id=rl.user_id GROUP BY 1"""}
for k,v in sqls.items():
    md.append(f'**{k}**\n```sql\n{v}\n```'); H.append(f'<details><summary>{html.escape(k)}</summary><pre>{html.escape(v)}</pre></details>')
md.append('\n脚本与中间数据：`C:\\Users\\linkang\\AppData\\Local\\Temp\\dq\\`（base.py / lv.py / coin2.py / bal.py / ana.py / coinsum.py / gen.py），已复制到本目录 `_scripts\\`。')

CSS=""":root{--bg:#fff;--fg:#1d2330;--mut:#5b6474;--bd:#e3e6ec;--card:#f6f7fa;--c1:#3b6fd8;--c2:#2fa37a;--c3:#e0a526;--c4:#d9534f;--c5:#8a5cd1;--c6:#26a5c9;--c7:#9aa3b2}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#14171d;--fg:#e6e9ef;--mut:#9aa3b2;--bd:#2a2f39;--card:#1b1f27}}
:root[data-theme="dark"]{--bg:#14171d;--fg:#e6e9ef;--mut:#9aa3b2;--bd:#2a2f39;--card:#1b1f27}
body{background:var(--bg);color:var(--fg);font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;max-width:1100px;margin:0 auto;padding:16px}
h1{font-size:22px}h2{font-size:18px;margin-top:32px;border-bottom:1px solid var(--bd);padding-bottom:4px}h3{font-size:15px}
.vc{border-left:4px solid var(--c1);background:var(--card);padding:4px 10px;margin:10px 0 4px;font-weight:600}
.concl{background:var(--card);border-left:4px solid var(--c3);padding:8px 16px;border-radius:6px}
.note{color:var(--mut)}.k{color:var(--mut);font-size:13px;margin:2px 0}
.tw{overflow-x:auto}table{border-collapse:collapse;font-size:12.5px;margin:8px 0;min-width:100%}th,td{border:1px solid var(--bd);padding:4px 6px;text-align:left;white-space:nowrap}th{background:var(--card)}
figure{margin:12px 0}figcaption{font-weight:600;margin-bottom:4px}svg{width:100%;height:auto}svg .lb,svg .lg{fill:var(--fg);font-size:12px}svg .in{fill:#fff;font-size:11px}
pre{background:var(--card);padding:8px;overflow-x:auto;font-size:12px}"""
open(OUT_DIR+r'\玩家集卡路径_数据.md','w',encoding='utf-8').write('\n\n'.join(md)+'\n')
open(OUT_DIR+r'\玩家集卡路径_数据.html','w',encoding='utf-8').write(f'<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>纪念卡集卡路径</title><style>{CSS}</style></head><body>'+'\n'.join(H)+'</body></html>')
print('ok',lv6,tot_h,n20,dict(mxR),wex,wexu,woth,{k:round(v/allc*100,1) for k,v in ch_sum.items()},{k:round(v,1) for k,v in mx_comp.items()})

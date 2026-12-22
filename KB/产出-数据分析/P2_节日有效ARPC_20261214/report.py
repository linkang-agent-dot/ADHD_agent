from pre import *
from statistics import median
rows=[];missing=[]
for d,f,r,i in jobs:
 k=d+f
 if not P('data'+k+'.json').exists():missing.append(k);continue
 b=q('pre'+k+('new' if d=='05-25' else ''),'')[0];a=q('data'+k,'')[0]
 start=dt.datetime.fromisoformat(b['st']);end=dt.datetime.fromisoformat(b['en'])
 dt0=start.date()+day*(start.hour>8)
 typ='整期' if abs((end-start).total_seconds()/3600-168)<1 else '首7天' if start.hour==8 else '首个完整日起'
 den,buy,R,p,players,t=[float(a[n]) for n in ('den','buy','revenue','p','players','playdays')]
 D=(t-1)/6;A=R/den/7;E=A*(1+.6*(p-.20618)+.3*(D-.56962))
 assert 0<=D<=1 and 0<=p<=1 and 0<buy<=den
 rows.append([E,f,str(dt0)[5:],typ,A,p,D,t,buy/den,R/buy,int(buy),int(den),int(players),R])
print('missing',missing)
rows.sort(reverse=True)
t=['# P2 节日活动｜有效日均 ARPC','',f'2026 年 {len(rows)} 个七日观察窗，按 X3 已确认的基准和权重试算。金额按美元，综合分沿用美元尺度，不代表预测。','', '## 按玩法看中位数','','|玩法|期数|综合分|基础日均 ARPC|持续付费|持续参与|参与天数|买家渗透|买家七日人均|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
summary=[]
for f in sorted(set(x[1] for x in rows)):
 z=[x for x in rows if x[1]==f]
 e,a,p,d,l,g,b=[median(x[i] for x in z) for i in [0,4,5,6,7,8,9]]
 summary.append((e,f'|{f}|{len(z)}|{e:.3f}|{a:.3f}|{p:.1%}|{d:.1%}|{l:.2f}|{g:.1%}|{b:.2f}|'))
t.extend(s for _,s in sorted(summary,reverse=True))
t+=['','## 逐期排名','','|玩法|起日|窗口|综合分|日均 ARPC|持续付费|持续参与|参与天数|买家渗透|买家人均|买家|游戏付费人数|参与者|收入|','|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for e,f,s,m,a,p,d,l,g,b,u,n,h,r in rows:t.append(f'|{f}|{s}|{m}|{e:.3f}|{a:.3f}|{p:.1%}|{d:.1%}|{l:.2f}|{g:.1%}|{b:.2f}|{u}|{n}|{h}|{r:.2f}|')
t+=['','## 口径与边界','','日均 ARPC = 玩法礼包收入 ÷ 同窗全游戏付费人数 ÷ 7。持续付费按买家计算（七日总额平方 / 每日金额平方和 − 1）/ 6，再按金额加权。持续参与 =（玩法参与者平均操作天数 − 1）/ 6。综合分 = 日均 ARPC × [1 + 0.6 × (持续付费 − 0.20618) + 0.3 × (持续参与 − 0.56962)]。各列中位数独立计算。','','v1041 全服，北京时间 08:00 换日。主道具扣减按玩法原因过滤，订单按成功正金额及混合-节日活动礼包名称归类，不能分离同名重叠活动。开关时点按首次与末次主道具操作估计。首个完整日起表示跳过不足一天的提前记录或首日，长活动仅比首周，不能推断整期。不同项目的服段、礼包归属、玩家结构不同，跨项目结果仅用于定位差异。未覆盖无可靠映射或缺少七个完整日的其他玩法。逐窗查询见同目录 data*.sql。']
P('P2节日活动综合评价.md').write_text('\n'.join(t),encoding='utf8')
print('\n'.join(t[8:8+len(summary)]))

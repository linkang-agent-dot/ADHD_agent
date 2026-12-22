from study import *
from statistics import mean,median
from collections import Counter,defaultdict
xp=next(P('..').glob('X3_一月*'))
z=next(P('..').glob('X3_节日持续*'))
raw=load(z/'raw.json'); lines=load(z/'raw_line.json')
def x(f,name,o,n,k):
 u=defaultdict(Counter)
 for r in lines[f]:
  if r['ln']!=name+'线':continue
  for v in r['s'].split(','):
   d,a=v.split(':')
   if o<=int(d)<o+n and float(a)>0:u[str(r['uid'])][d]+=float(a)
 ids={str(r['uid']) for r in raw[f]['orders'] if o<=int(r['d'])<o+n and float(r['a'])>0}
 assert not u.keys()-ids
 return {i:dict(rev=sum(u[i].values()),pd=len(u[i]),sq=sum(v*v for v in u[i].values())) for i in ids},{str(r['uid']):int(r['days1']) for r in load(xp/(k+'.json')) if int(r['days1'])}
def read(k):return {r['user_id']:r for r in load(k+'.json')}
def stats(m,d,n):
 r=sum(v['rev'] for v in m.values()); b=sum(v['pd']>0 for v in m.values())
 p=sum(v['rev']*(v['rev']**2/v['sq']-1)/(n-1) for v in m.values() if v['rev'])/r
 assert max(d.values())<=n
 return len(m),b,b/len(m),r/b,r/n/len(m),p,sum(v['pd']>1 for v in m.values())/b,len(d),mean(d.values()),len(m.keys()&d.keys())/len(m)
cups={}
for t in ['6','7','10','12']:
 cups['P2 '+t+'月']=read('crosscup'+t),{i:v['nd'] for i,v in read('playcup'+t).items()}
cups['X3 万圣']=x('万圣','猜酒杯',10,5,'万圣9201001')
M={k:read('study'+k) for k in ['xd','xf','xs','p8','p5','pf','ps']}
for k in ['merge','treasure','dig11','mar6','mar10']:M[k]=read('cross'+k)
for k,(m,d) in cups.items():
 for i,v in m.items():v['nd']=d.get(i,0)
 M[k]=m
for k,o,n,f in [('周年挖孔',24,7,'an'),('周年弹珠',10,7,'周年1214'),('万圣弹珠',15,5,'万圣1214')]:
 m,d=x(k[:2],k[2:],o,n,f)
 for i,v in m.items():v['nd']=d.get(i,0)
 M[k]=m
def pair(a,b,both=False):
 l,r=M[a],M[b]; ids=l.keys()&r.keys()
 if both:ids={i for i in ids if l[i]['nd'] and r[i]['nd']}
 def val(m):
  v=[m[i] for i in ids];buy=[j for j in v if j['pd']]
  return [len(buy)/len(v),mean(j['pd']>=2 for j in buy),mean(j['rev'] for j in buy),mean(j.get('nd',0)>0 for j in v),mean(j.get('nd',0) for j in v)]
 return len(ids),val(l),val(r)
pairs=[('p5','pf'),('p8','pf'),('p8','ps'),('xd','xf'),('xd','xs'),('周年挖孔','周年弹珠'),('dig11','mar10'),('merge','treasure'),('X3 万圣','万圣弹珠')]
for t in ['6','10']:
 k='弹珠'+t
 M[k]=read('crossmar'+t+'five')
 d=read('playmar'+t)
 for i,v in M[k].items():v['nd']=d.get(i,{}).get('nd',0)
pairs+= [('P2 6月','弹珠6'),('P2 10月','弹珠10')]
from math import sqrt
out=['# P2 → X3｜Puzzle 的吸引力差在哪？','2026-12-14 · 2026 年活动，金额为美元。','**挖孔和猜酒杯都出现相对消费下降，但玩家停下来的位置不同。** X3 挖孔玩家持续玩，买家也会隔天买，差在付费覆盖和金额。猜酒杯还出现跨日购买弱。不能据此把整个 Puzzle 品类降级。','## 同一游戏里，同一批人怎样分配消费','每行只保留两个窗口内都在游戏付过钱的人，包含两个玩法都没买的人。每格按左 / 右排列。人均消费为窗口内玩法金额除以同批人数，含零。跨日率只看玩法买家至少两天购买。截尾比为剔除两项合计消费最高约 1% 玩家后重新计算的左/右金额比。','|窗口及玩法|同批人数|购买率|买家跨日率|买家人均|同批人均|金额比|截尾比|','|---|---:|---:|---:|---:|---:|---:|---:|']
labels=['P2 5月挖孔 / 6月钓鱼','P2 8月挖孔 / 6月钓鱼','P2 8月挖孔 / 9月老虎机','X3 黑五挖孔 / 钓鱼','X3 黑五挖孔 / 老虎机','X3 周年挖孔 / 弹珠','P2 11月挖孔 / 10月弹珠','P2 9月掉落合成 / 探宝','X3 万圣猜酒杯 / 弹珠','P2 6月猜酒杯 / 弹珠','P2 10月猜酒杯 / 弹珠']
for j,((a,b),label) in enumerate(zip(pairs,labels)):
 n,l,r=pair(a,b)
 ids=M[a].keys()&M[b].keys()
 vals=sorted([(M[a][i]['rev'],M[b][i]['rev']) for i in ids],key=lambda v:(sum(v),v))
 def ratio(v):return sum(t[0] for t in v)/sum(t[1] for t in v)
 out.append(f'|{label} · {7 if j<8 else 5}日|{n}|{l[0]:.1%} / {r[0]:.1%}|{l[1]:.1%} / {r[1]:.1%}|{l[2]:.2f} / {r[2]:.2f}|{l[0]*l[2]:.2f} / {r[0]*r[2]:.2f}|{ratio(vals):.2f}|{ratio(vals[:-round(n*.01)]):.2f}|')
out+=['','**限制为两项都实际消耗过道具的人**，P2 八月挖孔对六月钓鱼仍为 71.2% 对 47.2%（2599 人），X3 黑五为 26.4% 对 35.8%（1974 人）。在 X3 黑五两窗口共同付费的 2079 人中，挖孔和钓鱼人均实际参与 5.48 和 4.99 天，含未参与的零天。','## 猜酒杯单独看五天','核对 X3 ActivityMeta.WineCup.cs，移植自 P2 event_color_guess，逐轮排除颜色、锁定正确杯位。按北京时间 08:00 切日，P2 取既有研究起点连续五天，X3 万圣共五天。实际参与按消耗道具计，免费教学不算。','|活动|游戏付费人数|玩法买家|购买率|买家人均|日均ARPC|持续付费系数|买家跨日率|实际参与人数|人均参与天数|游戏付费群参与率|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for k,(m,d) in cups.items():
 n,b,q,v,a,p,h,c,t,g=stats(m,d,5)
 out.append(f'|{k}|{n}|{b}|{q:.1%}|{v:.2f}|{a:.3f}|{p:.1%}|{h:.1%}|{c}|{t:.2f}|{g:.1%}|')
out+=['','12 月 P2 购买率跳升且消耗道具 ID 已换，单列观察。相比前三期，X3 的全体参与者少玩 0.24～0.56 天。只看同期全游戏零付费参与者，X3 为 2.23 天，P2 前三期为 2.33、2.27、2.60 天。接近的样本也存在。','## 七日有效日均 ARPC 排名','每个玩法先对各期综合分取中位数。弹珠兼具随机反馈和关卡机制，单列。角色互动缺少独立可归因的七日付费与消耗记录，暂不排名。','|玩法主机制|玩法|P2 期数 / 分|X3 期数 / 分|','|---|---|---:|---:|']
p2=[s.strip('|').split('|') for s in P('P2节日活动综合评价.md').read_text(encoding='utf-8-sig').splitlines() if s.count('|')==15 and s.split('|')[2][:2].isdigit()]
xx=[s.split('|') for s in (xp/'持续性调整日均ARPC试算.md').read_text(encoding='utf8').splitlines() if s.count('|')==4 and s[-1].isdigit()]
assert len(p2)==21 and len(xx)==8
def fmt(v):return f'{len(v)} / {median(v):.3f}' if v else '—'
for k,h in zip('老虎机 钓鱼 弹珠 开箱 挖孔 扭蛋 掉落合成 猜酒杯 探宝 异族大富翁 推币机'.split(),'随机 收集 混合 开箱 空间解谜 随机 合成 逻辑解谜 探宝 棋盘 推币'.split()):
 out.append(f'|{h}|{k}|'+fmt([float(v[3]) for v in p2 if v[0].startswith(k)])+'|'+fmt([float(v[-1]) for v in xx if v[0].endswith(k)])+'|')
out+=['','P2 挖孔两期新版分别 9.344、6.364，普通四期中位 3.018。X3 周年挖孔对弹珠仍有优势。不能把挖孔在 P2 的高点当作所有 Puzzle 的预期。','沿用有效日均 ARPC = A × [1 + 0.6 × (P − 0.20618) + 0.3 × (D − 0.56962)]。A 为玩法收入 / 窗口全游戏付费人数 / 天数。P 按买家收入加权平均 (个人总额² / 每日金额平方和 − 1) / (天数 − 1)。D 为 (实际参与者平均消耗天数 − 1) / (天数 − 1)。权重沿用原评估，不代表因果增量。五日只列分项。','## 一月优先验证','挖孔保留。活动开放前按历史消费、活跃分层，玩家随机等分。对照照旧，实验只在第16关及以后、首次购买前、每次需2铲时，显示当前可挖次数和买后可挖次数。价格、免费供给、奖励、难度一致。主指标按完整随机组算七日有效日均 ARPC，不按是否买过筛组。记录触达、首购、跨日买、全游戏收入，核对是否挤占其他活动。玩家级重采样估计差值，95%区间跨零则继续复验。此实验验证补给说明的作用。','如专门验证解谜偏好，另开独立测试，在相同奖励、步数、耗券与曝光下，随机给手动推理或提示辅助，先观察无付费引导的第二局主动开启，再看七日主指标。','数据来自同目录 study、cross、play 系列查询，P2节日活动综合评价.md，以及 X3 节日持续研究 raw、raw_line 和一月活动消耗表。不同期礼包、活动重叠、免费资源、服龄与人群均可影响结果。同一玩家配对仅限项目内，不能排除档期因素。']
P('Puzzle玩法对照.md').write_text('\n\n'.join(out).replace('|\n\n|','|\n|'),encoding='utf-8-sig')
print('\n'.join(s for s in out if s.startswith('|') and '日|' in s))


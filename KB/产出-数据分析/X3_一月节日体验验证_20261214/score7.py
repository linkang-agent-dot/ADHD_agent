from pathlib import Path
import json,statistics as st,collections,datetime as dt
d=next(Path('..').glob('X3_节日持续*'))
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
raw=load(d/'raw.json'); lines=load(d/'raw_line.json')
rows=[]
for k,f,s,n,*_ in load('jobs.json')+load('split.json'):
 names={'bf':'挖孔','an':'挖孔','slot':'老虎机','fish':'钓鱼','周年1214':'弹珠','万圣1214':'弹珠','box2':'开箱','egg':'扭蛋'}
 if n!=7 or k not in names:continue
 name=names[k];o=(dt.date.fromisoformat('2026-'+s)-dt.date.fromisoformat('2026-'+{'周年':'09-04','万圣':'10-16','黑五':'11-13'}[f])).days
 den={r['uid'] for r in raw[f]['orders'] if o<=int(r['d'])<o+n and float(r['a'])>0}
 users=collections.defaultdict(collections.Counter)
 for r in lines[f]:
  if r['ln']!=name+'线':continue
  for x in r['s'].split(','):
   day,v=x.split(':')
   if o<=int(day)<o+n and float(v)>0:users[r['uid']][day]+=float(v)
 R=sum(sum(a.values()) for a in users.values())
 P=sum(sum(a.values())*(sum(a.values())**2/sum(x*x for x in a.values())-1)/6 for a in users.values())/R
 days=[int(r['days1']) for r in load(k+'.json') if int(r['days1'])]
 D=(st.mean(days)-1)/6
 rows.append((f+name,R/len(den)/7,P,D))
p,m=[st.median(a[i] for a in rows) for i in (2,3)]
def score(a,b,c):return a*(1+.6*(b-p)+.3*(c-m))
t=[f'七日活动试算，持续付费基准 {p:.5f}，持续参与基准 {m:.5f}','活动 | 日均ARPC | 持续付费 | 持续参与 | 调整后日均ARPC','---|---:|---:|---:|---:']
for z,a,b,c in sorted(rows,key=lambda r:-score(*r[1:])):t.append(f'{z}|{a:.3f}|{b:.2%}|{c:.2%}|{score(a,b,c):.3f}')
print(*t,sep='\n')
Path('持续性调整日均ARPC试算.md').write_text('\n\n'.join([t[0],'\n'.join(t[1:]),'试算公式为日均ARPC × [1 + 0.6 × (持续付费 − 付费基准) + 0.3 × (持续参与 − 参与基准)]。比例用小数。基准取表内中位数，权重为建议值，未做预测校准。','按买家逐日金额计算等效付费天数 = 总额平方 / 每日金额平方和。持续付费取各买家（等效天数−1）/6 后按金额加权平均。持续参与取所有实际参与者（参与天数−1）/6 的均值。日均ARPC分母为同期全游戏付费人数乘7。仅取活动线有独立收入且能对齐行为的七日窗口。']),encoding='utf8')

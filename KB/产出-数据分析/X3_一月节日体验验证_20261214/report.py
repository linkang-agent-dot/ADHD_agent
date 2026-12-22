import json,collections
from pathlib import Path
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
names={'bf':'黑五挖孔','an':'周年挖孔','fish':'黑五钓鱼','slot':'黑五老虎机','周年1214':'周年弹珠','万圣1214':'万圣弹珠','万圣9201001':'万圣猜酒杯','万圣1234':'万圣福箱','黑五1242':'黑五福箱','box1':'周年开箱首轮','box2':'周年开箱复开','egg':'周年扭蛋','万圣1211':'万圣扭蛋'}
for f in ['周年','万圣','黑五']:names[f+'1057']=f+'大富翁'
rows=[]
for k,f,s,n,*_ in read('jobs.json')+read('split.json'):
 if k not in names:continue
 if not Path(k+'.json').exists():print('待取',k);continue
 a=read(k+'.json');p=sum(int(r['days1'])>0 for r in a);v=[sum(int(r['days'+i]) for r in a) for i in '123']
 rows.append((v[0]/len(a)/n*100,names[k],s,n,len(a),p,v[0],v[0]/p,v[1]/len(a)/n*100,v[2]/len(a)/n*100))
lines=['|活动|开始|天数|登录或实际玩过|玩过|参与人天|参与者平均天数|得分|每天≥2条时|每天≥3条时|','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for v,name,s,n,a,p,t,m,v2,v3 in sorted(rows,reverse=True):lines.append(f'|{name}|{s}|{n}|{a}|{p}|{t}|{m:.2f}|{v:.2f}|{v2:.2f}|{v3:.2f}|')
Path('表.md').write_text('\n'.join(lines),encoding='utf8')
print(*lines,sep='\n')
for k in ['bf','an']:
 if Path(k+'lv.json').exists():
  a=read(k+'lv.json')
  print(k,len(a),collections.Counter(r['reach'] for r in a if 16<=int(r['lv'] or 0)<21))

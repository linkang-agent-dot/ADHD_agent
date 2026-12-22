import json
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=E/'分析输入/ss_clock_0957';assert not D.exists();D.mkdir(parents=True)
code='''import json,shutil
from pathlib import Path
from collections import Counter
out=Path('out');out.mkdir()
report=[]
for alias,sid in [('n002','29201638'),('nR001','29201472')]:
 src=Path(alias)/'out'/sid/'cycle';D=out/sid;D.mkdir();times=[json.loads(x) for x in (src/'frames.jsonl').read_text().splitlines()]
 for name in ['probe.json','done.json','frames.jsonl']:shutil.copyfile(src/name,D/name)
 paths=sorted({s['path'] for t in times for s in t['animators']});states=[]
 for path in paths:
  seq=[(t['index'],t['time'],s) for t in times for s in t['animators'] if s['path']==path];keys=sorted({s['state'] for _,_,s in seq});resets=[]
  for prev,cur in zip(seq,seq[1:]):
   if cur[2]['state']!=prev[2]['state'] or cur[2]['normalizedTime']<prev[2]['normalizedTime']-.001:resets.append({'previous':prev,'current':cur})
  states.append({'path':path,'samples':len(seq),'initial':seq[0],'last':seq[-1],'states':[{'state':key,'count':sum(s['state']==key for _,_,s in seq),'minimum':min(s['normalizedTime'] for _,_,s in seq if s['state']==key),'maximum':max(s['normalizedTime'] for _,_,s in seq if s['state']==key),'lengths':sorted({s['length'] for _,_,s in seq if s['state']==key})} for key in keys],'resets':resets[:30]})
 report.append({'id':sid,'frames':len(times),'first':times[0]['time'],'last':times[-1]['time'],'states':states,'source_alias':alias})
(out/'clock_audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
'''
(D/'analyse.py').write_text(code,encoding='utf-8');compile(code,str(D/'analyse.py'),'exec');print(str(D))

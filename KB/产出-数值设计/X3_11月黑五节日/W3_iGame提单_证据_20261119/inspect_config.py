import json
from pathlib import Path
from collect_w3 import read,table,save,ROOT

t=json.loads((ROOT/'tables.json').read_text(encoding='utf-8'))
refs=json.loads((ROOT/'source_snapshot.json').read_text(encoding='utf-8'))['refs']
targets={'105609','101412','103746','103791','102818','106151','106152','103017','101051'}
ao=t['master']['ActvOnline__ActvOnline']
records=[r for r in ao if r['ID'] in targets or ('黑五' in str(r) and r['ActvType'] in ('22','9','44','55','440'))]
fields=['ID','ActvName','ActvType','ContentID','TimeController','IsOn','PreviewTime','CrossServerRank','ActvDesc','ServerMergeShield','GroupId','DisplayRankId','RelatedActvIds','PrepareTime','DurationTime']
brief=[{k:r.get(k) for k in fields if r.get(k)} for r in records]
extra=['ActvSlotMachine__ActvSlotMachine','ActvVisitPack__ActvVisitPack','ActvVisitPack__ActvVisitPackReward','Slots__Slots']
more={b:{n:table(sha,n,b) for n in extra} for b,sha in refs.items()}
save('extra_tables.json',more)
orders=json.loads((ROOT/'orders_all.json').read_text(encoding='utf-8'))
print(json.dumps({'ao':brief,'timefields':[k for k in ao[0] if any(s in k.lower() for s in ('time','rank','prepare'))],
 'TC1519':[r for r in t['master']['TimeCycle__TimeCycle'] if r['ID']=='1519'],
 'slot':[r for r in more['master'][extra[0]] if '103791' in r.values()],
 'visit':[r for r in more['master'][extra[1]] if r['ID']=='5610'],
 'visitRewards':[r for r in more['master'][extra[2]] if r['ID'] in ('157','158','159','160')],
 'orders':[{k:r.get(k) for k in ('id','activityConfigId','name','startTime','endTime','status','previewTime','acrossServer','acrossServerRank')} for r in orders if str(r.get('activityConfigId')) in targets]},ensure_ascii=False,indent=2))

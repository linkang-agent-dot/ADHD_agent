from pathlib import Path as P
import json,shutil,subprocess
folder=P('UnityNight/native')
folder.mkdir(exist_ok=True)
r=P('玛琳娜_王牌击球手')
paths={f'stage{i}':P(P(f'gr{k}.path').read_text(encoding='utf8').strip()) for i,k in enumerate([16,13,14,15,10])}
paths.update({f'impact{i}':P(P(f'gr{k}.path').read_text(encoding='utf8').strip()) for i,k in enumerate([17,18,19,20])})
paths.update({f'bat{i}':next((r/'02_击球动作').glob(str(i)+'*.png')) for i in range(4)})
paths.update({f'emote{i}':r/'03_动态表情'/f'表情{i}.png' for i in range(4)})
paths.update({x:P(x+'.png') for x in ['cover','cheer','ear','heart']})
exec(P('timebuild.py').read_text(encoding='utf8').split('field=P')[0])
paths.update(dict(chest=icons[36],parcel=icons[37],ingot=d/'icon_global_gold1.png',gold=icons[40],frame=icons[68],panel=icons[46],blue=icons[74]))
for name,f in paths.items():
 assert f.is_file()
 shutil.copyfile(f,folder/(name+'.png'))
meta=dict(stage=[[.50,.292],[.50,.355],[.525,.45],[.562,.395],[.5,.653]],badges=[[.5,.229],[.747,.217],[.235,.208],[.855,.162]],mult=[1,2,3,5,10],odds=[.45,.30,.15,.08,.02],gates=[150,1000,5000,100000,360000000,405500001],pity=10,awards=[3,5,8,11],pricesInCents=[499,999],baseLoot={'ingot':10,'chest':2,'parcel':1},batPivotX=[.603,.502,.563,.53],anchorX=.394,bottomY=.718,contact=[.907,.157])
(folder/'layout.json').write_text(json.dumps(meta,indent=2))
print(len(paths),'native assets')


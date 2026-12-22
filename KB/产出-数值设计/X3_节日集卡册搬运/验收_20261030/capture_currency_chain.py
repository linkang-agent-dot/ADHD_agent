"""Capture upstream activity-currency links without asserting free availability."""
from pathlib import Path
import subprocess,csv,io,json,hashlib
R=Path(__file__).resolve().parent;REF='4bdf476d5d3941cc32aeb75b86dc6dfc6e8497f6'
def read(name):
    raw=subprocess.check_output(['git','-C','C:/x3-project','show',REF+':gdconfig/tsv/'+name+'.tsv'])
    rs=list(csv.reader(io.StringIO(raw.decode('utf8')),delimiter='\t'));hi=next(i for i,r in enumerate(rs) if r and r[0] in ('ID','Id'))
    return [dict(zip(rs[hi],r)) for r in rs[hi+1:] if r and r[0].isdigit()],hashlib.sha256(raw).hexdigest()
names=['ActvCrafting__ActvCrafting','ActvVoyage__ActvVoyage','ActvVoyage__ActvVoyageIsland','ActvVoyage__ActvVoyageEvent']
tables={};sha={}
for n in names:tables[n],sha[n]=read(n)
craft=[r for r in tables[names[0]] if r['ID']=='1521']
voy=[r for r in tables[names[1]] if r['ID'] in ('2815','2816','2817','2818')]
islands=[r for r in tables[names[2]] if r.get('IslandGroup')=='11']
events=[r for r in tables[names[3]] if r.get('EventGroupID') in ('276','277','278') and r.get('EventParameter1')=='1202']
codepath='server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Crafting.cs'
raw=subprocess.check_output(['git','-C','C:/x3-project','show',REF+':'+codepath]);lines=raw.decode('utf8').splitlines()
hits=[{'line':i+1,'text':v.strip()} for i,v in enumerate(lines) if 'craftingCfg.ItemNum' in v or 'craftingCfg.Consume' in v or 'craftingCfg.Product' in v]
assert craft[0]['Consume']=='1242' and craft[0]['ItemNum']=='1' and craft[0]['Product']=='1243'
assert len(voy)==4 and all(v['LotteryItemID1']=='1057' for v in voy)
assert {r['EventGroupID'] for r in islands}>={'276','277','278'}
out={'source_ref':REF,'table_sha256':sha,'crafting':craft,'voyage':voy,'islands':islands,'coin_events':events,
 'code':{'path':codepath,'sha256':hashlib.sha256(raw).hexdigest(),'relevant_lines':hits},
 'finding':'福箱每次消耗1钥匙1242，同时给1勋章1243；350勋章兑换预算对应350次开福箱的产币量。航海消耗罗盘1057/1058，宝藏/神秘岛事件可产1202，再去巡游集市换鉴赏箱。',
 'not_verified':'未计算免费钥匙/罗盘能拿多少、能否达到兑换预算；不把钥匙/罗盘来源全部当免费。'}
(R/'玩家上游货币链_配置取证.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'crafting_rows':len(craft),'voyage_rows':len(voy),'island_rows':len(islands),'coin_event_rows':len(events),'code_lines':hits},ensure_ascii=False))


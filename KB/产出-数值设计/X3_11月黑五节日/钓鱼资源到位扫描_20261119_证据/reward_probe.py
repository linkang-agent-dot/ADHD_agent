from snapshot import Snapshot,ROOT
import json
s=Snapshot('df')
for n,ids in [('Ship__ShipSkin',{'31','32','33','34','35','36'}),('Ship__ShipSkinSuit',{'1002'}),('MemorialCard__MemorialCard',{'101'})]:
 print(n,[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in s.table(n) if r['_id'] in ids])
print('HOME TABLES',[p for p in s.tree if p.startswith('gdconfig/tsv/') and any(x in p for x in ['Homeland','HomeSkin','CitySkin'])])
print('actvgifts', [p for p in s.tree if p.startswith('gdconfig/tsv/') and any(x in p for x in ['Achievement','Achieve','LevelPack'])])
s.close()

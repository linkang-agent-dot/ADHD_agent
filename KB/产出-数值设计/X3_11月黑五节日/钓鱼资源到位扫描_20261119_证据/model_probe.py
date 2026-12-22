from snapshot import Snapshot
s=Snapshot('df')
for n,ids in [('Skin__Skin',{'1027'}),('UnitTroop__UnitConfigTroop',{'401028','401029','401030'})]:
 print(n,[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in s.table(n) if r['_id'] in ids])
s.close()

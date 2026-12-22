from slimfix import *
from collections import defaultdict
for t,r in zip(targets,heads):
 w=wt(t)
 def lines(k):return (w/k).read_text(encoding='utf-8-sig').splitlines()
 extra=blobs(r,[root+x+'.txt' for x in ['NativeUiMixedOnDemand','HeroClubSkinOnDemand','DateTravelOnDemand','SirenDialogueOnDemand']])
 entries=lines(layout)+lines(ui)+[l for v in extra.values() for l in v.decode().splitlines()]
 dkfiles=blobs(r,dk)
 prefab='client/Assets/Res/UI/Prefab/Activity/UIPayGachaRerun.prefab'
 background=(w/prefab).read_text(encoding='utf-8-sig')
 table=(w/'client/Assets/Editor/Config/tableResInfo.txt').read_text().splitlines()
 guidrefs=defaultdict(set)
 for line in Path('slimrefs-'+t+'.tsv').read_text().splitlines():
  x,y=line.split('\t')
  if x.endswith('/EffectDurationConfig.asset'):
   assert 'public string guid' in (w/'client/Assets/Scripts/Services/Effect/EffectDurationConfig.cs').read_text(encoding='utf8')
   continue
  guidrefs[x].add(y)
 assets0=set(fx+masks)
 for p in assets0:
  assert sum(l.lower()==p.lower() or (l.endswith('/') and p.lower().startswith(l.lower())) for l in entries)==1
  assert not any(p in z for z in guidrefs.values())
  if p in fx:
   key='DK_'+Path(p).stem
   assert any(('key: '+key+'\n      objPath: '+p+'\n').encode() in d for d in dkfiles.values())
   assert key in table or ('displayKey: '+key+'\n') in background
  else:
   meta=(w/('client/'+p+'.meta')).read_text()
   assert 'isReadable: 1' in meta and 'spriteMode: 1' in meta
 closure=set(assets0)
 while True:
  added={z for x in closure for z in guidrefs[x]}-closure
  if not added:break
  closure.update(added)
 assert not any(y in closure and x not in closure for x in guidrefs for y in guidrefs[x])
 groups=defaultdict(list)
 out=[]
 for m,n,p,x in rows:
  if p in assets0:tag='新增按需入口'
  elif p in closure:tag='入口私有依赖'
  elif m in ['DOWNLOAD','NativeUI']:tag='已有按需标记'
  elif ('Role/HeroCard/' in p or 'Role/Character Portraits/' in p) and '_Skin' in p:tag='原有自动按需'
  elif '/Config/' in p:tag='资源索引'
  elif 'ItemIcons' in p:tag='共享图集及图标'
  elif 'PayGachaRerun' in p:tag='转盘界面直引'
  elif 'MonsterMonopoly' in p:tag='既有大富翁界面'
  else:tag='另核'
  groups[tag].append((p,int(n)))
  out.append((tag,p,n))
 for tag,b in groups.items():print(t,tag,len(b),round(sum(n for _,n in b)/1048576,3),[p for p,n in b] if tag=='另核' else '')
 Path('slim-'+t+'.tsv').write_text('分组\t原资源路径\t源文件净变动字节\n'+'\n'.join('\t'.join(row) for row in sorted(out)),encoding='utf-8-sig')

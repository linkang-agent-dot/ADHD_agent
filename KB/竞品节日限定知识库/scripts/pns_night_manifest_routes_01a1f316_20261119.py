"""Bind Version atlas GUIDs to actual AssetBundleManifest names and dependencies."""
import json
from pathlib import Path
D=Path(r'D:\gamelab_cache\pns_night_01a1f316_20261119')
R=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/P&S_行军_20261119/01a1f316_夜班'
m=json.loads((D/'ABAsset_2.json').read_text(encoding='utf-8'));names=dict(m['AssetBundleNames'])
infos=dict(m['AssetBundleInfos'])
version=json.loads((D/'Version.txt').read_text(encoding='utf-8-sig'))['abList']
by_guid={r['guidName']:r for r in version}
def source_for(index):
 name=names[index];matches=[r for guid,r in by_guid.items() if name==guid or name==guid.removesuffix('.assetbundles')+'_'+r['abHash']+'.assetbundles']
 assert len(matches)<=1,(index,name)
 return {'index':index,'native_manifest_filename':name,'version_entry':matches[0] if matches else None}
def dependencies(index,seen=None):
 seen=set() if seen is None else seen
 for dep in infos[index]['AssetBundleDependencies']:
  if dep in seen:continue
  seen.add(dep);dependencies(dep,seen)
 return sorted(seen)
v=json.loads((R/'原walk图集定位清单.json').read_text(encoding='utf-8'))
out=[]
for row in v['records']:
 for atlas in row['original_atlas_manifest_entries']:
  guid=atlas['guidName'].removesuffix('.assetbundles');hits=[(i,n) for i,n in names.items() if n==atlas['guidName'] or n.startswith(guid+'_')]
  assert len(hits)==1
  out.append({'key':row['key'],'atlas':atlas,'manifest_names':hits,'dependency_closure':[source_for(i) for i in dependencies(hits[0][0])]})
result={'manifest_keys':list(m),'count':len(out),'matched':sum(bool(r['manifest_names']) for r in out),'records':out}
(D/'atlas_manifest_real_names.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'原walk图集真实文件名与依赖.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'keys':list(m),'matched':result['matched'],'count':len(out),'first':out[:1]},ensure_ascii=False))

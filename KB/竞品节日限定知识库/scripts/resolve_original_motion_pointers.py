"""Resolve original motion pointers through CAB metadata; retain original clip structures."""
import json,sys
from pathlib import Path
from collections import Counter
from collect_eight_game_assets import CACHE,get
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
GAME='dark_war_survival'
def main():
 d=json.loads((CACHE/'march_prefab_original_components.json').read_text(encoding='utf-8'))
 cabmap=json.loads((CACHE/GAME/'march_motion/original_index/cab_to_bundle.json').read_text(encoding='utf-8'))
 meta=json.loads((CACHE/GAME/'march_motion/original_index/bundles_meta.json').read_text(encoding='utf-8'))
 result=[]
 for fileid in [27,49,53,11,46]:
  cab=d['externals'][fileid-1].rsplit('/',1)[-1].lower();bundle=cabmap[cab]
  print('BUNDLE',fileid,bundle,'size',meta[bundle].get('size'),flush=True)
  parent='raw/bundles/'+Path(bundle).parent.as_posix()
  listing=get(GAME,'entries','march_motion/depdir_'+str(fileid)+'.json',path=parent)
  entry=next(r for r in listing['items'] if r['name']==Path(bundle).name)
  path=get(GAME,'download','march_motion/raw_source/'+entry['name'],parse=False,url=entry['url'])
  raw=path.read_bytes();raw=raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw
  env=UnityPy.load(raw);rows=[]
  for o in env.objects:
   if o.type.name in ['AnimationClip','AnimatorController','AnimatorOverrideController','Avatar']:
    t=o.read_typetree();rows.append({'id':o.path_id,'type':o.type.name,'data':t})
  record={'fileid':fileid,'cab':cab,'bundle':bundle,'path':str(path),'objects':rows}
  result.append(record)
  print(json.dumps({'fileid':fileid,'types':dict(Counter(o.type.name for o in env.objects)),'motion':[{'type':r['type'],'id':r['id'],'name':r['data'].get('m_Name'),'length':r['data'].get('m_MuscleClip',{}).get('m_StopTime'),'curves':{k:len(v) for k,v in r['data'].items() if isinstance(v,list) and 'Curve' in k}} for r in rows]},ensure_ascii=False)[:6000],flush=True)
 (CACHE/'march_original_motion_dependencies.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()

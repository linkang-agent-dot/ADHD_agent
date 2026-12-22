"""Read actual LA UI/world Prefabs and GPU motion payloads, retaining component evidence."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from collect_eight_game_assets import CACHE,get
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
GAME='last_asylum';P=CACHE/GAME/'city_presentation'
def main():
 containers=json.loads((P/'original_index/containers.json').read_text(encoding='utf-8'));meta=json.loads((P/'original_index/bundles_meta.json').read_text(encoding='utf-8'));result=[]
 for token in ['build_pifu_guiyixiaowu','build_pifu_shuishanghuati','build_pifu_huanxiangzhicheng','build_pifu_haidaochuan']:
  matches={k:v for k,v in containers.items() if token+'/' in k and (k.endswith('_ui.prefab') or k.endswith('_world.prefab') or k.endswith('action_tl.raw.bytes') or k.endswith('bone.txt'))}
  row={'assetPath':token,'sources':matches,'bundles':[]}
  for bundle in sorted({v['bundle'] for v in matches.values()}):
   directory='raw/bundles/'+Path(bundle).parent.as_posix();digest=hashlib.sha256(directory.encode()).hexdigest()[:12];listing=get(GAME,'entries','city_presentation/rawdir_'+digest+'.json',path=directory);entry=next(x for x in listing['items'] if x['name']==Path(bundle).name);path=get(GAME,'download','city_presentation/raw_source/'+entry['name'],parse=False,url=entry['url']);raw=path.read_bytes();skip=8 if raw.startswith(b'UnityRawUnityFS\0') else 0;env=UnityPy.load(raw[skip:]);objects={o.path_id:o for o in env.objects};asset=next(iter(objects.values())).assets_file
   item={'bundle':bundle,'path':str(path),'types':dict(Counter(o.type.name for o in env.objects)),'externals':[str(x.path) for x in asset.externals],'components':[],'payloads':[]}
   for o in env.objects:
    if o.type.name in ['GameObject','Transform','Animator','Animation','PlayableDirector','ParticleSystem','ParticleSystemRenderer','TrailRenderer','Camera','MeshRenderer','SkinnedMeshRenderer','Material','TextAsset','AnimationClip']:
     try:t=o.read_typetree()
     except Exception as e:item.setdefault('parse_errors',[]).append({'id':o.path_id,'type':o.type.name,'error':str(e)[:180]});continue
     if o.type.name=='TextAsset':
      name=t.get('m_Name','');payload=t.get('m_Script','');payload=payload.encode('utf-8','surrogateescape') if isinstance(payload,str) else bytes(payload);out=P/'gpu_payloads'/token/(name+'.bytes');out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(payload);item['payloads'].append({'name':name,'id':o.path_id,'path':str(out),'bytes':len(payload),'head_hex':payload[:48].hex()})
     else:item['components'].append({'id':o.path_id,'type':o.type.name,'data':t})
   row['bundles'].append(item)
   print(json.dumps({'asset':token,'bundle':bundle,'types':item['types'],'payloads':item['payloads'],'errors':len(item.get('parse_errors',[]))},ensure_ascii=False)[:2400],flush=True)
  result.append(row)
 (P/'original_display_components.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()

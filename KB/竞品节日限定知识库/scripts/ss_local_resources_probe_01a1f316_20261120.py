"""Read only the existing original APK data archive; never fetch/install an APK."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/来源证据');source=Path('D:/gamelab_cache/State_of_Survival/source_trace_20261117/data.unity3d');assert source.is_file();env=UnityPy.load(str(source));objects=list(env.objects);counts=Counter(o.type.name for o in objects);records=[];matches=[];targets=set()
for p in Path('E:/CompetitorRender/SSCity_01a1f316_20261120/批量303/其余219原根').glob('*.json'):
 for s in json.loads(p.read_text(encoding='utf-8-sig'))['scripts']:
  if s['class']=='NightElement' and s['source_fields'].get('SpriteName'):targets.add(s['source_fields']['SpriteName'].lower())
for obj in objects:
 if obj.type.name not in ['TextAsset','Sprite','Texture2D']:continue
 value=obj.read();name=value.m_Name;record={'name':name,'type':obj.type.name,'path_id':str(obj.path_id),'serialized_file':str(obj.assets_file.name)}
 if name.lower() in targets:matches.append(record)
 if obj.type.name=='TextAsset' and any(k in name.lower() for k in ['resource','localiz','artreplace','regionart']):
  script=value.m_Script;raw=script if isinstance(script,bytes) else script.encode('utf-8','surrogateescape');record.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());records.append(record)
  if name.lower()=='resourcespath':
   q=E/'原APK_ResourcesPath.bytes';assert not q.exists();q.write_bytes(raw);record['extracted']=str(q)
out={'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'component_counts':dict(counts),'candidate_resource_TextAssets':records,'exact_NightSpriteName_matches':matches,'exact_NightSpriteName_count':len(targets),'no_new_APK_download':True,'source_unchanged':True};p=E/'本地Resources原索引核查.json';p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(p),'counts':dict(counts),'resource_TextAssets':records,'Night_matches':matches},ensure_ascii=False))

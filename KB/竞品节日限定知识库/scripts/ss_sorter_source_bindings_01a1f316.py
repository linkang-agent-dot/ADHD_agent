"""Bind each original sorting component to its serialized transform and original layer."""
import argparse,hashlib,json,sys
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);a=ap.parse_args();assert a.revision.replace('_','').isalnum()
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303'/('前段Visibility_'+a.revision)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();claim=read(A/('认领_前段Visibility_'+a.revision+'.json'));assert claim['ids']==['29200417']
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
profiles={r['id']:r for r in read(B/'原根与闭包/十根原生渲染输入预检.json')['records']};rows=[]
for r in claim['records']:
 sid=r['id'];f=Path(r['source_profile']);assert sha(f)==r['source_profile_sha256'];sp=read(f);root=B/'原根与闭包/roots'/(sid+'.unity3d');assert sha(root)==sp['source_sha256']
 env=UnityPy.load(str(root));found=[o for o in env.objects if o.type.name=='GameObject' and str(o.path_id)==str(profiles[sid]['root_game_object_path_id'])];assert len(found)==1;objects=found[0].assets_file.objects
 transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};go_to_tr={t['m_GameObject']['m_PathID']:pid for pid,t in transforms.items()};roottr=go_to_tr[found[0].path_id]
 def path_of(gid):
  pid=go_to_tr[gid];t=transforms[pid];name=objects[gid].read_typetree()['m_Name']
  if pid==roottr:return name+'(Clone)'
  assert t['m_Father']['m_FileID']==0
  return path_of(transforms[t['m_Father']['m_PathID']]['m_GameObject']['m_PathID'])+'/'+name
 bindings=[]
 for component in r['other_scripts']:
  assert component['class']=='RendererSortingLayerModifier';fields=component['source_fields'];assert fields['m_GameObject']['m_FileID']==0 and fields['m_SortingLayerName']
  bindings.append({'path':path_of(fields['m_GameObject']['m_PathID']),'className':component['class'],'layer':fields['m_SortingLayerName']})
 assert len(bindings)==r['sorter_count'] and len({(b['path'],b['className']) for b in bindings})==len(bindings)
 rows.append({'id':sid,'original_sorters':bindings,'root_sha256':sha(root),'source_profile_sha256':sha(f),'source_fields_unchanged':True})
p=B/'原排序逐组件字段绑定.json';assert not p.exists();p.write_text(json.dumps({'records':rows,'source_modified':False,'qualified_count':0},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'audit':str(p),'components':sum(len(r['original_sorters']) for r in rows)},ensure_ascii=False))

"""Check original serialized sorting fields and same-GameObject renderer bindings."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'排序2';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();records=[]
for row in read(O/'原脚本闭包_仅SortingLayer.json')['records']:
 p=Path(row['original_root_path']);env=UnityPy.load(str(p));objs={o.path_id:o for o in env.objects};scripts=[]
 for s in row['original_scripts']:
  t=objs[int(s['path_id'])].read_typetree();go=objs[t['m_GameObject']['m_PathID']].read_typetree();renderers=[objs[c['component']['m_PathID']] for c in go['m_Component'] if 'Renderer' in objs[c['component']['m_PathID']].type.name];assert len(renderers)==1 and t['m_SortingLayerName'] and 'm_Renderer' not in t
  assert s['class']=='RendererSortingLayerModifier' and s['namespace']=='NexgenDragon' and s['assembly'].removesuffix('.dll')=='Assembly-CSharp-firstpass'
  scripts.append({'script':s,'original_fields':t,'game_object_name':go['m_Name'],'same_object_renderer':{'path_id':str(renderers[0].path_id),'type':renderers[0].type.name,'original_tree':renderers[0].read_typetree()},'serialized_layer_name_overwrites_constructor_before_Start':True})
 records.append({'id':row['id'],'source':str(p),'sha256':sha(p),'scripts':scripts})
result={'records':records,'scope':'Exact original source components only; every serialized nonempty layer name overrides constructor before Start. The native constructor literal is not independently resolved, so no new-component/general constructor equivalence is asserted.','source_assets_changed':False,'native_method_evidence':str(E/'原脚本证据/Night与排序_原ARM64.txt'),'qualified_count':0};out=O/'原排序字段与Renderer绑定.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'out':str(out),'roots':[{'id':r['id'],'scripts':[{'go':s['game_object_name'],'layer':s['original_fields']['m_SortingLayerName'],'renderer':s['same_object_renderer']['type']} for s in r['scripts']]} for r in records]},ensure_ascii=False))

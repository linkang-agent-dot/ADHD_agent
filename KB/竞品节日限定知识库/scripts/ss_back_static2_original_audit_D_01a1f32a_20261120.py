"""Read two exact unresolved roots and their original renderer/material/Shader references; no source edits."""
import json,sys,hashlib,gc
from pathlib import Path
from datetime import datetime
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120')
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
logical=rd(U/'批量303/全部原逻辑源.json');supplement=D/'静态候选2原源/补取三依赖原逻辑源.json'
if supplement.is_file():logical['records'].extend(rd(supplement)['records'])
bycab={};cache={};used={}
for r in logical['records']:
 for n in r.get('nodes',[]):
  if n['name'].lower().startswith('cab-') and not n['name'].lower().endswith(('.ress','.resource')):bycab[n['name'].lower()]=r
def load(cab):
 if cab not in cache:
  p=Path(bycab[cab]['path']);assert p.is_file() and sha(p)==bycab[cab]['sha256'];env=UnityPy.load(str(p));fs={str(o.assets_file.name).lower():o.assets_file for o in env.objects};cache[cab]=(env,fs[cab]);used[str(p)]=sha(p)
 return cache[cab][1]
def resolve(af,ref):
 if not ref['m_PathID']:return None
 cab=str(af.name).lower()
 if ref['m_FileID']:
  cab=af.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower()
  if cab in ('unity default resources','unity_builtin_extra'):return {'builtin':cab,'path_id':str(ref['m_PathID'])}
 target=load(cab);return target.objects[ref['m_PathID']]
def named(obj):
 if obj is None or isinstance(obj,dict):return obj
 t=obj.read_typetree();return {'type':obj.type.name,'path_id':str(obj.path_id),'cab':str(obj.assets_file.name),'name':t.get('m_Name',t.get('m_ParsedForm',{}).get('m_Name')),'bundle':bycab[str(obj.assets_file.name).lower()]['path']}
rows=[]
for r in rd(B/'后半原prefab动态审计.json')['records']:
 if r['id'] not in ['29200832','29200690']:continue
 p=Path(r['source_path']);assert sha(p)==r['source_sha256'];env=UnityPy.load(str(p));af=next(o.assets_file for o in env.objects if o.type.name=='AssetBundle');cab=str(af.name).lower();bycab[cab]={'path':str(p),'sha256':sha(p)};cache[cab]=(env,af);used[str(p)]=sha(p)
 ab=next(o for o in af.objects.values() if o.type.name=='AssetBundle');bind=[v for k,v in ab.read_typetree()['m_Container'] if k==r['resource_key']];assert len(bind)==1;root=resolve(af,bind[0]['asset']);g=root.read_typetree();roottrans=next(resolve(af,c['component']) for c in g['m_Component'] if resolve(af,c['component']).type.name=='Transform');todo=[(roottrans,True)];nodes=[];renderers=[];scripts=[]
 while todo:
  tr,parent_active=todo.pop();t=tr.read_typetree();go=resolve(tr.assets_file,t['m_GameObject']);g=go.read_typetree();active=bool(g['m_IsActive']) and parent_active;nodes.append({'name':g['m_Name'],'activeSelf':bool(g['m_IsActive']),'activeInHierarchy':active,'transform':t})
  todo.extend((resolve(tr.assets_file,c),active) for c in t['m_Children'])
  for c in g['m_Component']:
   obj=resolve(go.assets_file,c['component']);q=obj.read_typetree()
   if obj.type.name=='MonoBehaviour':scripts.append({'game_object':g['m_Name'],'active':active,'tree':q,'script':named(resolve(obj.assets_file,q['m_Script']))})
   if obj.type.name!='SpriteRenderer':continue
   rr={'game_object':g['m_Name'],'active':active,'renderer_tree':q,'sprite':named(resolve(obj.assets_file,q['m_Sprite'])),'materials':[]}
   for ref in q['m_Materials']:
    mat=resolve(obj.assets_file,ref);mt=mat.read_typetree();shader=resolve(mat.assets_file,mt['m_Shader']);st=shader.read_typetree() if not isinstance(shader,dict) else None
    rr['materials'].append({'material':named(mat),'original_tree':mt,'shader':named(shader),'shader_properties':st['m_ParsedForm']['m_PropInfo'] if st else None})
   renderers.append(rr)
 rows.append({'id':r['id'],'name':r['name'],'root_source':str(p),'root_source_sha256':sha(p),'nodes':nodes,'renderers':renderers,'scripts':scripts,'existing_component_counts':r['component_counts'],'has_dynamic':None,'verdict':'未确定，原材质与Night执行链仍需逐项判断'})
out=D/'静态候选2原源';out.mkdir(exist_ok=True);report={'at':datetime.now().astimezone().isoformat(),'records':rows,'used_original_bundles_sha256':used,'source_mutated':False,'media_qualified':0};(out/'原节点材质与Shader.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'report':str(out/'原节点材质与Shader.json'),'roots':[{'id':r['id'],'renderers':[{'name':x['game_object'],'active':x['active'],'materials':[m['shader'] for m in x['materials']]} for x in r['renderers']]} for r in rows]},ensure_ascii=False))

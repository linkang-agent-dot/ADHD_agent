"""Trace two blocked original AnimatorControllers, retaining whole source controller trees."""
import json,sys,hashlib,warnings
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();logical=read(B/'全部原逻辑源.json')['records'];bycab={n['name'].lower():r for r in logical for n in r['nodes'] if n['name'].lower().startswith('cab-') and not n['name'].lower().endswith(('.ress','.resource'))};cache={};out=E/'时钟分析/原控制器';out.mkdir(exist_ok=True)
def load(cab):
 if cab not in cache:
  env=UnityPy.load(bycab[cab]['path']);af=next(o.assets_file for o in env.objects if str(o.assets_file.name).lower()==cab);cache[cab]=(env,af)
 return cache[cab][1]
def resolve(af,ref):
 if not ref['m_PathID']:return None
 cab=af.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower() if ref['m_FileID'] else str(af.name).lower();target=load(cab);obj=target.objects[ref['m_PathID']];return cab,obj,obj.read_typetree()
report=[]
for group,sid in [('002','29201638'),('004','29201472')]:
 F=B/('批'+group);profile=next(r for r in read(F/'十根原生渲染输入预检.json')['records'] if r['id']==sid);graph=next(r for r in read(F/'十根原对象引用闭包.json')['records'] if r['id']==sid);source=next(r for r in logical if r['catalog']['id']==graph['root_bundle_id']);env=UnityPy.load(source['path']);af=next(o.assets_file for o in env.objects if o.type.name=='AssetBundle');entries=[]
 for a in profile['animators']:
  ref=a['tree']['m_Controller'];target=resolve(af,ref);assert target
  cab,obj,tree=target;f=out/(sid+'_'+str(obj.path_id)+'.json');f.write_text(json.dumps(tree,ensure_ascii=False,indent=2),encoding='utf-8');entries.append({'controller_type':obj.type.name,'controller_name':tree.get('m_Name'),'tree':str(f),'source_file':bycab[cab]['path'],'source_sha256':sha(Path(bycab[cab]['path'])),'original_animator_fields':a['tree'],'tree_sha256':sha(f)});print(sid,obj.type.name,tree.get('m_Name'),'keys',list(tree),'controller_keys',list(tree.get('m_Controller',{})))
 report.append({'id':sid,'entries':entries})
(out/'index.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

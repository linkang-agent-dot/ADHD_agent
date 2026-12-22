"""Read original controllers and compare observed state sequences; never changes source/capture."""
import argparse,collections,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--job',required=True);a=ap.parse_args();E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'脚本8';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();profile=next(r for r in read(O/'十根原生渲染输入预检.json')['records'] if r['id']==a.id);env=UnityPy.load(profile['source_path']);rootfile=next(o.assets_file for o in env.objects);logical=read(O/'原逻辑依赖已解包.json')['records'];bycab={}
for r in logical:
 for n in r['nodes']:
  if n['flags']&4:bycab[n['name'].lower()]=r
times=[json.loads(x) for x in (E/'原生作业'/a.job/'out'/a.id/'cycle/frames.jsonl').read_text(encoding='utf-8').splitlines()];dest=E/'原时钟诊断'/a.id;dest.mkdir(parents=True,exist_ok=True);records=[]
for item in profile['animators']:
 p=item['tree']['m_Controller'];af=rootfile
 if p['m_FileID']:
  cab=rootfile.externals[p['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower();src=bycab[cab];ce=UnityPy.load(src['path']);af=next(o.assets_file for o in ce.objects if str(o.assets_file.name).lower()==cab)
 else:src={'path':profile['source_path'],'sha256':profile['source_sha256']}
 obj=af.objects[p['m_PathID']];tree=obj.read_typetree();path=dest/(item['path_id']+'_controller.json');path.write_text(json.dumps(tree,ensure_ascii=False,indent=2),encoding='utf-8');name=tree.get('m_Name');runtime=[]
 for frame in times:
  for s in frame['animators']:
   if s['controller']==name:runtime.append({'frame':frame['index'],'engineTime':frame['engineTime'],**s})
 states=[]
 for state in sorted({s['state'] for s in runtime}):
  values=[s for s in runtime if s['state']==state];states.append({'state_signed':state,'state_unsigned':state&0xffffffff,'count':len(values),'normalized_min':min(s['normalizedTime'] for s in values),'normalized_max':max(s['normalizedTime'] for s in values),'lengths':sorted({s['length'] for s in values}),'first_frame':values[0]['frame'],'last_frame':values[-1]['frame']})
 transitions=[{'frame':b['frame'],'time':b['engineTime'],'from':x['state'],'from_normalized':x['normalizedTime'],'to':b['state'],'to_normalized':b['normalizedTime']} for x,b in zip(runtime,runtime[1:]) if x['state']!=b['state'] or b['normalizedTime']<x['normalizedTime']-.05]
 rec={'animator_path_id':item['path_id'],'controller_name':name,'controller_type':obj.type.name,'original_controller_source_path':src['path'],'original_controller_source_sha256':src['sha256'],'controller_object_tree':str(path),'controller_keys':list(tree),'constant_keys':list(tree.get('m_Controller',{})),'runtime_states':states,'runtime_transitions':transitions};records.append(rec)
out=dest/'原控制器与实录状态序列.json';out.write_text(json.dumps({'id':a.id,'job':a.job,'records':records,'source_mutated':False,'qualified':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(records,ensure_ascii=False)[:12500])

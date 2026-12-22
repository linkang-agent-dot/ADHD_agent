"""Read exact original clip binding/muscle data; do not change assets or clocks."""
import json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'脚本8';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
bycab={n['name'].lower():r for r in read(O/'原逻辑依赖已解包.json')['records'] for n in r['nodes'] if n['flags']&4}
graph=next(r for r in read(O/'十根原对象引用闭包.json')['records'] if r['id']=='29201188');result=[]
for c in graph['original_clips']:
 src=bycab[c['cab']];env=UnityPy.load(src['path']);af=next(o.assets_file for o in env.objects if str(o.assets_file.name).lower()==c['cab']);t=af.objects[int(c['path_id'])].read_typetree();p=E/'原时钟诊断/29201188'/(str(c['path_id'])+'_clip.json');p.write_text(json.dumps(t,ensure_ascii=False,indent=2),encoding='utf-8')
 muscle=t.get('m_MuscleClip',{});clip=muscle.get('m_Clip',{});result.append({'name':t['m_Name'],'tree':str(p),'keys':list(t),'muscle_keys':list(muscle),'clip_keys':list(clip),'bindings':t.get('m_ClipBindingConstant'),'streamed_shape':{k:(len(v) if isinstance(v,list) else v) for k,v in clip.get('m_StreamedClip',{}).items()},'dense_shape':{k:(len(v) if isinstance(v,list) else v) for k,v in clip.get('m_DenseClip',{}).items()},'constant':clip.get('m_ConstantClip')})
(E/'原时钟诊断/29201188/原片段绑定概览.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False)[:9000])

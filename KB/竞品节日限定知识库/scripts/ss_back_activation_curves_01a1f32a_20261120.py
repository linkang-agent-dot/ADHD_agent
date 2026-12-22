"""Extract exact original GameObject activation curves for the ice/fire clock diagnosis."""
import json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'脚本8';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));bycab={}
for r in read(O/'原逻辑依赖已解包.json')['records']:
 for n in r['nodes']:
  if n['flags']&4:bycab[n['name'].lower()]=r
graph=next(r for r in read(O/'十根原对象引用闭包.json')['records'] if r['id']=='29201188');records=[]
for clip in graph['original_clips']:
 source=bycab[clip['cab']];env=UnityPy.load(source['path']);af=next(o.assets_file for o in env.objects if str(o.assets_file.name).lower()==clip['cab']);t=af.objects[int(clip['path_id'])].read_typetree();curves=[]
 for group in ['m_FloatCurves','m_EditorCurves']:
  for c in t.get(group,[]):
   if c.get('attribute')=='m_IsActive':curves.append({'group':group,'path':c['path'],'attribute':c['attribute'],'classID':c.get('classID'),'curve':c['curve']})
 records.append({'clip':t.get('m_Name'),'source_path':source['path'],'source_sha256':source['sha256'],'path_id':clip['path_id'],'muscle_start':clip['muscle_start'],'muscle_stop':clip['muscle_stop'],'settings':t.get('m_AnimationClipSettings'),'activation_curves':curves,'PPtr_curve_count':len(t.get('m_PPtrCurves',[])),'event_count':len(t.get('m_Events',[]))})
out=E/'原时钟诊断/29201188/原父动画激活曲线.json';out.write_text(json.dumps({'records':records,'source_mutated':False,'qualification_not_changed':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(records,ensure_ascii=False)[:13000])

"""Exact original closure and profile for the remaining three owned non-Night effect roots."""
import json,hashlib,os
from pathlib import Path
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303/原脚本4';D=B/'原VisualEffect3';assert not D.exists();D.mkdir();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan=read(B/'取源计划.json');ids=['29200001','29200002','29200019'];plan['selected_roots']=[r for r in plan['selected_roots'] if r['id'] in ids];plan['selected_ids']=ids;assert len(plan['selected_roots'])==3
(D/'十根与依赖下载计划_原生组件10.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');logical=read(B/'全部原逻辑源.json');(D/'原逻辑依赖已解包.json').write_text(json.dumps(logical,ensure_ascii=False,indent=2),encoding='utf-8');byid={r['catalog']['id']:r for r in logical['records']};(D/'roots').mkdir()
for row in plan['selected_roots']:
 source=read(E/'批量303/其余219原根'/(row['id']+'.json'));p=Path(byid[row['bundle']['id']]['path']);assert sha(p)==source['source_sha256'];os.link(p,D/'roots'/(row['id']+'.unity3d'))
for filename in ['ss_city_native_profile_01a1f316_20261120.py','ss_city_object_closure_01a1f316_20261120.py']:
 p=R/filename;code=p.read_text(encoding='utf-8-sig');old="O=E/'官方DLC_0554'";assert code.count(old)==1;code=code.replace(old,'O='+repr(D).replace('WindowsPath','Path'))
 if 'native_profile' in filename:
  old=" assert not counts['MonoBehaviour']";assert code.count(old)==1;code=code.replace(old," assert counts['MonoBehaviour']>=1 and row['id'] in ['29200001','29200002','29200019']")
 else:
  code=code.replace('clips=[];unsupported=[]','clips=[];unsupported=[];supported=[]')
  old="  if obj.type.name=='MonoBehaviour':unsupported.append({'cab':cname,'path_id':str(pid),'type':obj.type.name})";assert code.count(old)==1
  new="""  if obj.type.name=='MonoBehaviour':
   mt=obj.read_typetree();ref=mt['m_Script'];assert ref['m_FileID']==0;st=af.objects[ref['m_PathID']].read_typetree();key=(st['m_AssemblyName'],st['m_Namespace'],st['m_ClassName']);assert key in [('Assembly-CSharp-firstpass','NexgenDragon','RendererSortingLayerRecursiveModifier'),('Kingsgroup.NexgenDragonFramework.Runtime','NexgenDragon','ParticleVisualEffect'),('Kingsgroup.NexgenDragonFramework.Runtime','NexgenDragon','SimpleVisualEffect')],key;supported.append({'cab':cname,'path_id':str(pid),'type':obj.type.name,'original_script':st,'original_source_fields':mt,'restoration_scope':'Original ARM64 visual-effect player branch / original sorting. No added lifecycle or forced playback; all fields must bind exactly. Editor effect core excluded.'})"""
  code=code.replace(old,new);old="'unsupported_MonoBehaviour':unsupported";assert code.count(old)==1;code=code.replace(old,old+",'supported_original_MonoBehaviour':supported")
 exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
print(json.dumps({'profile':str(D),'source_bundles_modified':False},ensure_ascii=False))

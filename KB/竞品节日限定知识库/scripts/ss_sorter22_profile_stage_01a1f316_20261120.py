"""Close the exact29200022 source graph, preserving and identifying its one restored original script."""
import json,hashlib,importlib.util,os
from pathlib import Path
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303/原脚本4';D=B/'原排序22';assert not D.exists();D.mkdir();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();plan=read(B/'取源计划.json');plan['selected_roots']=[r for r in plan['selected_roots'] if r['id']=='29200022'];plan['selected_ids']=['29200022'];assert len(plan['selected_roots'])==1
source=read(E/'批量303/其余219原根/29200022.json');assert len(source['scripts'])==1 and source['scripts'][0]['class']=='RendererSortingLayerRecursiveModifier' and source['scripts'][0]['assembly']=='Assembly-CSharp-firstpass' and source['scripts'][0]['namespace']=='NexgenDragon' and source['scripts'][0]['source_fields']['m_SortingLayerName']=='HUD'
(D/'十根与依赖下载计划_原生组件10.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');logical=read(B/'全部原逻辑源.json');(D/'原逻辑依赖已解包.json').write_text(json.dumps(logical,ensure_ascii=False,indent=2),encoding='utf-8');byid={r['catalog']['id']:r for r in logical['records']};(D/'roots').mkdir();p=Path(byid[plan['selected_roots'][0]['bundle']['id']]['path']);assert sha(p)==source['source_sha256'];os.link(p,D/'roots/29200022.unity3d')
for filename in ['ss_city_native_profile_01a1f316_20261120.py','ss_city_object_closure_01a1f316_20261120.py']:
 p=R/filename;code=p.read_text(encoding='utf-8-sig');old="O=E/'官方DLC_0554'";assert code.count(old)==1;code=code.replace(old,'O='+repr(D).replace('WindowsPath','Path'))
 if 'native_profile' in filename:
  old=" assert not counts['MonoBehaviour']";assert code.count(old)==1;code=code.replace(old," assert counts['MonoBehaviour']==1 and row['id']=='29200022'")
 else:
  code=code.replace('clips=[];unsupported=[]','clips=[];unsupported=[];supported=[]')
  old="  if obj.type.name=='MonoBehaviour':unsupported.append({'cab':cname,'path_id':str(pid),'type':obj.type.name})";assert code.count(old)==1
  new="""  if obj.type.name=='MonoBehaviour':
   mt=obj.read_typetree();ref=mt['m_Script'];assert ref['m_FileID']==0;st=af.objects[ref['m_PathID']].read_typetree();assert st['m_ClassName']=='RendererSortingLayerRecursiveModifier' and st['m_Namespace']=='NexgenDragon' and st['m_AssemblyName']=='Assembly-CSharp-firstpass' and mt['m_SortingLayerName']=='HUD';supported.append({'cab':cname,'path_id':str(pid),'type':obj.type.name,'original_script':st,'original_source_fields':mt,'restoration_scope':'Original native unpatched Start/InitOnce/includeInactive=true/recursive set_sortingLayerName; runtime binding and callback evidence required, no script removal'})"""
  code=code.replace(old,new);old="'unsupported_MonoBehaviour':unsupported";assert code.count(old)==1;code=code.replace(old,old+",'supported_original_MonoBehaviour':supported")
 exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
print(json.dumps({'folder':str(D),'original_source_modified':False,'scope':'Only one original recursive sorter, no other MonoBehaviour allowed'},ensure_ascii=False))

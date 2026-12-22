"""Read-only reachable original materials and exported Shader code for exact two roots."""
import hashlib,re
from pathlib import Path
P=Path(__file__).with_name('ss_city_object_closure_01a1f316_20261120.py')
code=P.read_text(encoding='utf-8-sig').split('records=[];union=set()')[0]
assert code.count("O=E/'官方DLC_0554'")==1
code=code.replace("O=E/'官方DLC_0554'","O=E/'批量303/Shader动态待核2/批001'")
exec(compile(code,str(P),'exec'),globals())
D=E/'来源证据/Shader待核2_1236';D.mkdir(exist_ok=True)
shaders={};records=[]
for root in plan['selected_roots']:
 row=byid[root['bundle']['id']];cab=next(n['name'].lower() for n in row['nodes'] if n['flags']&4)
 af=load(cab);ab=next(o for o in af.objects.values() if o.type.name=='AssetBundle')
 binding=next(v for k,v in ab.read_typetree()['m_Container'] if k==root['resource_key'])
 todo=[(cab,binding['asset']['m_PathID'])];seen=set();mats=[];shader_keys=[]
 while todo:
  cn,pid=todo.pop()
  if (cn,pid) in seen:continue
  seen.add((cn,pid));af=load(cn);obj=af.objects[pid];t=obj.read_typetree()
  if obj.type.name=='Material':mats.append({'cab':cn,'path_id':str(pid),'name':t.get('m_Name'),'tree':t})
  if obj.type.name=='Shader':
   key=cn+'_'+str(pid);shader_keys.append(key)
   if key not in shaders:
    text=obj.read().export();out=D/(key+'.shader.txt');out.write_text(text,encoding='utf-8')
    lines=text.splitlines();hits=[{'line':i+1,'text':s[:500]} for i,s in enumerate(lines) if re.search(r'\b(?:_Time|_SinTime|_CosTime|unity_DeltaTime|_TimeParameters)\b',s)]
    shaders[key]={'cab':cn,'path_id':str(pid),'name':t.get('m_Name') or t.get('m_ParsedForm',{}).get('m_Name'),'export':str(out),'export_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'time_symbol_lines':hits,'time_symbol_line_count':len(hits),'source_bundle':bycab[cn]['path'],'source_bundle_sha256':bycab[cn]['sha256']}
  for ref in pointers(t):
   if not ref['m_PathID']:continue
   target=cn
   if ref['m_FileID']:
    target=af.externals[ref['m_FileID']-1].path.replace('\\','/').split('/')[-1].lower()
    if target in ('unity default resources','unity_builtin_extra'):continue
   assert target in bycab;todo.append((target,ref['m_PathID']))
 records.append({'id':root['id'],'reachable_objects':len(seen),'materials':mats,'shader_keys':shader_keys})
report={'ids':plan['selected_ids'],'records':records,'shaders':shaders,'source_modified':False,'qualified_count':0,'caveat':'Shader source export and symbols alone do not establish visible native motion; native observation required.'}
out=D/'原材质与Shader.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'evidence':str(out),'roots':[{'id':r['id'],'materials':[m['name'] for m in r['materials']],'shaders':r['shader_keys']} for r in records],'shaders':[{k:v for k,v in s.items() if k in ('name','time_symbol_line_count','export')} for s in shaders.values()]},ensure_ascii=False))

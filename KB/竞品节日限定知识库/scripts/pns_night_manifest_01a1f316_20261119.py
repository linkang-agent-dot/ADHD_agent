"""Inspect original ABAsset manifest for nondefault atlas bundle bindings."""
import sys,json,re,hashlib
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
D=Path(r'D:\gamelab_cache\pns_night_01a1f316_20261119')
p=D/'ABAsset';env=UnityPy.load(p.read_bytes());rows=[]
for o in env.objects:
 item={'id':str(o.path_id),'type':o.type.name}
 try:
  t=o.read_typetree();item['keys']=list(t);item['name']=t.get('m_Name');target=D/('ABAsset_'+str(o.path_id)+'.json');target.write_text(json.dumps(t,ensure_ascii=False,indent=2),encoding='utf-8');item['tree']=str(target)
  strings=[]
  def walk(v,path=''):
   if isinstance(v,dict):
    for k,val in v.items():walk(val,path+'/'+str(k))
   elif isinstance(v,list):
    for i,val in enumerate(v):walk(val,path+'/'+str(i))
   elif isinstance(v,str) and re.search(r'(?i)(army32|army33|army34|worldmap|http|version|manifest)',v):strings.append({'path':path,'value':v[:500]})
  walk(t);item['matched_string_count']=len(strings);item['matches_sample']=strings[:20]
 except (ValueError,TypeError) as ex:item['unreadable']=type(ex).__name__
 rows.append(item)
(D/'ABAsset_manifest_probe.json').write_text(json.dumps({'source':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'object_count':len(rows),'rows':rows},ensure_ascii=False)[:10500])

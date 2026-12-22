"""Read existing approved LW records for the peer's13 missing-request questions; do not modify media."""
import json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119';roots=[P/'LW_后半_01a1f316',P/'LW_前半让渡_01a1f316'];ids='16149 16154 16176 16189 16215 16041 16050 16059 16075 16080 16082 16124 16126'.split();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));assert all(r.is_dir() for r in roots)
byid={}
for root in roots:
 m=read(root/'leader已批_汇总/manifest.json');records=m['records'];assert isinstance(records,list)
 for r in records:
  sid=str(r.get('id',r.get('skin_id','')))
  if sid in ids:byid[sid]=(r,root/'leader已批_汇总/manifest.json')
files=subprocess.check_output(['rg','--files','-g','capture_request.json',*[str(r) for r in roots]],encoding='utf-8').splitlines();matches={sid:[p for p in files if sid in Path(p).parts] for sid in ids}
def leaves(v,prefix=''):
 if isinstance(v,dict):
  for k,x in v.items():yield from leaves(x,prefix+'.'+k)
 elif isinstance(v,list):
  for i,x in enumerate(v):yield from leaves(x,prefix+'['+str(i)+']')
 elif isinstance(v,str):yield prefix,v
result=[]
for sid in ids:
 rec,manifest=byid[sid];paths=[]
 for key,value in leaves(rec):
  if any(word in key.lower() for word in ['request','input','native','source','evidence','detail','mp4','frames']):
   if len(value)>2 and value[1]==':' and ('\\' in value or '/' in value):paths.append({'key':key,'path':value,'exists':Path(value).exists()})
 result.append({'id':sid,'approved_manifest':str(manifest),'record_keys':list(rec),'existing_delivery_capture_requests':matches[sid],'existing_record_pointer_candidates':paths})
out=P/'LW_后半_01a1f316/给6a7_原始请求13_1613_初查.json';assert not out.exists();out.write_text(json.dumps({'ids':ids,'records':result,'media_modified':False,'additional_render_started':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'path':str(out),'summary':[{'id':r['id'],'delivery_requests':len(r['existing_delivery_capture_requests']),'existing_record_paths':[p for p in r['existing_record_pointer_candidates'] if p['exists'] and any(w in p['key'].lower() for w in ['request','input','source','evidence'])]} for r in result]},ensure_ascii=False))

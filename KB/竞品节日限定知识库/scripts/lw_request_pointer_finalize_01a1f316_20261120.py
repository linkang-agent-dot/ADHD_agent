"""Finish13 original request pointers from actual evidence directories and record-bound SHA matches."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119';D=P/'LW_后半_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));old=read(D/'给6a7_原始请求13_1613_初查.json');records=[]
def leaves(v,prefix=''):
 if isinstance(v,dict):
  for k,x in v.items():yield from leaves(x,prefix+'.'+k)
 elif isinstance(v,list):
  for i,x in enumerate(v):yield from leaves(x,prefix+'['+str(i)+']')
 else:yield prefix,v
for row in old['records']:
 sid=row['id'];rec=next(r for r in read(Path(row['approved_manifest']))['records'] if str(r['id'])==sid);items={Path(p) for p in row['existing_delivery_capture_requests']}
 for k,v in leaves(rec):
  if isinstance(v,str) and 'evidence_directory' in k and len(v)>2 and v[1]==':':
   f=Path(v)/'capture_request.json'
   if f.is_file():items.add(f)
 requests=[]
 for f in sorted(items):
  b=f.read_bytes();h=hashlib.sha256(b).hexdigest();request=json.loads(b.decode('utf-8-sig'));bindings=[k for k,v in leaves(rec) if v==h];role='original_request_candidate'
  if str(f.parent)==rec.get('original_evidence_directory'):role='approved_detail_original_evidence'
  elif str(f.parent)==rec.get('cover_replacement_proof',{}).get('cover_render_evidence_directory'):role='cover_retake_only_do_not_assume_approved_detail'
  requests.append({'request':str(f),'input_evidence_directory':str(f.parent),'sha256':h,'role':role,'matches_record_SHA_fields':bindings,'request_keys':list(request),'original_request_not_modified':True})
 assert requests,('No original capture request found',sid)
 records.append({'id':sid,'approved_manifest':row['approved_manifest'],'requests':requests,'warning':'16189/16215 keep approved old full interval separate from later cover-only retake. Multiple versions are labeled, not silently chosen.' if sid in ['16189','16215'] else None})
out=D/'给6a7_原始请求13_1615.json';assert not out.exists();out.write_text(json.dumps({'ids':old['ids'],'records':records,'media_modified':False,'new_render_started':False,'all_requests_exist':True,'requests_recovered_for_count':len(records)},ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 给6a7：13款原始请求/原证据指针','', '从各自原批准记录与实际目录反查。未渲染、未改原媒体。16189/16215的封面回补与旧全长分开标记，不把封面取景冒充全长来源。精确SHA及字段匹配见同名JSON。','']
for r in records:
 lines.extend(['## '+r['id'],''])
 for q in r['requests']:lines.append('- '+q['role']+'：`'+q['request']+'`；批准记录SHA字段匹配='+(','.join(q['matches_record_SHA_fields']) or '未在记录中找到同SHA字段，保来源标签供选用'))
 lines.append('')
out.with_suffix('.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print(json.dumps({'json':str(out),'readme':str(out.with_suffix('.md')),'count':len(records),'requests':[{'id':r['id'],'pointers':[{'path':q['request'],'role':q['role'],'SHA_bound':bool(q['matches_record_SHA_fields'])} for q in r['requests']]} for r in records]},ensure_ascii=False))

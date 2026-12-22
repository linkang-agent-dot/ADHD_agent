"""Resolve requested LW source requests from approved evidence pointers, without a tree scan."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--ids',required=True);p.add_argument('--revision',required=True);a=p.parse_args()
assert a.revision.isascii() and a.revision.replace('_','').isalnum()
P=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ids=a.ids.split(',');assert len(ids)==len(set(ids)) and all(x.isdigit() for x in ids)
def leaves(v,key=''):
 if isinstance(v,dict):
  for k,x in v.items():yield from leaves(x,key+'.'+k)
 elif isinstance(v,list):
  for i,x in enumerate(v):yield from leaves(x,key+'['+str(i)+']')
 else:yield key,v
byid={}
for name in ['LW_后半_01a1f316','LW_前半让渡_01a1f316','LW_Nova重试_01a1f316']:
 f=P/name/'leader已批_汇总/manifest.json';assert f.is_file()
 for r in read(f)['records']:
  if str(r.get('id')) in ids:byid[str(r['id'])]=(r,f)
rows=[]
for sid in ids:
 if sid not in byid:rows.append({'id':sid,'unresolved':'ID absent from the two approved manifests'});continue
 r,f=byid[sid];found={};pointers=[]
 for k,v in leaves(r):
  if not isinstance(v,str) or len(v)<3 or v[1]!=':':continue
  if any(w in k.lower() for w in ['request','input','native','source','evidence']):pointers.append({'key':k,'path':v,'exists':Path(v).exists()})
  if 'evidence_directory' not in k:continue
  q=Path(v)/'capture_request.json'
  if not q.is_file():continue
  h=hashlib.sha256(q.read_bytes()).hexdigest();read(q)
  role='approved_detail_original_evidence' if k=='.original_evidence_directory' else ('cover_retake_only_do_not_mix_with_detail' if 'cover' in k.lower() else 'record_evidence_pointer')
  found[str(q)]={'request':str(q),'sha256':h,'role':role,'approved_record_key':k,'matches_record_SHA_fields':[key for key,value in leaves(r) if value==h]}
 # Follow only approved explicit input and cover-proof manifest pointers; no tree guessing.
 source_input=r.get('source_native_input')
 if source_input:
  request_dir=Path(source_input)/'requests';target_hash=r.get('source_capture_request_sha256')
  if request_dir.is_dir() and target_hash:
   for q in request_dir.glob('*.json'):
    h=hashlib.sha256(q.read_bytes()).hexdigest()
    if h!=target_hash:continue
    read(q);found[str(q)]={'request':str(q),'sha256':h,'role':'approved_detail_source_native_input_SHA_exact','approved_record_key':'.source_native_input','matches_record_SHA_fields':[key for key,value in leaves(r) if value==h]}
 proof=r.get('cover_replacement_proof',{}).get('source_frozen_manifest')
 if proof and Path(proof).is_file():
  pm=read(Path(proof));pr=next((x for x in pm.get('records',[]) if str(x.get('id'))==sid),None)
  if pr and pr.get('original_evidence_directory'):
   q=Path(pr['original_evidence_directory'])/'capture_request.json'
   if q.is_file():
    h=hashlib.sha256(q.read_bytes()).hexdigest();read(q)
    found[str(q)]={'request':str(q),'sha256':h,'role':'cover_retake_only_do_not_mix_with_approved_old_detail','approved_record_key':'.cover_replacement_proof.source_frozen_manifest','source_frozen_manifest':proof,'matches_record_SHA_fields':[key for key,value in leaves(pr) if value==h]}
 # Older approved details carry their original evidence beside the detail directory.
 detail=r.get('details',{}).get('path')
 if detail and Path(detail).is_file():
  q=Path(detail).parent.parent/'原证据'/sid/'capture_request.json'
  if q.is_file():
   h=hashlib.sha256(q.read_bytes()).hexdigest();read(q)
   found.setdefault(str(q),{'request':str(q),'sha256':h,'role':'detail_adjacent_candidate_peer_must_match_PNG_metadata','approved_record_key':'.details.path','matches_record_SHA_fields':[key for key,value in leaves(r) if value==h]})
 rows.append({'id':sid,'approved_manifest':str(f),'requests':list(found.values()),'record_pointer_candidates':pointers,'unresolved':None if found else 'No request at approved record evidence directories; retain candidate pointers for peer metadata match'})
out=P/'LW_后半_01a1f316'/('给6a7_原始请求_'+a.revision+'.json');assert not out.exists()
out.write_text(json.dumps({'ids':ids,'records':rows,'all_requested_resolved':all(r.get('requests') for r in rows),'tree_scan':False,'media_modified':False,'new_render_started':False,'warning':'Pointer role is from approved record fields. SHA binding is claimed only where matches_record_SHA_fields is nonempty; peer must match actual PNG probe/done metadata to choose historical versions.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'path':str(out),'resolved':sum(bool(r.get('requests')) for r in rows),'count':len(ids),'unresolved':[r['id'] for r in rows if not r.get('requests')]},ensure_ascii=False))

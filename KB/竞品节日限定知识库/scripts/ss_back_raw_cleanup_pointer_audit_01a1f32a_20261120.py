"""Read-only follow-up for cleanup receipts and original-frame pointers; no media deletions."""
import json,hashlib
from pathlib import Path
S=Path(__file__).resolve().parent;A=S.parent/'美术资产/交付暂存/A主城_20261119';D=A/'SS_后半_01a1f32a';C=Path('C:/ADHD_agent/KB/_自动流水/磁盘清理/统一入口');E=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pointer=read(A/'LW角色发黑_01a1f6a7/冲刺_1356/原98池_剩余14_当前原PNG指针.json');receipt=C/'紧急原帧_LWFront_01a1f32a_20261119_20261120_172650.json';cleanup=read(receipt);print('RECEIPT_SHAPE '+json.dumps({'keys':list(cleanup),'item_count':len(cleanup['items']),'sample':cleanup['items'][0]},ensure_ascii=False)[:1500]);rows=[]
def dicts(v):
 if isinstance(v,dict):
  yield v
  for value in v.values():yield from dicts(value)
 elif isinstance(v,list):
  for value in v:yield from dicts(value)
for r in pointer['records']:
 sid=r['id'];target=Path(r['path']);deleted=[i for i in cleanup['items'] if str(i.get('id'))==sid and i.get('kind')=='raw_zip'];m=Path(r['source']);found=[]
 if m.exists():
  data=read(m)
  for block in dicts(data):
   strings=[v for v in block.values() if isinstance(v,str)];paths=[v for v in strings if v.lower().endswith('.zip') and (sid in v or 'native_frames' in v.lower())];digests=[v for k,v in block.items() if isinstance(v,str) and 'sha' in k.lower() and len(v)==64 and all(c in '0123456789abcdefABCDEF' for c in v)]
   for path in paths:
    for digest in digests:
     obj=E/'原AWM输入/_immutable_objects'/digest;found.append({'manifest_ZIP_path':path,'declared_sha256':digest,'immutable_object_candidate':str(obj),'exists':obj.is_file(),'SHA_matches':sha(obj)==digest if obj.is_file() else None})
 rows.append({'id':sid,'old_path':str(target),'old_exists_now':target.is_file(),'cleanup_raw_ZIP_items':deleted,'manifest_ZIP_hash_cache_candidates':found})
ss=[]
for batch in read(D/'范围与进度.json')['review_batches']:
 for r in read(Path(batch['manifest']))['records']:
  missing=[k for k in ['cover','detail','mp4','original_frames'] if not Path(r[k]['path']).is_file()]
  if missing:ss.append({'id':r['id'],'manifest':batch['manifest'],'missing':missing,'paths':{k:r[k]['path'] for k in missing}})
out=D/'只读协查_已上线原帧清理与旧指针.json';out.write_text(json.dumps({'cleanup_receipt':str(receipt),'cleanup_receipt_sha256':sha(receipt),'LW_records':rows,'SS_current60_missing_media':ss,'source_or_media_changed_by_this_audit':False,'new_qualification_count':0},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'proof':str(out),'LW':[{'id':r['id'],'old_exists_now':r['old_exists_now'],'cleanup_matches':len(r['cleanup_raw_ZIP_items']),'cache_matches':[c for c in r['manifest_ZIP_hash_cache_candidates'] if c['SHA_matches']]} for r in rows],'SS_missing_media_count':len(ss),'SS_missing':ss},ensure_ascii=False)[:10000])

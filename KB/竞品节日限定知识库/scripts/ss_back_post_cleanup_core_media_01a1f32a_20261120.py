"""Fresh core-media SHA check; record authorized raw retirement without changing frozen manifests."""
import json,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(4*1024*1024),b''):h.update(block)
 return h.hexdigest()
tasks=[];raw=[]
for b in read(D/'范围与进度.json')['review_batches']:
 for r in read(Path(b['manifest']))['records']:
  for key in ['cover','detail','mp4']:tasks.append((r['id'],key,r[key],b['manifest']))
  if not Path(r['original_frames']['path']).is_file():raw.append({'id':r['id'],'original_archive':r['original_frames'],'frozen_manifest':b['manifest'],'source_archive_absent_now':True})
def check(t):
 sid,key,info,manifest=t;p=Path(info['path']);return {'id':sid,'kind':key,'path':str(p),'exists':p.is_file(),'bytes_match':p.is_file() and p.stat().st_size==info['bytes'],'SHA_match':p.is_file() and sha(p)==info['sha256'],'frozen_manifest':manifest}
with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(check,tasks))
p=D/'原帧清理后_60款核心媒体新鲜核验.json';p.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'core_media_count':len(results),'all_core_media_SHA_match':all(r['SHA_match'] and r['bytes_match'] for r in results),'core_media':results,'raw_archives_absent_count':len(raw),'raw_archives_absent':raw,'historical_self_review_count':60,'ready_count':0,'approval_not_inferred_from_cleanup':True,'frozen_manifests_unchanged':True,'source_or_media_mutated_by_this_check':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'proof':str(p),'core_media':len(results),'all_SHA_match':all(r['SHA_match'] and r['bytes_match'] for r in results),'missing_raw_archives':len(raw)},ensure_ascii=False))

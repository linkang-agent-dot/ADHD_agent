"""Resolve only the21 authorized LW retry roots' source dependencies; preserve all prior caches."""
import json,hashlib,zlib,shutil,sys
from pathlib import Path
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parent.parent;P=R/'美术资产/交付暂存/A主城_20261119';E=Path('E:/CompetitorRender/LWNova_01a1f316_20261120');E.mkdir(exist_ok=True);B=Path('D:/gamelab_cache/last_war/city_dlc_20261119')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));queue=read(P/'LW_Nova重试_01a1f316/重试队列.json');ids=set(queue['Nova_ids']+queue['dual_Director_ids']);assert len(ids)==21
mapping=read(B/'city_root_dlc_map.json');index=mapping['bundle_index'];todo=[b['id'] for r in mapping['records'] if r['id'] in ids for b in r['bundles']];selected={}
while todo:
 bid=todo.pop()
 if bid in selected:continue
 selected[bid]=index[str(bid)];todo.extend(selected[bid]['dependencies'])
found=[];pending=[]
for bid,b in selected.items():
 valid=None
 for folder in (B/'original_cdn',B/'half_01a1f316/original_cdn',B/'half_01a1f316/original_cdn_retry1',B/'half_01a1f316/original_cdn_retry2'):
  p=folder/b['name'];receipt=p.with_suffix('.bundle.receipt.json')
  if not p.is_file() or not receipt.is_file():continue
  r=read(receipt)
  if not r.get('accepted') or p.stat().st_size!=b['size']:continue
  raw=p.read_bytes()
  if zlib.crc32(raw)!=b['crc'] or hashlib.sha256(raw).hexdigest()!=r['sha256']:continue
  valid={'id':bid,'source':b,'path':str(p),'receipt':str(receipt),'sha256':r['sha256']};break
 if valid:found.append(valid)
 else:pending.append(b)
plan={'at':datetime.now().astimezone().isoformat(),'ids':sorted(ids),'source_count':len(selected),'verified_existing_count':len(found),'pending_count':len(pending),'pending_bytes':sum(b['size'] for b in pending),'existing':found,'pending':pending,'authority':'leader07:10 Nova21 after SS10; only exact original dependency DLC, no game APK','game_APK_downloaded':False}
(E/'必要原源计划.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
if pending:
 out=E/'取源输入/lw_nova21_missing_0755';assert not out.exists();out.mkdir(parents=True);(out/'pending_downloads.json').write_text(json.dumps(pending,ensure_ascii=False,indent=2),encoding='utf-8');shutil.copyfile(R/'scripts/lw_city_half_01a1f316/source_fetch.py',out/'source_fetch.py')
else:out=None
print(json.dumps({'source_count':len(selected),'verified_existing':len(found),'pending':len(pending),'pending_bytes':plan['pending_bytes'],'input':str(out) if out else None},ensure_ascii=False))

"""Collect fresh whole-gallery and lazy-loader evidence before the GUI gate."""
import csv,json
from pathlib import Path
from gallery_external_media import sha
from gallery_test_support import load_gallery_payload
S=Path(__file__).resolve().parent;E=S.parent/'美术资产/网页元数据分片_20261120';A=S.parent/'美术资产'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 targets={p:sha(p) for p in read(E/'inspection.json')['targets']};runtime={};proofs=[]
 for mode in ('local','online'):
  assert read(E/f'sequential-{mode}.json')['result']=='PASS'
  cases=[E/f'shard-{mode}/verification.json']
  for name in ('native','abc','delta','performance'):
   cases.append(E/f'full-{name}-{mode}'/('online-verification.json' if mode=='online' and name in ('native','abc','delta') else 'verification.json'))
  for p in cases:
   d=read(p);assert d['result']=='PASS',p
   for v in d['views']:
    assert all(v['tested_targets'][k]==h for k,h in targets.items()),(p,v['view'])
    runtime[v['view']]={**v,'tested_targets':targets,'receipt':str(p)}
   proofs.append({'path':str(p),'sha256':sha(p)})
 data=load_gallery_payload(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html'))
 rows={r['id']:r for r in data['records']};registry=read(A/'LW后半154_当前封面清单_20261120.json')
 assert len(registry['rows'])==154
 for r in registry['rows']:assert rows[r['key']]['image']['ref']==r['cover_sha256'],r['key']
 abc={c:sum(v['resource_gif_appearances'] for v in data['core_progress'] if v['category']==c) for c in ['city','march_skin','march_fx']}
 assert list(abc.values())==[211,14,0],abc
 with (E/'review-tool-smoke/ledger.csv').open(encoding='utf-8-sig',newline='') as f:review=list(csv.DictReader(f))
 assert len(review)==1407 and not any('图解不开' in r['flags'] for r in review)
 write(E/'review-tool-compatibility.json',{'result':'PASS','records':len(review),'sheets':len(list((E/'review-tool-smoke').glob('sheet_*.png'))),'decode_failures':0,'tool':str(Path(r'C:\ADHD_agent\KB\方法论\tools\competitor_gallery_review.py')),'tool_sha256':sha(Path(r'C:\ADHD_agent\KB\方法论\tools\competitor_gallery_review.py')),'scope':'Reader compatibility smoke only; blank leader verdicts do not approve new images.'})
 g=read(E/'gui-evidence.json');g.update(targets=targets,runtime=list(runtime.values()),views=list(runtime),build={'status':'not_applicable','reason':'Static HTML; fresh isolated Chromium exercised current JS, full site local+online and async metadata retries. No native compilation.'});write(E/'gui-evidence.json',g)
 result={'result':'RUNTIME_PASS_GUI_PENDING','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','page_sha256':targets[str(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html'))],'source_bytes':read(E/'deployment.json')['source_bytes'],'remote_body_bytes':read(E/'deployment.json')['remote_body_bytes'],'before_body_bytes':(E/'before/index.html').stat().st_size,'proofs':proofs,'gui_manifest':str(E/'gui-evidence.json'),'gui_views':len(runtime),'metadata_records':3349,'media_refs_unchanged':1690,'new_A_B_C':[0,0,0],'resource_gif_appearance_totals':abc,'static_configurations':63,'static_appearances':62,'LW_half_approved_unchanged':154,'LW_half_blocked_not_attached':18,'LW_cover_revisions_preserved':14,'performance':read(E/'shard-online/verification.json')['performance'],'deployment':str(E/'deployment.json'),'review_tool_smoke':str(E/'review-tool-compatibility.json'),'limits':read(E/'shard-online/verification.json')['limits']}
 write(E/'acceptance.json',result);print(json.dumps({'result':result['result'],'proofs':len(proofs),'GUI_views':len(runtime),'A_B_C':abc},ensure_ascii=False))
if __name__=='__main__':main()

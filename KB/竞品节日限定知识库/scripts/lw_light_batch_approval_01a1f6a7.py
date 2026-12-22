"""Bind an explicit leader batch approval to an exact frozen manifest/media set. Never publish or mutate review."""
import argparse,json,hashlib,copy
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--label',required=True);ap.add_argument('--expected-sha',required=True);ap.add_argument('--dispatch-at',required=True);ap.add_argument('--statement',required=True);ap.add_argument('--source-manifest',help='Exact frozen source when retained on D; must match immutable150 index');a=ap.parse_args()
R=Path(__file__).resolve().parent.parent;C=R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while chunk:=f.read(4*1024*1024):h.update(chunk)
 return h.hexdigest()
assert a.label and all(c.isalnum() or c in '_-' for c in a.label)
source=Path(a.source_manifest) if a.source_manifest else C/('报审_修复'+a.label)/'manifest.json'
assert source in [root/('报审_修复'+a.label)/'manifest.json' for root in [C,D]],'Source must be the exact owned C/D review path'
expected=a.expected_sha.lower();assert sha(source)==expected
m=read(source);visual=read(source.parent/'逐款视觉复核.json');assert visual['source_manifest_sha256']==expected and visual['self_visual_review']=='passed' and 1<=m['count']<=10
index_pointer=read(C/'冲刺_1356/150款报审总索引_当前指针.json');index=Path(index_pointer['path']);assert sha(index)==index_pointer['sha256'];all_records={r['id']:r for r in read(index)['records']};records=[]
for old in m['records']:
 record=copy.deepcopy(old);local=all_records[record['id']];assert local['manifest_sha256']==expected and local['manifest']==str(source)
 for kind in ['cover','detail','mp4','original_frames']:
  native=local[kind];assert native['sha256']==record[kind]['sha256'];p=Path(native['path']);assert p.is_file() and p.stat().st_size==native['bytes'] and sha(p)==native['sha256'];record[kind]=copy.deepcopy(native)
 record.update(qualified=True,leader_verdict='approved',ready_for_gallery=True,approval_dispatch_at=a.dispatch_at,delivery_type='approved same-ID media replacement; keep original metadata/labels; awaiting night publication receipt')
 records.append(record)
assert [r['id'] for r in records]==m['ids'];received=datetime.now().astimezone().isoformat();dispatch=datetime.fromisoformat(a.dispatch_at);out=D/('leader已批_'+a.label+'_'+dispatch.strftime('%H%M'));assert not out.exists();out.mkdir()
approved={'received_at':received,'authority':'User-forwarded leader linkang-25 dispatch; approval scope only this frozen batch','dispatch_at':a.dispatch_at,'statement':a.statement,'source_review_manifest':str(source),'source_review_manifest_sha256':expected,'source_review_manifest_unmodified':True,'ids':m['ids'],'count':len(records),'records':records,'leader_verdict':'approved','ready_for_gallery':True,'night_media_replacement_authorized':True,'publication_receipt_received':False,'new_appearance_count':0,'old_ID_metadata_labels_unchanged':True,'old_media_retained':True,'web_modified':False}
target=out/'approved_manifest.json';target.write_text(json.dumps(approved,ensure_ascii=False,indent=2),encoding='utf-8');digest=sha(target)
mapping={'approved_manifest':str(target),'approved_manifest_sha256':digest,'only_replace_media':True,'preserve_IDs_labels_configuration':True,'retain_old_media_as_history':True,'publication_receipt_received':False,'records':[{k:r[k] for k in ['id','key','name','cover','detail','mp4','original_frames']} for r in records]};(out/'夜班媒体替换_已批.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
state_path=C/'冲刺_1356/状态.json';state=read(state_path);events=state.setdefault('LW_bulk_approval_events',[]);assert not any(e['source_manifest_sha256']==expected for e in events),'Existing approval must be reused, not duplicated'
event={'ids':m['ids'],'source_manifest':str(source),'source_manifest_sha256':expected,'approved_manifest':str(target),'approved_manifest_sha256':digest,'dispatch_at':a.dispatch_at,'received_at':received};events.append(event);state.update(checkpoint_at=received,current_phase='150 bulk self-reviewed; explicit approved media batches tracked separately, night publication pending');state_path.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
(C/'冲刺_1356'/('批量已批_'+a.label+'_'+dispatch.strftime('%H%M')+'_当前指针.json')).write_text(json.dumps(event,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'README.md').write_text('# LW '+a.label+'：leader已批，待夜班媒体替换\n\n精确ID：'+', '.join(m['ids'])+'。\n\n批准派单：'+a.dispatch_at+'；本窗实际收到并绑定：'+received+'。冻结报审SHA '+expected+'，原报审manifest逐字节未改；40媒体文件实际大小/SHA新鲜核验通过。16100如有本地补取，须同原冻结SHA。\n\n夜班按`夜班媒体替换_已批.json`仅换媒体，保ID/原标签/配置，旧媒体转历史不删。此为批准凭据，尚未收到实际替换上线回执；已批不等于已上线，新的原帧暂不清。\n',encoding='utf-8')
readme=out/'README.md';readme.write_text(readme.read_text(encoding='utf-8').replace('40媒体文件',str(len(records)*4)+'媒体文件'),encoding='utf-8')
assert sha(source)==expected
print(json.dumps(event,ensure_ascii=False))

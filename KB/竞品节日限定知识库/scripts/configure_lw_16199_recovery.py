"""Freeze the one newly approved key from final38; never reapply the prior37."""
import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';E=A/'网页验收_LW后半救回16199_20261120'
cfg=json.loads((A/'网页验收_LW第七批原DLC10_20261120/batch.json').read_text(encoding='utf-8'))
cfg.update(title='LW后半救回16199',evidence_dir=str(E),source_manifest=str(A/'交付暂存/A主城_20261119/LW_后半_01a1f316/最终报审_38ID_0205/manifest.json'),ids=['16199'],authority_label='LEADER_DISPATCH 2026-11-20 03:52 one recovered16199 from final38; other37 already live',authority_text='# 收到的leader派单原文（2026-11-20 03:52）\n\n已批待接（分片后接）：LW后半救回16199一个（交付暂存\\A主城_20261119\\LW_后半_01a1f316最后一批38清单里，其余37已上线勿重接）。\n',selection_note='Only recovered16199 is newly approved by this dispatch. Source final38 minus the exact already-published37 equals16199; preserve all prior37 media and all154 current approved half covers including14 cover revisions. Remaining17 blocked IDs stay excluded. Preserve original Signal/native component limitations; no new render or capture.',quality_warning_ids=[],expected_A=222,expected_batches_since_full=2,contact_name='LW后半救回16199_首中帧',marker='lw-half-recovered16199-current',upload_archive_path='E:/KB_归档/竞品图库_已上传tar_20261120/lw-half-recovered16199-0352-media.tar.gz',attach_adapter='timeline_half')
assert not (E/'batch.json').exists()
m=json.loads(Path(cfg['source_manifest']).read_text(encoding='utf-8'));assert isinstance(m,dict) and len(m['records'])==38
old=json.loads((A/'网页验收_LW后半最后37_20261120/batch.json').read_text(encoding='utf-8'));assert {r['id'] for r in m['records']}-set(old['ids'])=={'16199'}
row=next(r for r in m['records'] if r['id']=='16199');assert row['qualified'] and row['source_snapshot_verified']
(E/'batch.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','source_count':38,'existing_unchanged':37,'new_key':row['key'],'dynamic':row['has_dynamic'],'cover_SHA':row['cover']['sha256'],'source_counts':row['source_counts'],'Signal':row.get('original_native_empty_signal_receiver'),'qualification_scope':row.get('qualification_scope'),'display_warnings':row.get('display_warnings'),'native_component_evidence':row.get('native_component_evidence')},ensure_ascii=False))

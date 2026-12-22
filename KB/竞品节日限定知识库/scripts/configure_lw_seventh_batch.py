"""Freeze only the ten IDs in the received 03:44 approval."""
import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';E=A/'网页验收_LW第七批原DLC10_20261120'
cfg=json.loads((A/'网页验收_LW第六批原DLC10_20261120/batch.json').read_text(encoding='utf-8'))
cfg.update(title='LW第七批原DLC10',evidence_dir=str(E),source_manifest=str(A/'交付暂存/A主城_20261119/LastWar_第七批10配置10外观/manifest.json'),ids='16048,16053,16074,16134,16102,16115,16142,16111,16113,16119'.split(','),authority_label='LEADER_DISPATCH 2026-11-20 03:44 exact10 nativeDLC seventh batch after sharding',authority_text='# 收到的leader派单原文（2026-11-20 03:44）\n\n已批待接（分片完成后再接）：交付暂存\\A主城_20261119\\LastWar_第七批10配置10外观\\manifest.json，精确10个：16048,16053,16074,16134,16102,16115,16142,16111,16113,16119；16115/16142标主体偏小·待重取景。\n',quality_warning_ids=['16115','16142'],expected_A=221,expected_batches_since_full=1,contact_name='LW第七批原DLC10_首中帧',marker='lw-native-seventh10-current',upload_archive_path='E:/KB_归档/竞品图库_已上传tar_20261120/lw-native-seventh10-0344-media.tar.gz',selection_note='Only the ten explicitly approved IDs after metadata sharding and strict <8MB/<2s acceptance. Preserve prior154 covers and14 cover revisions, all existing full media and18 blocked half IDs. 16115/16142 must keep small-body warnings. Retain source shader/lighting/contracted-form limitations; no new renders.')
assert not (E/'batch.json').exists()
(E/'batch.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
m=json.loads(Path(cfg['source_manifest']).read_text(encoding='utf-8'));assert isinstance(m,dict) and isinstance(m['records'],list)
rows=[r for r in m['records'] if r['key'] in {'last_war-skin-'+i for i in cfg['ids']}];assert len(rows)==10 and m['appearance_count']==10
print(json.dumps({'result':'PASS','source_records':len(m['records']),'exact_keys':[r['key'] for r in rows],'qualified':all(r['qualified'] for r in rows),'evidence_backing':str(E.resolve())},ensure_ascii=False))

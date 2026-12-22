"""Resolve old-workspace ambiguity by the actual approved delivery's visual review and original receipt."""
import json,hashlib
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/16027已批旧来源绑定');assert not D.exists();D.mkdir();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/LastWar原Timeline_诊断16027_0520';visual=A/'视觉核验.json';receipt=A/'原证据/device_receipt.json';job=read(visual)['source_job'];assert read(receipt)['job']==job
raw=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/余5原裁框像素消歧/result/out/original_workspace_probe.json');r=next(r for r in read(raw)['records'] if r['id']=='16027');hits=[h for h in r['hits'] if h['source_job']==job];assert len(hits)==1 and hits[0]['receipt_sha256']==sha(receipt) and hits[0]['all_original_frame_files_present']
scope=next(r for r in read(Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/approved_scope.json'))['records'] if r['id']=='16027')
derived={'at':datetime.now().astimezone().isoformat(),'derived_selection_not_new_remote_probe':True,'source_probe':str(raw),'source_probe_SHA256':sha(raw),'published_visual_review':str(visual),'published_visual_review_SHA256':sha(visual),'published_device_receipt':str(receipt),'receipt_SHA256':sha(receipt),'records':[{'id':'16027','hits':hits}],'other_workspace_preserved':True}
(D/'批准来源选择.json').write_text(json.dumps(derived,ensure_ascii=False,indent=2),encoding='utf-8');(D/'plan.json').write_text(json.dumps({'rows':[{'id':'16027','legacy_deleted_ZIP':scope['approved_record']['original_frames']}]},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'selected_job':job,'workspace':hits[0]['workspace'],'evidence':str(D/'批准来源选择.json')},ensure_ascii=False))

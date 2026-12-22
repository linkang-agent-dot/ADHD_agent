"""Resolve an audit false positive only from existing accepted runtime/source evidence, without modifying media."""
import json,hashlib,zipfile,io,argparse,sys
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--reviewed',action='store_true');a=ap.parse_args();R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');P=D/'已用V28无需重渲_16023';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();state=A/'LW角色发黑_01a1f6a7/冲刺_1356/状态.json'
if a.reviewed:
 m=read(P/'audit.json');assert m['id']=='16023' and m['neutral_runtime_verified'] and m['source_null_slot_frames_checked']==180
 evidence={'id':'16023','evidence':str(P/'audit.json'),'sha256':sha(P/'audit.json'),'reason':'Original accepted runtime already uses exact approved V28 pipeline and one native visible neutral light; original null material boundary retained, no new replacement needed','at':datetime.now().astimezone().isoformat(),'leader_verdict':'pending source audit review'}
 s=read(state);rows=s.setdefault('LW_no_replacement_resolutions',[])
 if not any(r['id']=='16023' for r in rows):rows.append(evidence)
 state.write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8');(P/'逐款视觉复核.json').write_text(json.dumps(dict(evidence,self_visual_review='Viewed original full-cycle first/middle/last: body complete; declared original null slot retained; no new media generated'),ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(evidence,ensure_ascii=False));raise SystemExit()
assert not P.exists();P.mkdir();source=A/'LastWar原空槽诊断_QQ2_0808';evidence=source/'原证据/16023';snapshot=A/'原宿主_v29-null-diagnostics-native-0809';frozen=read(snapshot/'manifest.json');light=read(evidence/'neutral_light_probe.json');receipt=source/'原证据/device_receipt.json';rec=next(r for r in read(D/'余19原workspace续查/原PNG回收14/回收验证.json')['records'] if r['id']=='16023')
assert read(receipt)['job']==rec['source_job'] and sha(receipt)==rec['original_receipt_SHA256'];assert light['native_visible_lights']==1 and 'LightData|OcclusionProbe' in light['per_object_flags']
assert sha(snapshot/'LwNativePipelineAsset.cs')=='44e3570dbdbc86c41c0c49fda1d333be219e275d606bc40bfd79b36d7a77eaad'
assert sha(Path(frozen['apk_preserved_in_immutable_input']))==frozen['apk_sha256']=='d6cbe2f6ea55f9483b35d82f51ae3e9ca97cea759cfe330b4f6f494965bbe69a'
request=read(evidence/'capture_request.json');nullproof=read(evidence/'original_unassigned_materials.json');assert sha(evidence/'original_unassigned_materials.json')==request['sourceUnassignedMaterialProof']['sha256'];assert request['sourceUnassignedMaterialDiagnosticOnly'] and len(request['originalUnassignedMaterialDiagnostics'])==1
assert nullproof['records'][0]['rendererType']=='MeshRenderer' and nullproof['records'][0]['nullSlots']==[0]
archive=Path(rec['local_archive']);assert sha(archive)==rec['archive_SHA256'];sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');from PIL import Image,ImageDraw,ImageFont
with zipfile.ZipFile(archive) as z:
 done=json.loads(z.read('done.json'));probe=json.loads(z.read('probe.json'));frames=[json.loads(x) for x in z.read('frames.jsonl').decode('utf-8-sig').splitlines() if x.strip()];assert done['capture_complete'] and not done['failed'] and done['diagnosticOnly'] and len(frames)==done['frames']==180 and probe['sourceCountsMatch']
 for row in frames:
  slots=row['originalUnassignedMaterialStates'];assert len(slots)==1 and slots[0]['material']=='<original source PPtr0; retained diagnostic>' and slots[0]['shader']=='<none>' and slots[0]['supported'] is False
 sheet=Image.new('RGB',(1536,560),'#25282e');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
 for n,i in enumerate([0,len(frames)//2,len(frames)-1]):
  im=Image.open(io.BytesIO(z.read('frames/'+frames[i]['file']))).convert('RGB');im.thumbnail((512,512));sheet.paste(im,(512*n+(512-im.width)//2,36));draw.text((512*n+10,5),'16023 原V28 frame '+str(i),font=font,fill='white')
 sheet.save(P/'旧原帧复核.png')
m={'at':datetime.now().astimezone().isoformat(),'id':'16023','classification':'existing accepted source already has V28 lighting; no duplicate replacement proposed','neutral_runtime_verified':True,'native_visible_lights':1,'per_object_flags':light['per_object_flags'],'pipeline_sha256':sha(snapshot/'LwNativePipelineAsset.cs'),'source_snapshot':str(snapshot/'manifest.json'),'source_snapshot_sha256':sha(snapshot/'manifest.json'),'original_APK_sha256':frozen['apk_sha256'],'old_source_job':rec['source_job'],'old_receipt_sha256':sha(receipt),'old_neutral_light_probe':str(evidence/'neutral_light_probe.json'),'old_neutral_light_probe_sha256':sha(evidence/'neutral_light_probe.json'),'recovered_original_PNG':str(archive),'recovered_original_PNG_sha256':sha(archive),'source_null_slot_frames_checked':180,'source_null_material_proof':str(evidence/'original_unassigned_materials.json'),'source_null_material_proof_sha256':sha(evidence/'original_unassigned_materials.json'),'source_null_slot_label_retained':True,'new_media_count':0,'old_media_modified':False,'web_modified':False,'leader_verdict':'pending source audit review'}
(P/'audit.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(m,ensure_ascii=False))

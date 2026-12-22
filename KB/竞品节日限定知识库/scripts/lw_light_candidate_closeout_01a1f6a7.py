"""Summarize reviewed candidates for leader/night handoff. Never approve or publish media."""
import json,hashlib,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';C=A/'LW角色发黑_01a1f6a7';S=C/'冲刺_1356';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');P=D/'150款报审总索引';P.mkdir(exist_ok=True);read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=read(S/'状态.json');events=s['LW_bulk_review_events'];ids={r['id'] for r in events};samples={'16166','16216','16054'};resolutions=s.get('LW_no_replacement_resolutions',[]);resolved={r['id'] for r in resolutions};pool=set(read(A/'LW角色发黑_修复清单_20261120.json')['repair_candidate_ids'])|set(read(S/'筛外182_视觉补列候选.json')['candidate_ids'])
assert len(events)==len(ids)==150 and len(pool)==154 and resolved=={'16023'} and not ids&samples and not ids&resolved and pool==ids|samples|resolved
current=read(S/'当前进度与接管.json');assert current['total_comparison_remaining']==0 and current['unreturned_device_jobs']==[]
batches={};records=[]
for event in events:
 p=Path(event['manifest']);digest=sha(p);visual=read(p.parent/'逐款视觉复核.json');assert visual['source_manifest_sha256']==digest and visual['self_visual_review']=='passed'
 m=read(p);record=next(r for r in m['records'] if r['id']==event['id']);assert m['source_shader_material_texture_changes'] is False and record['cover']['duration_ms']==6000 and record['cover']['bytes']<=3*2**20
 for kind in ['cover','detail','mp4']:
  f=Path(record[kind]['path']);assert f.is_file() and f.stat().st_size==record[kind]['bytes'],(event['id'],kind,str(f))
 original=record['original_frames'];extra_proof=None
 if original.get('local') is False:
  supplement=p.parent/(event['id']+'_PNG补取回执.json');extra=read(supplement);assert extra['matches_frozen_original_frames_sha256'] and extra['original_frames']['sha256']==original['sha256'];original=extra['original_frames'];extra_proof={'path':str(supplement),'sha256':sha(supplement)}
 f=Path(original['path']);assert f.is_file() and f.stat().st_size==original['bytes']
 records.append({'id':event['id'],'key':record['key'],'manifest':str(p),'manifest_sha256':digest,'cover':record['cover'],'detail':record['detail'],'mp4':record['mp4'],'original_frames':original,'PNG_supplement_proof':extra_proof,'preserve_existing_ID_labels_and_metadata':True,'new_version_leader_verdict':'pending','ready_for_gallery':False})
 batches[str(p)]={'path':str(p),'sha256':digest,'ids':m['ids'],'contacts':m['contacts'],'decoded_cover_contacts':m['decoded_cover_contacts']}
for resolution in resolutions:assert sha(Path(resolution['evidence']))==resolution['sha256']
summary={'at':datetime.now().astimezone().isoformat(),'candidate_pool':154,'bulk_reviewed':150,'method_approved_samples':sorted(samples),'no_replacement_source_audits':resolutions,'remaining_capture':0,'unreturned_device_jobs':[],'new_appearance_count':0,'received_official_replacement_receipts':len(s['official_replacement_ids']),'new_media_leader_approval_required':True,'website_modified':False,'old_media_modified':False,'source_bundles_shaders_materials_textures_modified':False,'batches':list(batches.values()),'records':records,'disk_free_GiB':{x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in ['C','D','E']}}
(P/'manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# LW 150款新媒体待批总索引','','154候选池＝150款批量已自验报审＋3款已批方法样本＋16023原已含V28、保旧媒体。采集余0；新版本逐批待leader批准，正式替换仅按收到回执统计。新增外观0，ID和原空槽/偏小/手动原片段标签不改。','','索引含精确ID、冻结批次SHA、接触表和全部本地GIF/MP4/新原帧ZIP指针。16100通过同SHA补取回执指向本地，原批manifest未改。旧版本保历史但不删。','','|批次|ID|manifest SHA|','|---|---|---|']
for batch in batches.values():lines.append('|'+str(Path(batch['path']).parent)+'|'+', '.join(batch['ids'])+'|'+batch['sha256']+'|')
lines+=['','16023独立来源复核：'+resolutions[0]['evidence']+'（同管线44e3570d、原APK d6cbe2f6、原主光1、两项旗标，180帧原空Mesh槽不填）。','','下一步：leader逐批批准冻结版本；夜班按媒体指针替换，保ID/标签/配置；收到正式回执后再记替换，不凭旧ID继承新版本批准。未批准或未上线的新原帧不清理。','']
(P/'README.md').write_text('\n'.join(lines),encoding='utf-8')
for batch in batches.values():
 p=Path(batch['path']).parent/'README.md';text=p.read_text(encoding='utf-8');changed=text.replace('全GIF/MP4已落E','全GIF/MP4已落本批编码目录（路径见manifest）')
 if changed!=text:p.write_text(changed,encoding='utf-8')
pointer={'at':summary['at'],'path':str(P/'manifest.json'),'sha256':sha(P/'manifest.json'),'bulk_reviewed':150,'method_samples':3,'existing_V28_no_replacement':['16023'],'remaining_capture':0,'leader_new_media_verdict':'pending','not_publication_receipt':True};(S/'150款报审总索引_当前指针.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(pointer,ensure_ascii=False))

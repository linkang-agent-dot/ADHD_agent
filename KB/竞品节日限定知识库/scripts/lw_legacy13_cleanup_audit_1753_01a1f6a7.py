"""17:53: exact D/E aliases plus deletion receipts, no new search/recovery jobs and no rerender."""
import json,hashlib,os
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';C=A/'LW角色发黑_01a1f6a7';S=C/'冲刺_1356';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while chunk:=f.read(4*1024*1024):h.update(chunk)
 return h.hexdigest()
norm=lambda p:str(p).replace('\\','/').lower();root_names=['LWFront_01a1f32a_20261119','LWNova_01a1f316_20261120','LWFrontTransfer_01a1f316_20261120'];roots=[]
for name in root_names:
 for base in ['D:/CompetitorRender_fromE','E:/CompetitorRender']:
  p=Path(base)/name;roots.append({'path':str(p),'exists':p.is_dir(),'is_junction':p.is_junction() if p.exists() else False,'resolved':str(p.resolve()) if p.exists() else None})
receipt_root=Path('C:/ADHD_agent/KB/_自动流水/磁盘清理/统一入口');receipts=[]
for name in root_names:
 p=receipt_root/('紧急原帧_'+name+'_20261120_172650.json');assert p.is_file();m=read(p);assert m['execute'] and m['protected_check']=='PASS';receipts.append({'path':str(p),'sha256':sha(p),'data':m})
pointer=read(S/'原98风险池_26款去向_当前指针.json');assert sha(Path(pointer['json']))==pointer['sha256'];ids=read(Path(pointer['json']))['other14_ids'];assert len(ids)==14 and '15011' in ids
scope={r['id']:r for r in read(E/'approved_scope.json')['records']};state=read(S/'状态.json');events={r['id']:r for r in state['LW_bulk_review_events']};restored={};proof_files=[D/'余19原workspace续查/原PNG回收14/回收验证.json',D/'原作业旧PNG恢复_16024/回收验证.json',D/'16027已批旧来源绑定/原PNG回收1/回收验证.json',D/'余5原裁框像素消歧/原PNG回收4/回收验证.json']
for p in proof_files:
 m=read(p);records=m.get('records') or [dict(m,id='16024')]
 for r in records:restored[r['id']]={**r,'recovery_proof':str(p),'recovery_proof_sha256':sha(p)}
rows=[]
for sid in ids:
 old=scope[sid]['approved_record'];raw=old['original_frames'];original=Path(raw['path']);aliases={norm(original):original}
 for name in root_names:
  for prefix in [Path('D:/CompetitorRender_fromE')/name,Path('E:/CompetitorRender')/name]:
   try:relative=original.relative_to(prefix)
   except ValueError:continue
   for base in ['D:/CompetitorRender_fromE','E:/CompetitorRender']:
    p=Path(base)/name/relative;aliases[norm(p)]=p
 matches=[]
 for receipt in receipts:
  for item in receipt['data']['items']:
   if item.get('status')=='deleted' and str(item.get('id'))==sid and item.get('kind')=='raw_zip' and norm(item['path']) in aliases:
    assert raw.get('bytes') is None or item['bytes']==raw['bytes'];matches.append({'receipt':receipt['path'],'receipt_sha256':receipt['sha256'],'deleted_item':item})
 live=[str(p) for p in aliases.values() if p.is_file()];row={'id':sid,'legacy_declared_archive':raw,'D_E_alias_checks':[{'path':str(p),'exists':p.is_file()} for p in aliases.values()],'exact_archive_deletion_receipts':matches,'classification':'exact archive deleted by authorized cleanup' if matches else 'archive retained/current alias readable' if live else 'missing path without exact deletion evidence','legacy_live_aliases':live}
 if sid in restored:
  rec=restored[sid];p=Path(rec['local_archive']);assert p.is_file() and sha(p)==rec['archive_SHA256'];row['already_recovered_before_this_instruction']={'path':str(p),'sha256':rec['archive_SHA256'],'proof':rec['recovery_proof'],'proof_sha256':rec['recovery_proof_sha256'],'new_container_not_original_deleted_zip':True,'new_recovery_requested_now':False}
 old_gif=old.get('details') or old.get('detail');gif=Path(old_gif['path']);gif_aliases={norm(gif):gif}
 for name in root_names:
  for prefix in [Path('D:/CompetitorRender_fromE')/name,Path('E:/CompetitorRender')/name]:
   try:relative=gif.relative_to(prefix)
   except ValueError:continue
   for base in ['D:/CompetitorRender_fromE','E:/CompetitorRender']:
    p=Path(base)/name/relative;gif_aliases[norm(p)]=p
 available=next((p for p in gif_aliases.values() if p.is_file()),None);assert available is not None,(sid,'retained full GIF missing');assert sha(available)==old_gif['sha256'];row['retained_old_full_GIF_verified']={'path':str(available),'sha256':old_gif['sha256']}
 if sid in events:
  p=Path(events[sid]['manifest']);m=read(p);record=next(r for r in m['records'] if r['id']==sid);row.update(new_review_manifest=str(p),new_review_manifest_sha256=sha(p),new_frames=record['frames'],current_status='new V28 media self-reviewed, awaiting exact batch approval')
 else:assert sid=='16023';row['current_status']='original runtime already correct V28; keep old media/null slot, source-exclusion audit pending'
 rows.append(row)
deleted=[r['id'] for r in rows if r['exact_archive_deletion_receipts']];assert len(deleted)==13 and '15011' not in deleted;assert next(r for r in rows if r['id']=='15011')['legacy_live_aliases'];assert sum('already_recovered_before_this_instruction' in r for r in rows)==13
out=D/'旧13PNG_迁移与清理核验_1753';out.mkdir(exist_ok=True);result={'at':datetime.now().astimezone().isoformat(),'original13_confirmed_deleted_ids':deleted,'original13_count':13,'15011_original_archive_retained':True,'current_root_aliases':roots,'receipt_sources':[{k:r[k] for k in ['path','sha256']} for r in receipts],'records':rows,'already_recovered13_local_original_PNG_archives_verified':13,'new_AWM_jobs':0,'new_recovery_searches':0,'new_render_jobs':0,'old_GIF_fallback_authorized_by_latest_user':True,'fallback_scope':'For future absent raw reference use preserved old GIF same timestamp; label decoded GIF as lossy, not original PNG. Existing already-recovered real old PNGs and completed comparisons remain valid; do not search deleted archives again.','media_source_host_frozen_manifests_modified':False}
target=out/'逐款核验.json';target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');lines=['# 17:53旧13款PNG：迁移还是删除','','13个原ZIP均命中17:26:50实际删除回执，按完整路径D/E别名＋ID＋大小匹配，不再把它们标为等待迁移恢复。15011的C原ZIP仍在。','','最新物理目录：LWFront/LWNova现已在E普通目录，D同名目录不存在；LWFrontTransfer仍D实目录、E junction指D。故不能把当前D前两根缺失直接说成误删整个项目；原源/成品是否在按各自路径核。','','本指令到达前，13款真实旧PNG已从原job留存只读回收到D，当前逐ZIP SHA复核全部通过，已用其完成严格原帧对照；本轮不再搜索/回收/重渲。保留的13+15011旧完整GIF也已逐SHA验证，可按本次授权作为未来无原帧时的有损同刻替代。','','|ID|原ZIP判定|已回收到D|保留旧GIF|当前状态|','|---|---|---|---|---|']
for row in rows:lines.append('|'+row['id']+'|'+('清理回执精确证明已删' if row['exact_archive_deletion_receipts'] else '仍在')+'|'+('已验SHA，非新请求' if row.get('already_recovered_before_this_instruction') else '无需回收')+'|已验SHA|'+row['current_status']+'|')
lines+=['','逐项原指针、D/E实际路径、删除回执条目、已回收ZIP及新旧媒体SHA见逐款核验.json。15011原组件PS1已出132帧严格对照，照常待批，不重复新录。0新AWM/0新回收搜索，原bundle/源闭包/宿主/冻结manifest不动。',''];(out/'README.md').write_text('\n'.join(lines),encoding='utf-8');pointer={'at':result['at'],'json':str(target),'sha256':sha(target),'table':str(out/'README.md'),'confirmed_deleted_original_ZIPs':13,'already_recovered13_before_instruction':13,'15011_original_retained':True,'new_AWM_jobs':0,'new_recovery_searches':0};(S/'旧13PNG清理核验_当前指针.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(pointer,ensure_ascii=False))

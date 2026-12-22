"""Reconcile the historical missing-reference20 with completed frozen media; no rendering or media mutations."""
import hashlib,json,re,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent
C=R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7'
S=C/'冲刺_1356';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while chunk:=f.read(4*1024*1024):h.update(chunk)
 return h.hexdigest()
report=Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7.md')
historical=re.findall(r'剩20原PNG缺档精确ID=([0-9,]+)；',report.read_text(encoding='utf-8-sig'))
assert len(set(historical))==1
ids=historical[0].split(',');assert len(ids)==len(set(ids))==20
ptr=read(S/'150款报审总索引_当前指针.json');assert sha(Path(ptr['path']))==ptr['sha256']
index={r['id']:r for r in read(Path(ptr['path']))['records']}
state=read(S/'状态.json');approved={sid for e in state['LW_bulk_approval_events'] for sid in e['ids']}
proofs=[D/'余19原workspace续查/原PNG回收14/回收验证.json',D/'原作业旧PNG恢复_16024/回收验证.json',D/'16027已批旧来源绑定/原PNG回收1/回收验证.json',D/'余5原裁框像素消歧/原PNG回收4/回收验证.json']
recovered={}
for p in proofs:
 m=read(p)
 for r in m.get('records') or [dict(m,id='16024')]:
  recovered[r['id']]={**r,'proof':str(p),'proof_sha256':sha(p)}
rows=[];media_count=0
for sid in ids:
 old=recovered[sid];archive=Path(old['local_archive']);assert archive.is_file() and sha(archive)==old['archive_SHA256']
 row={'id':sid,'old_reference_kind':'real original-job PNG recovered earlier to D; not MP4 decode','old_archive':str(archive),'old_archive_sha256':old['archive_SHA256'],'recovery_proof':old['proof'],'recovery_proof_sha256':old['proof_sha256']}
 if sid=='16023':
  evidence=D/'已用V28无需重渲_16023/audit.json';digest=sha(evidence)
  assert digest=='3712ba00a0259522ddf0637ebe0570c832b243447aff8becabd39a9ce0ea5c40'
  row.update(status='original already correct V28; retain old media/null slot; exclusion pending leader source audit',source_audit=str(evidence),source_audit_sha256=digest,new_repair_count=0)
 else:
  r=index[sid];p=Path(r['manifest']);assert sha(p)==r['manifest_sha256']
  m=read(p);v=read(p.parent/'逐款视觉复核.json');assert v['source_manifest_sha256']==r['manifest_sha256'] and v['self_visual_review']=='passed'
  original=next(x for x in m['records'] if x['id']==sid)
  for kind in ['cover','detail','mp4','original_frames']:
   f=r[kind];path=Path(f['path']);assert path.is_file() and path.stat().st_size==f['bytes'] and sha(path)==f['sha256']==original[kind]['sha256'];media_count+=1
  row.update(status='V28 repair completed/self-reviewed; exact frozen media approval pending' if sid not in approved else 'exact frozen media approved; publication receipt separate',manifest=str(p),manifest_sha256=r['manifest_sha256'],contacts=m['contacts'],frames=original['frames'],new_repair_count=1)
 rows.append(row)
done=[r for r in rows if r['new_repair_count']];assert len(done)==19 and media_count==76
groups=[{'group':'首10','ids':[r['id'] for r in done[:10]]},{'group':'尾9','ids':[r['id'] for r in done[10:]]}]
out=D/'历史缺PNG20_1852授权对账';out.mkdir(exist_ok=True)
now=datetime.now().astimezone().isoformat()
result={'at':now,'authority_dispatch_at':'2026-11-20T18:52:00+08:00','historical20_ids':ids,'scope_origin':'Own19:01 historical report exact20 list; not next20 plan from15:42','MP4_fallback_authorized':True,'fallback_rule':'Only genuinely absent old raw PNG: decode approved old MP4 at same frame index, label 旧=有损MP4解码参照. Do not call decoded frames original PNG. This authorizes reference method, not resulting media approval.','current_missing_old_PNG_count':0,'current_real_old_PNG_recovered':20,'completed_repair_count':19,'no_replacement_source_audit_pending_ids':['16023'],'fresh_verified_new_media_files':media_count,'review_groups':groups,'records':rows,'new_AWM_jobs':0,'new_render_jobs':0,'new_MP4_decode_jobs':0,'existing_frozen_media_changed':False,'disk_free_GiB':{x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in ['C','D','E']}}
target=out/'逐款现状.json';target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 历史缺旧PNG20款：18:52授权与当前报审','','18:52批准MP4同索引有损参考；本窗后来已恢复全部20款真实旧PNG，沿用原PNG对照，无需降为有损或重复重渲。19款新V28媒体已报审，16023原正确V28仅待来源排除复核；不计第20款新媒体。授权参考方法不等于批准新媒体。','']
for group in groups:
 lines+=['## '+group['group'],'', '精确ID：'+', '.join(group['ids'])+'。','', '|ID|冻结报审SHA|原有接触表|','|---|---|---|']
 for sid in group['ids']:
  r=next(r for r in rows if r['id']==sid)
  lines.append('|'+sid+'|'+r['manifest_sha256']+'|'+' / '.join('['+Path(p).name+']('+p.replace('\\','/')+')' for p in r['contacts'])+'|')
 lines+=['']
lines+=['16023保留旧媒体、原空槽标签，不重渲。证据：`'+str(D/'已用V28无需重渲_16023/audit.json')+'`。','', '本轮76份媒体实际大小/SHA及20份真实旧PNG归档SHA核验通过，0新增AWM/渲染/MP4解码，原冻结manifest和媒体不动。','']
(out/'README.md').write_text('\n'.join(lines),encoding='utf-8')
pointer={'at':now,'json':str(target),'sha256':sha(target),'table':str(out/'README.md'),'completed_repairs':19,'source_audit_pending':['16023'],'reference_method_authorized':True,'current_missing_old_PNG_count':0}
(S/'旧参考MP4替代_1852授权与20款现状.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'pointer':pointer,'groups':groups,'verified_media':media_count,'disk_free_GiB':result['disk_free_GiB']},ensure_ascii=False))

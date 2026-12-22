"""Reconcile the late10:58 coordination with its already-completed20-ID transfer; do not transfer or reproduce approved IDs."""
from pathlib import Path
from datetime import datetime
import json,hashlib,copy
A=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119');B=A/'SS_后半_01a1f32a';L=A/'SS_01a1f316'
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8',newline='')
dp=B/'让渡Night20给01a1f6a7_1107.json';delegation=rd(dp);assert sha(dp)=='41a240dc28ecf24e8597d190c4c481a8fd4f6a5d38d30dd7376e48400b608988'
assert delegation['count']==len(set(delegation['ids']))==20 and delegation['original_scope_count']==111 and delegation['remaining_active_count']==91
assert delegation['never_recorded_and_not_in_any_registered_native_job'] and delegation['no_native_frames_exist_for_transferred_ids']
sp=B/'范围与进度.json';scope=rd(sp);byid={r['id']:r for r in scope['records']};gp=L/'leader已批_汇总/manifest.json';global_raw=gp.read_bytes();glob=rd(gp);approved={r['id']:r for r in glob['records']};rows=[];proofs={}
for sid in delegation['ids']:
 own=byid[sid];current=approved[sid];assert own['delegated_to']=='01a1f6a7' and current['ready_for_gallery']
 frozen=Path(current['approval_source_manifest']);assert sha(frozen)==current['approval_source_manifest_sha256'];fm=rd(frozen);fr=next(r for r in fm['records'] if r['id']==sid)
 assert all(fr[k]['sha256']==current[k]['sha256'] for k in ['cover','detail','mp4','original_frames'])
 receipt=Path(current['online_delivery_receipt']);assert sha(receipt)==current['online_delivery_receipt_sha256'];online=rd(receipt);assert online['result']=='PASS' and current['key'] in online['keys']
 src=next(r for r in delegation['records'] if r['id']==sid);source=Path(src['source_path']);assert source.is_file() and sha(source)==src['source_sha256']
 rows.append(dict(id=sid,original_ordinal=src['ordinal'],original_source=str(source),original_source_sha256=sha(source),transferred_to='01a1f6a7',excluded_from_main_active_queue=True,current_approved=True,approved_media_sha256={k:current[k]['sha256'] for k in ['cover','detail','mp4','original_frames']},approval_source_manifest=str(frozen),approval_source_manifest_sha256=sha(frozen),online_delivery_PASS=str(receipt),online_delivery_PASS_sha256=sha(receipt),original_capture_job=current.get('original_capture_job'),recovery_artifact_job=current.get('recovery_artifact_job'),encode_job=current.get('encode_job'),original_whole_batch_success_not_assumed=current.get('original_job_whole_batch_success_not_assumed'),label_scope='日间默认形态·夜间灯效未还原'))
 proofs[str(receipt)]=sha(receipt)
claim_path=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120/认领回执_2200.json');claim=rd(claim_path);assert claim['accepted'] and len(claim['ids'])==15 and not set(claim['ids'])&set(delegation['ids'])
assert not set(claim['ids'])&set(approved);overlay=Path(claim['transfer_overlay']);assert sha(overlay)==claim['transfer_overlay_sha256']
prepared_path=B/'待合批_剩余U2D5已备输入.json';prepared=rd(prepared_path);assert len(prepared['ids'])==5 and not set(prepared['ids'])&set(approved) and not set(prepared['ids'])&set(claim['ids'])
at=datetime.now().astimezone().isoformat();out=B/'协作回函_补达1058_原20已完成.json';result=dict(at=at,conclusion='This late10:58 request was fulfilled by the11:06:32 original20-ID transfer; all20 are now approved with online PASS. No repeat handoff, native capture or counting.',incoming_historical_partition='LZ193+main111+sample10=314 is historical, not current assignment',original_transfer=str(dp),original_transfer_sha256=sha(dp),transfer_at=delegation['at'],original_transfer_count=20,original_transfer_IDs=delegation['ids'],historical_no_native_or_registered_inflight_at_transfer=True,records=rows,current_global_approved_count=len(approved),current_global_manifest_snapshot_sha256=hashlib.sha256(global_raw).hexdigest(),current_main_historical_scope=97,current_main_completed_IDs=53,current_main_unapproved_IDs=44,current_main_self_reviewed_pending=24,current_main_unqualified=20,current_C_separate_technical15_claim=str(claim_path),current_C_separate_claim_sha256=sha(claim_path),current_C_technical15_ids=claim['ids'],possible_joint_native_own5=prepared['ids'],own5_prepared_input=prepared['native_input'],new_transferred_IDs=[],new_ownership_changes=0,new_A_B_C=[0,0,0],new_AWM_jobs=0,approval_receipt_proofs=proofs,exact_qualification_not_generalized=True)
wr(out,result)
proposal_path=B/'联合采集提案_15加5_待确认.json';proposal=rd(proposal_path);proposal.pop('C_exact_ids_not_yet_read_from_formal_handoff',None);proposal.update(status='proposal_only_pending_host_compatibility',C_exact_ids=claim['ids'],C_formal_claim=str(claim_path),C_formal_claim_sha256=sha(claim_path),C_exact_scope_verified=True,source_old20_request_already_fulfilled=str(out));wr(proposal_path,proposal)
md=B/'协作回函_补达1058_原20已完成.md';text='''# SS10:58协调回函：原20已交接并完成

结论：这次从111让渡10–20未录制ID的请求，已于11:06:32实际让渡Night20给01a1f6a7。本次补达不再追加/重复让渡已完成ID。193/111/10是原时点口径；当前本窗历史97＝53已批完成＋44未批（24自验待批＋20未合格）。

## 原20精确ID

'''+', '.join(delegation['ids'])+'''

## 原未录制/非在途与当前完成证据

- 原交接：让渡Night20给01a1f6a7_1107.json，SHA41a240dc28ecf24e8597d190c4c481a8fd4f6a5d38d30dd7376e48400b608988；当时声明的未录/未进任何已登记原生job证据及20逐根原源/动态组件都随原回执保存。那是当时状态，不再拿它把现在20误判为未录制。
- 本次逐根新鲜核原bundle SHA不变、当前主队列delegated_to均6a7、正式已批四媒体SHA均同冻结批准源；20均有线上PASS记录，源与回执SHA/原capture及recovery/encode job见同名JSON。不宣称原录制整job都passed，恢复来源标签保留。
- 准入只限精确原20的「日间默认形态·夜间灯效未还原」，不能把它作为新根完整Night功能已恢复的依据。原冻结/媒体不改，新增/新批准/新交接0。

## 当前协作与宿主入口

C窗另已收到leader22:00正式技术15并认领，原20与新15完全不相交，精确15及新原源/失败证据见D:/CompetitorRender/SSHard15_01a1f6a7_20261120/认领回执_2200.json；不因旧10:58消息倒转最新归属。

主城还有29200810/29200811/29201126/29201134/29201160五根未录制，原生输入已备：D:/CompetitorRender/SSBack_01a1f32a_20261120/原生输入/ss_back_u2d_remaining5_r14b_wait10/。冻结R14b只读源码/宿主：同父ss_back_u2d5_r14b/，input.json与semantic-source.json绑定runtime-source/Plugins的原U2D/排序及Preview主门禁。其五根仍归主城业务队列；已提出若C新宿主严格兼容，可15＋5合一20原生批，C采集、主城5的编码/自验/交付仍本窗。当前精确C15已核，仍待宿主兼容回执，无5根归属变更/无提交；不要把提案当正式让渡。见联合采集提案_15加5_待确认.json。

旧原20的完整原源/已用宿主及后续C40入口均从原回执与SS_01a1f6a7/40款_状态汇总.json读，不重建或重新派单；本次交接新增0，新AWM0，新编码0。
''';md.write_text(text,encoding='utf-8',newline='')
p=L/'分工_SS_20261120.md';raw=p.read_bytes();s=raw.decode('utf-8-sig').replace('\r\n','\n').replace('\r','');marker='<!-- MAIN_COORD1058_ORIGINAL20_ALREADY_DONE -->';assert marker not in s
note=marker+'\n主城核补达10:58：原请求已于11:06:32让渡Night20给6a7，当前20全部正式已批/线上PASS，均已从主城队列排除，不重新交接、编码、报审或重计。原20精确ID/原未录非在途/当前批准及源SHA证据见../SS_后半_01a1f32a/协作回函_补达1058_原20已完成.json（原交接41a240dc…）。当前原20与C窗22:00正式技术15无交集；最新技术15归属不动。主城97历史责任中53完成/44未批，仍5已备输入等待15+5宿主兼容确认，提案不当归属变更。本次新转交0/新ABC0/新AWM0。\n\n';assert p.read_bytes()==raw;p.write_text(note+s,encoding='utf-8',newline='')
p=B/'接管_续做.md';s=p.read_text(encoding='utf-8');s+='\n## 10:58原交接请求补达闭合\n\n已核原11:06:32转C的Night20全部已批且有线上PASS，不再当未录重新分派；同名协作回函MD/JSON列精确20、原未录非在途证据、当前4媒体/原源SHA与capture/recovery/encode来源。C最新22:00技术15另有正式认领且与原20无交集；15＋本窗5提案已补精确C15，仍待宿主兼容确认，无本窗5归属变更。新增0/新交接0/新AWM0。\n';p.write_text(s,encoding='utf-8',newline='')
print(json.dumps(dict(reply=str(md),receipt=str(out),receipt_sha256=sha(out),old20_now_approved=20,current_global_approved=len(approved),new_transferred_count=0,joint_C15_exact_scope_verified=True,new_A_B_C=[0,0,0]),ensure_ascii=False))

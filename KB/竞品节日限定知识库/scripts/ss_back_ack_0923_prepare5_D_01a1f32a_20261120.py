"""Acknowledge already-closed exact10 and record five prepared, unsubmitted original inputs."""
from pathlib import Path
from datetime import datetime
from collections import Counter
import json,hashlib
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a');L=B.parent/'SS_01a1f316';D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
ids=['29201420','29201337','29201528','29201040','29201230','29200910','29201232','29201459','29200976','29201438'];todo=['29200810','29200811','29201126','29201134','29201160'];at=datetime.now().astimezone().isoformat()
p=B/'范围与进度.json';s=rd(p);own={r['id']:r for r in s['records'] if not r.get('delegated_to')};gp=L/'leader已批_汇总/manifest.json';glob={r['id']:r for r in rd(gp)['records']};ap=B/'已批即完成_补达0921/approved_manifest.json';approved={r['id']:r for r in rd(ap)['records']};records=[]
for sid in ids:
 assert own[sid]['completed'] and own[sid]['ready_for_gallery'] and glob[sid]['ready_for_gallery']
 assert all(approved[sid][k]['sha256']==glob[sid][k]['sha256'] for k in ['cover','detail','mp4','original_frames'])
 records.append(dict(id=sid,already_completed=True,already_selected_original_approved_version=True,warnings=glob[sid].get('warnings',[]),media_sha256={k:approved[sid][k]['sha256'] for k in ['cover','detail','mp4','original_frames']}))
authority=B.parent.parent.parent/'网页验收_SS后半111首批10_20261120/inputs/leader_dispatch.md';assert authority.is_file()
receipt=dict(at=at,incoming_dispatch='leader2026-11-20 09:23 exact10',records=records,original_approval_authority=str(authority),original_approval_authority_sha256=sha(authority),selected_approved_manifest=str(ap),selected_approved_manifest_sha256=sha(ap),global_approved_manifest=str(gp),global_approved_manifest_sha256=sha(gp),new_approved_ID_events=0,new_A_B_C=[0,0,0],AWM_jobs=0,encoding_runs=0);wr(B/'已批即完成_补达0921/补达0923精确10核对.json',receipt)
inp=D/'原生输入/ss_back_u2d_remaining5_r14b_wait10';identity=rd(inp/'input.json');batch=rd(inp/'batch.json');assert [r['id'] for r in batch['runs']]==todo and not set(todo)&set(glob)
assert sha(inp/'SsOriginalCapture.apk')==identity['sha256']=='7617785d871aa358b1b981d55b5fc9bc2ffa090e3e65d10ad9521ad7d3fc1a9b'
assert all(sha(inp/name)==digest for name,digest in identity['runtime_source_files'].items())
night=D/'U2D14/剩余五根原Night预检.json';n=rd(night);assert all(r['all_source_fields_supported'] and r['active_Night_count']==0 for r in n['records'])
for sid in todo:
 assert not own[sid]['qualified'] and not own[sid].get('completed');cfg=rd(inp/'requests'/(sid+'-cycle.json'));assert len(cfg['sourceInactiveU2D'])==2 and len(cfg['sourceInactiveSorting'])==4
 own[sid].update(state='prepared_native_input_waiting_min10',prepared_native_input=str(inp),native_job_submitted=False,source_Night_preflight=str(night),source_Night_preflight_sha256=sha(night))
prepared=dict(at=at,ids=todo,native_input=str(inp),input_identity_sha256=sha(inp/'input.json'),batch_sha256=sha(inp/'batch.json'),APK_sha256=identity['sha256'],requests_sha256={sid:sha(inp/'requests'/(sid+'-cycle.json')) for sid in todo},source_Night_preflight=str(night),source_Night_preflight_sha256=sha(night),original_Night_counts={r['id']:r['Night_count'] for r in n['records']},original_active_Night_counts={r['id']:r['active_Night_count'] for r in n['records']},native_job=None,submitted=False,waiting_reason='5 prepared skins; policy requires10..20 distinct legally owned compatible skins. No duplicate completed assets for padding.',new_A_B_C=[0,0,0]);wr(B/'待合批_剩余U2D5已备输入.json',prepared)
s.update(at=at,active_batch=None,active_batches=[],prepared_native_batch=str(B/'待合批_剩余U2D5已备输入.json'),last_incoming_exact_approval_ack=str(B/'已批即完成_补达0921/补达0923精确10核对.json'),state_counts=dict(Counter(r['state'] for r in own.values())));wr(p,s)
for p in [D/'当前运行与剩余20.json',D/'当前运行与剩余25.json']:
 x=rd(p);x['prepared_native_batch']=str(B/'待合批_剩余U2D5已备输入.json');x['prepared_not_submitted_ids']=todo;wr(p,x)
p=B/'接管_续做.md';t=p.read_text(encoding='utf-8');anchor='## 精确待续20（全部未合格）';assert t.count(anchor)==1
note='''## 立即可续：剩余U2D5已备原生输入，未提交

精确29200810/29200811/29201126/29201134/29201160，原R14b冻结APK与runtime-source SHA均核过；新输入D/原生输入/ss_back_u2d_remaining5_r14b_wait10。原Night字段额外逐个核：810有60个、811有1个，其余0；61个均原层级禁用、原Type/空功能引用在宿主已支持范围，不是主动夜间功能已还原。原U2D2与排序4逐请求保留。原始记录区间请求20/6/60/60/32.333335876秒，不宣称全部随机粒子严格回相。

本机输入准备完成不等于原生验证或合格，五根仍未合格，0 AWM/0编码/新增0；不足10不提交，等LZ精确兼容5根合批、不重录完成款填数。输入SHA/原源Night证据/请求列表见`待合批_剩余U2D5已备输入.json`，不用重复打包。补达09:23精确10已核原批准版本四媒体SHA相同，全部已完成、不重报；独立回执`已批即完成_补达0921/补达0923精确10核对.json`，新增0。

'''
assert '## 立即可续：剩余U2D5已备原生输入' not in t;t=t.replace(anchor,note+anchor);p.write_text(t,encoding='utf-8')
p=L/'分工_SS_20261120.md';raw=p.read_bytes();text=raw.decode('utf-8-sig');marker='<!-- MAIN_U2D5_PREPARED_WAIT10_01a1f32a -->';assert marker not in text
block=marker+'\n主城原责任5个29200810/29200811/29201126/29201134/29201160已备R14b输入，原Night61节点均禁用/字段可支持，仍未录未合格；0新AWM，不足10先攒。入口../SS_后半_01a1f32a/待合批_剩余U2D5已备输入.json；已向LZ协调另5兼容未完成根，无精确ID/证据回执前不合并、不改他窗归属。补达09:23的1420/1337/1528/1040/1230/910/1232/1459/976/1438十款均原已闭合53中，不再编码/报审/重计。\n\n';assert p.read_bytes()==raw;p.write_text(block+text,encoding='utf-8')
print(json.dumps(dict(incoming10_already_done=True,new_A_B_C=[0,0,0],prepared_ids=todo,submitted=False,prepared_input=str(inp),completed=53,pending=24,unqualified=20),ensure_ascii=False))

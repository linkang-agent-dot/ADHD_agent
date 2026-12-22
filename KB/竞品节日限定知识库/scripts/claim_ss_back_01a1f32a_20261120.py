"""Freeze the leader-assigned original ordinal158..314 SS scope before production."""
import hashlib,json
from datetime import datetime
from pathlib import Path
root=Path(__file__).resolve().parent.parent;shared=root/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';dest=shared.parent/'SS_后半_01a1f32a';upstream=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');own=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
mapping_path=shared/'加载映射总账.json';mapping=read(mapping_path);assert len(mapping['records'])==314 and len({r['id'] for r in mapping['records']})==314
approved_path=shared/'leader已批_首10_0754/manifest.json';approved=read(approved_path);assert approved['ready_for_gallery'] and len(approved['records'])==10;approved_ids={r['id'] for r in approved['records']}
caps={r['id']:r for r in read(upstream/'官方DLC_0554/样本可行性预检.json')['records']};jobs=read(shared/'批量原生作业.json')['jobs'];inflight={}
for batch,job in jobs.items():
    batch_input=upstream/'原生输入'/job['native_input'];ids=[r['id'] for r in read(batch_input/'batch.json')['runs']]
    for sid in ids:inflight[sid]={'batch':batch,'source_window':'01a1f316','job':job['native_job'],'input':str(batch_input),'encode_job':job.get('encode_job')}
selected=[];skipped=[]
for ordinal,r in enumerate(mapping['records'],1):
    if not 158<=ordinal<=314:continue
    if r['id'] in approved_ids:skipped.append({'ordinal':ordinal,'id':r['id'],'name':r['name'],'reason':'首10已批样本','approved_manifest':str(approved_path)});continue
    capability=caps.get(r['id']);state='upstream_native_inflight_do_not_duplicate' if r['id'] in inflight else 'pending_native_source_closure' if capability and capability['engine_native_only_candidate'] else 'pending_original_source_or_script_audit'
    selected.append({'ordinal':ordinal,'id':r['id'],'key':r['key'],'name':r['name'],'resource_key':r['kingdom']['resource_key'],'owner':'01a1f32a-4bea-7b42-981d-5548556a8442','state':state,'qualified':False,'ready_for_gallery':False,'existing_upstream_run':inflight.get(r['id']),'capability_source':str(upstream/'官方DLC_0554/样本可行性预检.json'),'engine_native_only_candidate':bool(capability and capability['engine_native_only_candidate'])})
assert len(selected)==148 and len(skipped)==9 and selected[0]['id']=='29200810' and selected[-1]['id']=='29201669'
doc=shared/'分工_SS_20261120.md';assert not doc.exists(),'Preserve a concurrent ownership document; merge only after rereading'
dest.mkdir(exist_ok=False);own.mkdir(exist_ok=False)
scope={'at':datetime.now().astimezone().isoformat(),'authority':'leader2026-11-20 08:33','source_mapping':str(mapping_path),'source_mapping_sha256':sha(mapping_path),'order':'加载映射总账.records原始顺序，不按ID或Sort重排','start_ordinal':158,'end_ordinal':314,'original_slice_count':157,'count':len(selected),'skip_already_approved':skipped,'approved_sample_manifest':str(approved_path),'approved_sample_manifest_sha256':sha(approved_path),'records':selected,'cursor':{'ordinal':selected[0]['ordinal'],'id':selected[0]['id'],'state':'claimed_before_production'},'qualified_count':0,'ready_count':0,'scope_website_writer':'01a1ef08','shared_input_policy':'Upstream project, APK, source cache,303 progress and existing jobs are read-only. Do not cancel or duplicate upstream jobs.'}
(dest/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
header=f'''# SS主城分工（2026-11-20）

## 主城窗01a1f32a认领后半：原序158～314

授权：leader08:33。原序以[加载映射总账](加载映射总账.json)的records插入顺序为准，不按ID或配置Sort重排；原映射SHA `{scope['source_mapping_sha256']}`。

- 原区间157条，排除已批首10样本中落入本段的9条，**本窗实际认领148条**。前157条仍归01a1f316；本窗不改其303计划/进度/源码/工程。
- 当前游标：**原序158，29200810 幽冥武士**，刚认领，未开始制作；尾界原序314，29201669 魔焰骑士。
- 本窗交付：[SS_后半_01a1f32a](../SS_后半_01a1f32a/)，精确状态[范围与进度JSON](../SS_后半_01a1f32a/范围与进度.json)；重型源/帧/作业归档 `E:/CompetitorRender/SSBack_01a1f32a_20261120/`。
- 已发现本窗37个ID包含在01a1f316已发起的四批原生作业中（见表中“既有作业”）。**不取消他人作业、不重复录制**；先等原批结果复用，既有编码/报审由发起窗按其原批处理，后处理交接再对齐，获批结果不重复计新增。新增生产先选本窗不在途的ID。
- 复用SS已批v4：Gamma/GLES3、15原排序层、原Sprite平面45/45正交与相机空间取景。未证原游戏世界机位，不套LW Linear/2019 DLL；原PS/Animator/材质保真。每满10交精确ID、统一manifest和实际GIF解码接触表；封面原速≤6s/≤3MiB，完整区间留详情，网页只夜班写。

### 排除的已批样本（9）

'''
header+='、'.join(f"{r['id']}（原序{r['ordinal']}）" for r in skipped)+'。\n\n### 本窗精确认领ID（148，保持原序）\n\n'
header+='\n'.join('、'.join(r['id'] for r in selected[i:i+10]) for i in range(0,len(selected),10))+'\n\n### 精确序号、资源键与既有作业\n\n|原序|ID|名称|原世界键|既有作业（勿重录）|\n|---:|---|---|---|---|\n'
header+='\n'.join(f"|{r['ordinal']}|{r['id']}|{r['name'].replace('|','/')}|{r['resource_key']}|{r['existing_upstream_run']['job'] if r['existing_upstream_run'] else '—'}|" for r in selected)+'\n'
assert sum(r['existing_upstream_run'] is not None for r in selected)==37
with doc.open('x',encoding='utf-8') as f:f.write(header)
(dest/'README.md').write_text('# SS后半01a1f32a\n\n按leader08:33认领原映射158～314，实际148条，排除9条已批样本。\n\n分工唯一入口：[共享分工](../SS_01a1f316/分工_SS_20261120.md)。当前逐款状态见[范围与进度](范围与进度.json)。复用已批SS首10的v4冻结管线，来源原文件、APK和已发起作业只读；不改对方工程/303进度，先避开37条既有在途原生ID。\n',encoding='utf-8')
print(json.dumps({'claim_document':str(doc),'scope':str(dest/'范围与进度.json'),'count':len(selected),'approved_skipped':len(skipped),'existing_upstream_native_ids':37,'cursor':scope['cursor']},ensure_ascii=False))

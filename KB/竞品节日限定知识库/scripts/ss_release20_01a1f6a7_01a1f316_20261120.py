"""Release only unrecorded, never submitted source roots; retain frozen earlier ledgers."""
import json,hashlib,re
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids=['29200030','29200049','29200055','29200068','29200069','29200073','29200079','29200083','29200093','29200096','29200097','29200098','29200099','29200109','29200112','29200123','29200124','29200134','29200135','29200141']
F=A/'释放20给01a1f6a7_1110.json';assert not F.exists();scope=read(A/'本窗193_范围与进度.json');assert scope['count']==193 and set(ids)<=set(scope['ids']) and not set(ids)&set(scope['self_verified_ids']);reg=read(A/'批量原生作业.json');submitted=set()
for row in reg['jobs'].values():
 for name in [row['native_input']]+[x.get('input',row['native_input']) for x in row.get('prior_attempts',[])]:
  p=E/'原生输入'/name/'batch.json';assert p.is_file();submitted.update(r['id'] for r in read(p)['runs'])
assert not set(ids)&submitted
rows=[]
for sid in ids:
 p=E/'批量303/其余219原根'/(sid+'.json');r=read(p);bundle=Path(r['source_file']);assert sha(bundle)==r['source_sha256'] and r['component_counts'].get('ParticleSystem',0)>0;assert set(s['class'] for s in r['scripts'])<=set(['NightElement','RendererSortingLayerModifier','RendererSortingLayerRecursiveModifier']);rows.append({'id':sid,'name':r['name'],'resource_key':r['resource_key'],'source_profile':str(p),'source_profile_sha256':sha(p),'source_bundle':str(bundle),'source_bundle_sha256':sha(bundle),'catalog':r['source_bundle'],'components':r['component_counts'],'source_classes':sorted(set(s['class'] for s in r['scripts']))})
at=datetime.now().astimezone().isoformat();j={'at':at,'authority':'01a1f6a7 reports leader10:46 SS redistribution; 11:03 direct coordination request, releasing within own active scope','from_session':'01a1f316-d2da-7420-be35-e7b1cfa90582','to_session':'01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7','ids':ids,'count':20,'never_native_submitted':True,'not_self_verified':True,'no_inflight_jobs':True,'records':rows,'source_index_dir':str(E/'官方DLC_0554'),'index_files':['bundle_rows_GR.json','bundle_dependencies_GR.json','asset_rows_GR.json'],'reuse_logical':str(E/'批量303/全部原逻辑源.json'),'reuse_physical':str(E/'批量303/必要物理源定位.json'),'original_source_evidence':str(E/'来源证据'),'native_template':str(E/'原生输入/ss_sorter22_v6r2_1040'),'native_template_warning':'V6r2 restores only original sorting. All20 have NightElement and are NOT yet render-qualified. Do not delete/stub Night. Restore original semantics or explicitly report blocker. Raw root bundle present; dependency closure must be assembled per exact ID. No game APK download/install.','new_host':str(E/'原生输入/ss_effect3_v7_1105'),'new_host_warning':'V7 restores original VisualEffect player branch; it still rejects Night, not a direct renderer for these20. Do not mutate existing source/project or submitted input; copy templates to own E project.','remaining_own_ids':sorted(set(scope['ids'])-set(ids))}
F.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');current={'at':at,'authority':str(F),'original_193':scope['ids'],'own_ids':j['remaining_own_ids'],'own_count':173,'delegated_01a1f6a7_ids':ids,'other_01a1f32a_count':111,'approved_sample_count':10,'total_assertion':'173+20+111+10=314'};assert len(current['own_ids'])==173; (A/'当前执行分工_1110.json').write_text(json.dumps(current,ensure_ascii=False,indent=2),encoding='utf-8')
scope.update(at=at,authority=str(F),original_scope_count=193,ids=current['own_ids'],count=173,remaining_count=173-scope['self_verified_count'],delegated_20_ids=ids,current_scope_file=str(A/'当前执行分工_1110.json')); (A/'本窗193_范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');(A/'本窗当前_范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
p=A/'分工_SS_20261120.md';s=p.read_text(encoding='utf-8-sig');header='''# 最新增量：释放20给01a1f6a7（{at}）

leader10:46协调请求由01a1f6a7转达，01a1f316现明确释放以下20条，已从自己待办排除：

{ids}

**当前314总分工=01a1f316 173＋01a1f32a 111＋01a1f6a7 20＋首批已批10。** 原193/111和“全部已归属”的下文属于此增量前快照。原37保留清单未改；让渡20均从原前157取，无自验、无原生录制、无历史或当前原生提交。

回信给01a1f6a7：[精确释放与取源入口](释放20给01a1f6a7_1110.json)。根bundle均在E，官方G/R索引、现有依赖复用位置、冻结宿主路径及SHA逐项见JSON。**这20均有NightElement，原Night语义未恢复；V6r2/V7都不是它们的现成可渲染宿主。** 可先做只读取源/原脚本恢复，不能删脚本/造空实现；D<5GiB停渲染，不动他人工程和已发输入。01a1f316继续自己的3个V7候选及剩余原脚本，不再生产本20。

---

'''.format(at=at,ids='、'.join(ids));p.write_text(header+s,encoding='utf-8');print(json.dumps({'released_ids':ids,'own_remaining_scope':173,'own_self_verified':scope['self_verified_count'],'receipt':str(F),'sha256':sha(F)},ensure_ascii=False))

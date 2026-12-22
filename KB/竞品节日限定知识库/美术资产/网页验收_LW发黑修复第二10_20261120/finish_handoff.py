"""Finish only the approved same-ID second lighting batch after online acceptance."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
 r=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;return r.stdout
dest=A/'LW发黑修复第二10_线上交付_20261120.json';r=read(dest);cfg=read(E/'batch.json');packet=read(E/'attachment.json')
assert r['result']=='PASS' and r['replacement_count']==10 and r['new_A_B_C_D']==[0,0,0,0]
assert set(r['keys'])==set(packet['replacement_keys'])==set(read(E/'keys.json')['keys'])
assert r['resource_gif_appearance_totals_4']==dict(city=483,march_skin=14,march_fx=0,city_fx=12) and r['quality_warning_ids']==['16142']
assert sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256'] and r['gui']['complete']['passed']
scope=read(E/'approved_scope.json');src=scope['sources'][0];assert sha(src['original_path'])==sha(src['path'])==src['sha256']
assert all(not a['source_proof']['old_original_frames']['available'] and not a['source_proof']['old_original_frames']['bytes_rehashed_this_batch'] and a['source_proof']['source_bundles_identical_to_prior'] for a in packet['actions'])
assert sum(read(src['path'])['records'][n]['frames'] for n in range(10))==2257
assert read(E/'binary-backing-audit.json')['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0
assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==1
run(S/'render_reviewed_media_contacts.py','--evidence-dir',E)
finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed'];(E/'fresh-finish.json').write_text(json.dumps(finish,ensure_ascii=False,indent=2),encoding='utf-8')
method=E/'方法与接管.md';assert not method.exists()
method.write_text('''# LW发黑修复第二10：媒体替换与来源恢复

11-20 16:10精确批准16106/16096/16103/16136/16104/16137/16048/16053/16102/16142，本批只替换同ID媒体，不新增外观。全库资源GIF仍A483/B14/C0/D12，静图A63；LW主城特效仍12/12，SS仍161/314。16142原“小主体”标签保留，其他标签/配置/资源根及旧媒体都不删不改。旧版媒体在详情“历史留档”可查，当前封面和新全GIF/MP4按原源SHA接入。

## 来源差异与决策

第二批input仅package/revision/sha三个字段，不硬套首批source_stage/color_approval字段。仅本10款按原V28-light-same-camera-ID及com.tap4fun.lwlight01a1f6a7校验，APK固定97ef21d289cdeabc39241d9a0ae892f0cfb5f3bebadb4ec8c1f85102ce4c7b3e；冻结sample_stage.json绑定原旧记录、原请求SHA和原依赖闭包。复用首批冻结的14:04 V28方法批准，但该方法凭据不授权新增ID，当前媒体替换资格只来自16:10精确派单。

旧PNG ZIP十款均不可用，直接迁移路径和三个既有渲染根按文件名没有取到；不重渲、不下载补回缓存，不生成假ZIP。保留原manifest中的历史ZIP路径/SHA，并标available=false、bytes_rehashed_this_batch=false。替代证据是先前已验冻结manifest/旧封面SHA、仍保留的旧MP4实际帧数/12fps、原capture_request及旧diagnostic_probe。旧diagnostic不是旧cycle完成回执，不冒称重新验证旧PNG或旧cycle done。

新PNG ZIP、request/probe/done及当前APK仍严格读取和核SHA；新旧原请求root/根bundle及全依赖名称→SHA映射相同，新旧MP4帧数一致、均12fps，合计2257原帧，且与新done及逐款获批manifest的同帧时序数量一致。原Shader/材质/贴图不改，只换已批V28受光媒体。该缓存失效适配仅cfg明确列出的10款，其他缺ZIP默认拒绝，不成为任意缺证放行。

## 接管与复用

原批准及manifest冻结→source supplements/cfg/keys→attachment预检224项→apply一次→构建→本地/线上增量复制、来源下载、媒体播放、历史留档、390px、登录和性能→默认合格/共享回归→GUI finish/complete→线上回执。本轮为新全站基线后第1批，不重复全站回归；下一批第3批或既定2小时先到再全站。

复用attach_lw_reviewed_media_batch：expected_replacements=10、expected_new_D=0、expected_D=12；最小input通过lighting_source_stage/lighting_method_approval及精确minimal_native_input_ids绑定，旧PNG失效通过精确missing_old_frames_ids绑定。supplements各项独立可选，不再要求普通批也带16100特例补档。原报审manifest/原input历史旗标不改写。

verify_lw_reviewed_media_batch同时支持纯替换批：没有新增D时选本批首个替换条目核新MP4；按新视频专属section等待/读时长，避免读到历史视频。D12仅作既有分类回归，不凑一个新增D。接触表使用原GIF首帧/中帧与对应韩文/阿文/中文字体，不改源媒体。

产物唯一入口为父目录LW发黑修复第二10_交付与接管_20261120.md；本目录inputs/approved_scope、attachment、old_png_unavailable_scope、各local/online/verified-scope/performance、binary-backing、E-freeze、gui-close和fresh-finish可接管。新媒体/凭据/TEMP实际D，E保护目录无写入；本窗设备、渲染、删除、移动均0。
''',encoding='utf-8')
marker='<!-- lw-light-fix2-source-method -->';doc=A/'LW发黑修复第二10_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');assert marker not in text;text+='\n'+marker+'\n**本批是同ID媒体替换10，新增A/B/C/D均0。** [最小input、旧PNG不可用与保留MP4的来源核对](网页验收_LW发黑修复第二10_20261120/方法与接管.md)。\n';doc.write_text(text,encoding='utf-8')
storage=Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md')
with storage.open('a',encoding='utf-8') as f:f.write('\n- LW发黑修复第二10：纯媒体替换、旧媒体留档；minimal input与旧PNG不可用的精确适配、专属新视频播放验收见[方法](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_LW发黑修复第二10_20261120/方法与接管.md)。源旗标不补写，缺证不泛放。\n')
audit=read(E/'binary-backing-audit.json');free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'16:10 LW发黑修复第二10已替换上线：精确16106/16096/16103/16136/16104/16137/16048/16053/16102/16142；ID/配置/原资源不变，16142小主体保留，旧媒体历史留档删除0。新增A/B/C/D=0，累计资源GIF A483/B14/C0/D12+静图63，SS161/314不变，待接0。最小input绑定冻结stage/同APK/原请求闭包；旧PNG10不可用已明记，仅用旧保留MP4实际12fps/同帧数+原已验manifest/request/diagnostic核对；新ZIP/当前probe/done严格核对共2257帧，不冒称复核旧PNG。local+online复制/来源/实际媒体/新视频和历史/390px/登录/严格性能/默认合格/共享回归、GUI{r["gui_views"]}finish-complete与fresh finishPASS。回执{dest}；接触表美术资产/审查接触表/20261120/LW发黑修复第二10/lighting_replacement_首中帧.png。新媒体{audit["new_binary_count"]}个/{audit["new_binary_bytes"]}B均D，{audit["legacy_binary_count"]}旧URL保留，E保护19528文件0写入，设备/渲染/删除/移动0。基线后第1批，下次第3批或{policy["next_full_web_regression_due_at"]}先到全站；C/D/E余GiB={free}。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg))
print(json.dumps({'result':'FINAL_PASS','replaced':10,'new_A_B_C_D':[0,0,0,0],'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))

import json,subprocess,sys,shutil
from pathlib import Path
R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts';E=Path(__file__).parent
sys.path.insert(0,str(S));from gallery_external_media import sha
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def run(path,*args):
 p=subprocess.run([sys.executable,'-X','utf8',str(path),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert p.returncode==0,p.stdout+p.stderr;return p.stdout
dest=A/'D炫光舞台40005_线上交付_20261120.json';r=read(dest);assert r['result']=='PASS' and r['gui']['complete']['passed'] and r['new_A_B_C_D']==[0,0,0,1]
assert r['keys']==['last_war-skin-40005'] and sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
scope=read(E/'approved_scope.json');source=scope['sources'][0];assert sha(source['original_path'])==sha(source['path'])==source['sha256']
q=read(A/'网页接库_待接队列_20261119.json');assert q['approved_pending_keys']==0
matrix=read(A/'核心四类_进度矩阵_20261120.json')['matrix'];lw=next(v for v in matrix if v['game']=='Last War' and v['category']=='city_fx');assert lw['resource_gif_appearances']==11 and lw['eligible_source_configurations']==12
assert r['resource_gif_appearance_totals_4']==dict(city=473,march_skin=14,march_fx=0,city_fx=11)
assert read(E/'binary-backing-audit.json')['legacy_binary_urls_preserved'];assert read(E/'E-freeze-integrity.json')['E_new_writes']==0
run(S/'render_reviewed_media_contacts.py','--evidence-dir',E)
method=E/'方法与接管.md';assert not method.exists()
method.write_text('''# 40005炫光舞台：接管要点

11-20 16:00精确批准40005，前10款已经上线，本批只增加此key。最终默认已验D从10变11，LW实际外显11/12；本包原表另有40013，无40008行，不能推测补齐或当成已在售。全站基线不重置：上一批刚全量通过，本批按既定增量复制/媒体/手机/登录/性能/共享回归/GUI验收。

原manifest与独立producer批准副本及当前leader_dispatch均冻结。原manifest的pending/ready=false不改，新的上站批准只绑定当前媒体SHA；producer副本ready=true不能反写原文件。原特效＋默认城体ModelGo/Normal组合展示，非原客户端装备/购买实拍。6秒原速1~7秒封面标节选，完整10秒MP4与120原帧留档。

零容量例外仅匹配原源Path [0]、ParticleSystemRenderer PathID 8379693170307390013。原bundle SHA为f5316d73fae42e4648850cf2d909f7c90ff6571adb32da0fb97c54873ad4f9c8，InitialModule.maxNumParticles=0、TrailModule禁用、原主材质引用空。R3 frozen source与APK SHA 7f9769cb66f3ab8cbb95591d51b90432b6b323c6ec1d3f5822bcf7538b4bdb17绑定；每帧调用材质检查，活跃分支只在运行时maxParticles=0、particleCount=0、trails禁用、主/trail材质均空时跳过正常材质要求，否则抛错。同版40003和40005均captured的原回执保留。inactive不冒称已执行，非零容量缺材质不泛放，原源不改。

复用现有attach_lw_reviewed_media_batch及verify_lw_reviewed_media_batch，批准范围、替换数、新增D数、预期全库D数分别从scope/cfg读取，本批0替换/1新增/累计11；不重跑首10。通用close_lw_configured_batch现将new_A_B_C_D及累计D写入收口，旧ABC字段保留兼容，避免D被漏报为新增0。下一批先建新命名空间，不重跑本批apply/上传。

产物入口：approved_scope.json/keys.json/inputs原源与批准→attachment.json/overlay_before.json→local、online、verified-scope、performance→gui-evidence.json/gui-close.json→父目录D炫光舞台40005_线上交付_20261120.json。仅overlay一个key改变，其余原标签、媒体和URL保留。新媒体/凭据/TEMP均D，E保护目录只读，设备/渲染/删除0。

接触表为原GIF首帧＋中帧，contacts/manifest.json含原名、字体与SHA；KB入口是审查接触表/20261120/D炫光舞台40005/，实际在D。使用render_reviewed_media_contacts.py收口，不重渲GIF。
''',encoding='utf-8')
doc=A/'D炫光舞台40005_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');marker='<!-- d40005-source-method -->';assert marker not in text
text+='\n'+marker+'\n[零容量精确边界、换根与恢复入口](网页验收_D炫光舞台40005_20261120/方法与接管.md) · [接触表与字体/SHA](网页验收_D炫光舞台40005_20261120/contacts/manifest.json)。前10款保持不变；40013不在本批范围，40008本表未列不作推测。\n';doc.write_text(text,encoding='utf-8')
p=A/'D主城特效_核查与补齐清单_20261120.md';text=p.read_text(encoding='utf-8-sig');assert marker not in text;first,rest=text.split('\n',1);note='**当前成品更新：** 40005炫光舞台已增量上线，LW D主城特效合格11/12（原表13含40000无特效基线）；尚未纳入本批的实际记录是40013。本表未列40008，不推测补齐。其他游戏保持LA0/6（6实拍参考另计）、Top Force0/3、WOS0/12来源记录（公开/原表未绑定，不等于12个已证外观）。本轮新增D1、A/B/C0，来源待补合计22行，未知游戏不按0缺口计算。'
p.write_text(first+'\n\n'+marker+'\n'+note+'\n[本批回执](D炫光舞台40005_线上交付_20261120.json) · [来源边界](网页验收_D炫光舞台40005_20261120/方法与接管.md)。\n'+rest,encoding='utf-8')
finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed']
run(S/'write_skin_gallery_shift_summary.py','--receipt',dest);run(S/'record_gallery_sprint_status.py');policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==1
free={x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in 'CDE'}
msg=f'16:00已批40005炫光舞台已接库上线：仅增量1key，前10款和其他旧key/标签/媒体URL原样保留，默认合格D10→11，LW实际外显11/12（原表13含40000无特效）。40013不在本批，本表未列40008，不推测补齐。原manifest pending/ready旗标未改，R3零容量容器精确bundle/PathID/源码/APK及同版40003回归证据绑定，非零缺材质不放行；6秒封面＋完整10秒MP4/120原帧留档。local/online本批复制/凭据/真实媒体/播放/390px/登录正反/严格性能/默认合格/共享回归、GUI{r["gui_views"]} finish-complete及最终fresh finish全PASS。累计资源GIF A473/B14/C0/D11、A静图63，待接0。页面SHA {r["page_sha256"]}；回执：{dest}；接触表：审查接触表/20261120/D炫光舞台40005/city_fx_new_首中帧.png（实际D）。新2媒体3156794字节均D；E保护19528文件新增/更改/删除0，设备/渲染/本人删除0。C/D/E余GiB={free}。接管/README/进度/D缺口/夜班总结/冲刺已更新；基线后第1批，下次第3批或{policy["next_full_web_regression_due_at"]}先到全站。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg))
print(json.dumps({'result':'FINAL_PASS','D':11,'LW_D_eligible':12,'new_D':1,'gui':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))

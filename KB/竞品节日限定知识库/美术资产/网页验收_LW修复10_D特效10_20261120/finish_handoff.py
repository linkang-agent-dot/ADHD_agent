import json,shutil,subprocess,sys
from pathlib import Path
R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts';E=Path(__file__).parent;dest=A/'LW修复10_D特效10_线上交付_20261120.json'
sys.path.insert(0,str(S));from gallery_external_media import sha
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
r=read(dest);assert r['result']=='PASS' and r['gui']['complete']['passed'] and r['new_A_B_C_D']==[0,0,0,10]
assert sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
scope=read(E/'approved_scope.json')
for source in scope['sources']:assert sha(source['original_path'])==source['sha256']==sha(source['path'])
contacts=read(E/'contacts/manifest.json');assert contacts['result']=='PASS' and contacts['source_media_modified'] is False
for c in contacts['contacts']:assert sha(c['path'])==c['sha256']
method=E/'方法与接管.md';text=method.read_text(encoding='utf-8');method.write_text(text.replace('联系表','接触表'),encoding='utf-8')
doc=A/'LW修复10_D特效10_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');marker='<!-- mixed-source-handoff -->';assert marker not in text
text+='\n'+marker+'\n[本批来源决策、换根清单、已知边界与产物状态](网页验收_LW修复10_D特效10_20261120/方法与接管.md)；[接触表名称/字体/原GIF SHA及取帧清单](网页验收_LW修复10_D特效10_20261120/contacts/manifest.json)。两组接触表均已自看；原GIF不改，单独修复了韩文/阿文名称字体。正式审查目录为`审查接触表/20261120/LW修复10_D特效10/`，真实文件在D。\n';doc.write_text(text,encoding='utf-8')
storage=Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md');text=storage.read_text(encoding='utf-8');assert marker not in text
text+='\n'+marker+'\n## 20key混合首批：修复不增A，D独立新增\n\n11-20 15:48批准的LW同ID发黑修复10＋D主城特效10，已完整批验/上线。50新媒体113352761字节均D，旧2504二进制URL保留，旧媒体只转详情历史。原manifest待审旗标保持，以独立批准范围绑定当前SHA；source回执两型、旧ZIP独立请求、同SHA补充原帧、SceneLODEffect原LOD重放均按精确源核。第三批全站回归及GUI96状态PASS，新A/B/C/D=0/0/0/10，GIF累计A473/B14/C0/D10。\n\n[决策/换根/产物/恢复入口](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_LW修复10_D特效10_20261120/方法与接管.md)。新增类型用独立adapter/verifier/close，既有run_lw_configured批工具支持attach_script；collect和sprint按new_A_B_C_D分账，不能把10替换或D误算A。主站地址/公司登录保持，未重置媒体账本，E受保护目录新增/更改/删除0。\n';storage.write_text(text,encoding='utf-8')
def run(path,*args):
 p=subprocess.run([sys.executable,'-X','utf8',str(path),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert p.returncode==0,p.stdout+p.stderr;return p.stdout
finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed']
run(S/'write_skin_gallery_shift_summary.py','--receipt',dest);run(S/'record_gallery_sprint_status.py')
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==0
free={x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in 'CDE'}
message=f'15:48两批已完成接库上线：LW同ID发黑修复10（旧封面/全GIF/MP4保原URL转详情历史，10008/16019原偏小保留），独立D主城特效新增10，默认只看已验收D从0→10。新增A/B/C/D=0/0/0/10，累计资源GIF A473/B14/C0/D10，A静图63另计，已批待接0，40005/40013不在本批、DW4未批不接。增量local/online check-copy、20key来源凭据/媒体/历史、两类390px、登录正反、默认合格筛选、严格性能、native/ABC/旧增量全站回归及GUI96 finish/complete全PASS；最终新鲜finish再次PASS。页面SHA {r["page_sha256"]}；回执：{dest}；接触表：美术资产/审查接触表/20261120/LW修复10_D特效10/，名称字体已另行修正并自看，原媒体未改。新50媒体113352761字节均D，旧2504二进制URL保持、E受保护19528文件新增/更改/删除0，设备/渲染/本人删除0。当前C/D/E余GiB={free}（空间回升不是本窗清理）。接管/README/进度/D缺口/夜班总结/冲刺已更新。全站时钟重置；下次第3批或{policy["next_full_web_regression_due_at"]}先到执行。下一步随明确批准新批接库。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',message))
print(json.dumps({'result':'FINAL_PASS','page_sha256':r['page_sha256'],'new_A_B_C_D':[0,0,0,10],'replacements':10,'GUI':r['gui_views'],'free_GiB':free,'next_full_due':policy['next_full_web_regression_due_at']},ensure_ascii=False))

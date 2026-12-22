"""Finalize the fourth approved media replacement and its due full regression."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
 v=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert v.returncode==0,v.stdout+v.stderr;return v.stdout
dest=A/'LW发黑修复第四10_线上交付_20261120.json';r=read(dest);cfg=read(E/'batch.json');scope=read(E/'approved_scope.json');packet=read(E/'attachment.json')
assert r['result']=='PASS' and r['replacement_count']==10 and r['new_A_B_C_D']==[0,0,0,0] and r['quality_warning_ids']==[]
assert set(r['keys'])==set(scope['approved_keys'])==set(packet['replacement_keys']) and r['gui']['complete']['passed']
assert r['resource_gif_appearance_totals_4']==dict(city=483,march_skin=14,march_fx=0,city_fx=12) and sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
src=scope['sources'][0];assert sha(src['original_path'])==sha(src['path'])==src['sha256'];m=read(src['path']);p=scope['supplements']['producer_approved.json'];pd=read(p['path']);assert sha(p['path'])==p['sha256'] and pd['source_review_manifest_sha256']==src['sha256']
for row in m['records']:
 approved=next(v for v in pd['records'] if v['id']==row['id'])
 for key in ['cover','detail','mp4','original_frames']:assert row[key]['sha256']==approved[key]['sha256']
assert sum(v['frames'] for v in m['records'])==2344 and cfg['missing_old_frames_ids']==[]
assert all(v['source_proof']['old_original_frames'].get('available') is not False and v['source_proof']['source_bundles_identical_to_prior'] for v in packet['actions'])
assert read(E/'sequential-regression.json')['result']=='PASS'
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==0 and policy['last_full_web_regression_page_sha256']==r['page_sha256']
ledger=read(E/'lighting-cover-registry-update.json');assert ledger['result']=='PASS' and ledger['row_count_unchanged']==162 and len(ledger['changes'])==10 and ledger['nonlisted_rows_unchanged']
registry_path=A/'LW后半154_当前封面清单_20261120.json';reg=read(registry_path);old={v['key']:v for v in read(ledger['source_registry'])['rows']};new={v['key']:v for v in reg['rows']};assert set(old)==set(new) and {k for k in old if old[k]!=new[k]}==set(cfg['lighting_cover_registry_keys'])==set(r['keys'])
assert reg['last_site_receipt_sha256']==sha(dest) and read(reg['coverage_receipt'])['current_cover_registry_sha256']==sha(registry_path)
assert read(E/'binary-backing-audit.json')['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0 and read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
run(S/'render_reviewed_media_contacts.py','--evidence-dir',E)
finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed'];(E/'fresh-finish.json').write_text(json.dumps(finish,ensure_ascii=False,indent=2),encoding='utf-8')
method=E/'方法与接管.md';assert not method.exists()
method.write_text('''# LW修复第四10：接管要点

11-20 16:35精确批准16180/16183/16185/16186/16187/16190/16195/16196/16198/16209，同ID替换媒体10；源manifest ab7e5959…与独立producer第四10批准副本逐40媒体SHA绑定。新GIF封面≤6秒/3MiB，完整区间GIF和原帧MP4进详情，旧封面/旧全GIF/MP4都保历史。原ID/配置/资源根、标签、Shader/材质/贴图不改，无新增警告。新增A/B/C/D均0，全库资源GIF仍A483/B14/C0/D12、静图63，SS161/314与LW特效12/12不变。

10款新旧PNG ZIP全部实际读取核SHA及probe/done，共2344新原帧，不使用缺档兜底。最小input的原package/revision/sha不补写，通过精确IDs、原V28同机位revision、APK97ef21d289cdeabc39241d9a0ae892f0cfb5f3bebadb4ec8c1f85102ce4c7b3e和冻结sample_stage绑定原根/原请求/依赖闭包。14:04只批准方法，当前媒体资格由16:35精确派单及独立批准提供；原manifest和input历史旗标保真，非原客户端实拍。

此批10款全在后半当前封面清单（旧名154，当前162行）；沿上一批的通用close同步方式，只更新这10行，其余152行实比保持。旧cover_replacement_source保到previous_cover_replacement_source，新来源以approved_v28_full_media_replacement_v1记当前GIF/全GIF/MP4及完整证据。初始154历史回执不动，当前receipt和coverage SHA同步，具体差集见lighting-cover-registry-update.json。不能套用旧154行、仅cover-only的审计工具。

本批是基线后第3批，已跑本地/线上当前10key复制/来源/真实媒体/播放与历史、390px/登录正反/性能，加全站native --check-copy/ABC/既有增量回归及默认已验/施工分组。GUI finish/complete通过后全站基线重置；下一次第3批或新2小时截止先到触发，没有后台调度。72个旧实拍证据文件只复用硬链接存储，浏览器仍实际下载/核SHA和播放，不用缓存替代本轮验收。

恢复入口：approved_scope/keys/inputs → attachment-plan/apply一次 → build/local/full-local-all → accept_reviewed_gallery_batch（close_script=close_lw_configured_batch.py）→ sequential-regression → GUI/正式回执/10行清单同步。若已上传后某个验收失败，保持失败记录，可用同工具--resume-after-publish验证原上传SHA后续验，不能重新apply或重复上传；门槛不放宽。

所有新媒体/元数据/TEMP实际D，E保护19528文件新增/改动/删除0；本窗设备、渲染、删除、移动0。接触表原GIF首帧+中帧及原名字体位于审查接触表/20261120/LW发黑修复第四10/lighting_replacement_首中帧.png。当前交付与源码/台账差集分别挂在父目录交付与接管、线上回执和本目录inputs中。
''',encoding='utf-8')
doc=A/'LW发黑修复第四10_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');marker='<!-- lw-light-fix4-method -->';assert marker not in text;text+='\n'+marker+'\n**本批只替换同ID媒体10，新增0。** [原ZIP证据、10行清单同步和全站回归恢复](网页验收_LW发黑修复第四10_20261120/方法与接管.md) · [精确清单差集](网页验收_LW发黑修复第四10_20261120/lighting-cover-registry-update.json)。\n';doc.write_text(text,encoding='utf-8')
with Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md').open('a',encoding='utf-8') as f:f.write('\n- LW修复第四10：全部旧ZIP可读，后半162行清单只换10行，full基线重置；见[接管](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_LW发黑修复第四10_20261120/方法与接管.md)。\n')
audit=read(E/'binary-backing-audit.json');free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'16:35 LW发黑修复第四10已替换上线：16180/16183/16185/16186/16187/16190/16195/16196/16198/16209；ID/配置/原标签/旧媒体保留，新增A/B/C/D=0，累计GIF A483/B14/C0/D12+静图63，SS161/314和LW特效12/12不变。新旧ZIP全部实核，2344新原帧，源ab7e…/producer批准40媒体SHA绑定。local+online逐key复制/来源/实际媒体/播放/历史/390px/登录/性能、第三批全站native --check-copy/ABC/既有增量/默认合格及GUI{r["gui_views"]}finish-complete/fresh finish全PASS。后半清单162行只更新10行、另152行不变，当前receipt/coverage SHA同步，基准不改。回执{dest}；接触表审查接触表/20261120/LW发黑修复第四10/lighting_replacement_首中帧.png。新{audit["new_binary_count"]}媒体/{audit["new_binary_bytes"]}B均D，{audit["legacy_binary_count"]}旧URL保留；E保护19528文件0写入，设备/渲染/删除/移动0，待接0。全站基线清零，下次第3批或{policy["next_full_web_regression_due_at"]}先到。C/D/E余GiB={free}。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg));print(json.dumps({'result':'FINAL_PASS','replaced':10,'new_A_B_C_D':[0,0,0,0],'registry_changed_rows':10,'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))

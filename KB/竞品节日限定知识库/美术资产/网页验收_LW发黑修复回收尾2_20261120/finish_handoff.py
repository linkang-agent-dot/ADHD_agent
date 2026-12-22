"""Record the final two frozen replacements after the due full regression."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
 r=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;return r.stdout
dest=A/'LW发黑修复回收尾2_线上交付_20261120.json';r=read(dest);cfg=read(E/'batch.json');scope=read(E/'approved_scope.json');packet=read(E/'attachment.json')
assert r['result']=='PASS' and r['replacement_count']==2 and r['new_A_B_C_D']==[0,0,0,0] and r['gui']['finish']['passed'] and r['gui']['complete']['passed']
assert set(r['keys'])==set(packet['replacement_keys'])=={'last_war-skin-16124','last_war-skin-16126'} and not r['quality_warning_ids']
assert r['resource_gif_appearance_totals_4']==dict(city=493,march_skin=14,march_fx=0,city_fx=12) and sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
src=scope['sources'][0];assert sha(src['original_path'])==sha(src['path'])==src['sha256'];m=read(src['path']);pd=read(scope['supplements']['producer_approved.json']['path']);assert pd['source_review_manifest_sha256']==src['sha256']
for row in m['records']:
 approved=next(v for v in pd['records'] if v['id']==row['id'])
 for key in ['cover','detail','mp4','original_frames']:assert row[key]['sha256']==approved[key]['sha256']
assert sum(v['frames'] for v in m['records'])==451
for action in packet['actions']:
 p=action['source_proof'];f=p['unavailable_old_png_evidence'];assert p['source_bundles_identical_to_prior'] and p['old_original_frames']['available'] is False and f['retained_files_rehashed'] and f['old_png_rehashed'] is False and not f['probe_read_from_original_zip']
 assert read(f['old_retained_cycle_probe']['path'])['diagnosticOnly'] is False and read(f['old_retained_cycle_done']['path'])['capture_complete']
assert read(E/'sequential-regression.json')['result']=='PASS' and read(E/'full-local-all-steps.json')['result']=='PASS'
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==0 and cfg['full_regression'] and policy['last_full_web_regression_page_sha256']==r['page_sha256']
assert policy['sprint']['AWM_jobs_per_window_max']==1 and not policy['sprint']['AWM_encode_allowed']
rp=A/'LW后半154_当前封面清单_20261120.json';reg=read(rp);assert reg['rows']==read(cfg['lighting_cover_registry_before'])['rows'] and len(reg['rows'])==162 and not cfg['lighting_cover_registry_keys']
assert reg['last_site_receipt_sha256']==sha(dest) and read(reg['coverage_receipt'])['current_cover_registry_sha256']==sha(rp)
audit=read(E/'binary-backing-audit.json');assert audit['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0 and read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
titles=['LW修复10_D特效10','LW发黑修复第二10','LW发黑修复第三10高光','LW发黑修复第四10','LW发黑修复第五10','LW发黑修复第六10','LW发黑修复尾9','LW发黑修复回收请求10','LW发黑修复回收尾2'];rs=[read(A/(v+'_线上交付_20261120.json')) for v in titles];assert all(v['result']=='PASS' for v in rs)
fixed=set().union(*(set(v['replacement_keys']) for v in rs));assert len(fixed)==sum(v['replacement_count'] for v in rs)==81
run(S/'render_reviewed_media_contacts.py','--evidence-dir',E)
method=E/'方法与接管.md';assert not method.exists();method.write_text('''# LW发黑修复回收尾2：接管要点

17:16仅批准16124/16126当前源版本，同ID媒体替换2，新增A/B/C/D均0。原ID/配置/标签、根及全部依赖、Shader/材质/贴图保持；原input/manifest历史旗标不改。批准绑定manifest SHA912f7a8aaff6dc53bafd7452c9496d3125ceacda1c06f647a693cb3577f8f513及独立producer8媒体SHA。正式替换序列累计81个不同ID，不当新增外观；3个方法样本不自动当作新版媒体上线回执。

两款新451原帧和完整MP4/GIF原字节保留，封面为批准6秒高光、≤3MiB，完整源区间进详情，旧媒体进历史、不删除，不重编码/重裁切。原PNG ZIP均缺档，但原accepted manifest指向的完整probe/done/原request及旧MP4保留；复用显式retained_old_evidence_ids分支，核组件计数、完整时钟、原请求及依赖SHA、实际旧视频12fps/帧数。旧ZIP仍available=false、old_png_rehashed=false；重核当前独立留存文件，不声称从旧ZIP读取，不将完整probe伪称诊断。

本2款均属前半，后半当前清单162行的rows逐字典比对全部不变；只同步当前网页/回执/coverage SHA，旧基准不改。overlay只变批准2key，其他key和原媒体URL保持。

SS原排序飞艇10为上一全站基线，尾9和回收请求10之后本批第3批，故fresh全站本地native --check-copy/ABC/旧增量均PASS后发布，再做线上全站相应回归、逐key复制/来源与媒体下载SHA/新MP4播放/历史、390px/登录正反/严格性能/默认合格，GUI finish+complete PASS。基线随本批清零，下一第3批或新两小时截止先到。没有后台调度，不拿旧版回归冒充本轮。

全库资源GIF仍A493/B14/C0/D12、主城静图63，SS171/314、LW主城特效12/12不变。新媒体/分片元数据/TEMP实际D，E保护目录只读，本窗设备/渲染/删除/移动/AWM提交均0。AWM17:10限流仍有效，整点计数只报本窗。恢复入口是batch/approved_scope/inputs→attachment预检59项→apply一次→build/local/full-local-all→accept_reviewed_gallery_batch→全站online→通用close/summary；不得重跑本批apply或重复上传。
''',encoding='utf-8')
doc=A/'LW发黑修复回收尾2_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');marker='<!-- lw-light-recovered-tail2-method -->';assert marker not in text;doc.write_text(text+'\n'+marker+'\n同ID替换2，正式媒体替换序列81，新增外观0。[来源与缺档凭据、162行保持及第三批全站回归恢复](网页验收_LW发黑修复回收尾2_20261120/方法与接管.md)。\n',encoding='utf-8')
with Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md').open('a',encoding='utf-8') as f:f.write('\n- LW回收尾2：原完整probe/done+旧视频核证；后半162行保持，第三批全站回归已完成，基线清零。见[接管](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_LW发黑修复回收尾2_20261120/方法与接管.md)。\n')
free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'17:16 LW回收尾2精确16124/16126已替换上线，原ID/配置/标签/旧媒体历史保持，新增A/B/C/D=0，正式媒体替换序列累计81不同ID。source912f7…与producer8媒体SHA绑定，451新原帧；旧ZIP缺档用原accepted manifest指向的完整probe/done+实际旧视频/原请求核证，明确未重核旧ZIP。第三批fresh全站local/online native --check-copy/ABC/旧增量、逐key复制/来源/媒体/新MP4/历史/390px/登录/严格性能/默认已验及GUI{r["gui_views"]}finish-complete全PASS。全库GIF A493/B14/C0/D12+静图63，后半清单162行rows全部保持。回执{dest}；接触表审查接触表/20261120/LW发黑修复回收尾2/lighting_replacement_首中帧.png。新{audit["new_binary_count"]}媒体/{audit["new_binary_bytes"]}B均D，{audit["legacy_binary_count"]}旧URL保持；E保护目录0写入，设备/渲染/删除/移动/AWM本小时提交0，已批待接0。基线已清零，下次第3批或{policy["next_full_web_regression_due_at"]}先到；C/D/E余GiB={free}。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg));print(json.dumps({'result':'FINAL_PASS','replaced':2,'formal_replacements_cumulative':81,'new_A_B_C_D':[0,0,0,0],'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))

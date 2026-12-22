"""Finish ten precise same-ID replacements, retaining native landscape/portrait outputs."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
 r=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;return r.stdout
dest=A/'LW发黑修复回收请求10_线上交付_20261120.json';r=read(dest);cfg=read(E/'batch.json');scope=read(E/'approved_scope.json');packet=read(E/'attachment.json')
assert r['result']=='PASS' and r['replacement_count']==10 and r['new_A_B_C_D']==[0,0,0,0] and r['gui']['complete']['passed']
assert set(r['keys'])==set(scope['approved_keys'])==set(packet['replacement_keys']) and set(r['quality_warning_ids'])=={'16189','16215'}
assert r['resource_gif_appearance_totals_4']==dict(city=493,march_skin=14,march_fx=0,city_fx=12) and sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
src=scope['sources'][0];assert sha(src['path'])==sha(src['original_path'])==src['sha256'];m=read(src['path']);pd=read(scope['supplements']['producer_approved.json']['path']);assert pd['source_review_manifest_sha256']==src['sha256']
for row in m['records']:
 ap=next(v for v in pd['records'] if v['id']==row['id'])
 for key in ['cover','detail','mp4','original_frames']:assert row[key]['sha256']==ap[key]['sha256']
assert sum(v['frames'] for v in m['records'])==2260
missing={'16041','16059','16075','16080','16082'};assert set(cfg['missing_old_frames_ids'])==set(cfg['retained_old_evidence_ids'])==missing
for action in packet['actions']:
 p=action['source_proof'];sid=action['key'].rsplit('-',1)[-1];assert p['source_bundles_identical_to_prior']
 if sid in missing:
  old=p['old_original_frames'];fallback=p['unavailable_old_png_evidence'];assert old['available'] is False and old['bytes_rehashed_this_batch'] is False and fallback['old_png_rehashed'] is False and fallback['retained_files_rehashed'] and not fallback['probe_read_from_original_zip']
  probe=read(fallback['old_retained_cycle_probe']['path']);done=read(fallback['old_retained_cycle_done']['path']);assert probe['diagnosticOnly'] is False and done['capture_complete'] and not done['failed']
 else:assert p['old_original_frames'].get('available') is not False
dimensions=read(E/'native_dimensions_preserved.json');assert dimensions['result']=='PASS' and dimensions['video_native_dimensions_and_frame_counts_verified'] and not dimensions['media_transcoded_by_web_writer'] and not dimensions['native_frames_resized']
assert {tuple(v['native_size']) for v in dimensions['rows']}=={(768,768),(1536,1024),(1024,1536)}
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==2 and not cfg['full_regression'] and policy['sprint']['AWM_jobs_per_window_max']==1 and not policy['sprint']['AWM_encode_allowed']
assert read(E/'shared-regression/online-verification.json')['result']=='PASS'
ledger=read(E/'lighting-cover-registry-update.json');assert ledger['result']=='PASS' and ledger['row_count_unchanged']==162 and ledger['nonlisted_rows_unchanged'] and len(ledger['changes'])==5
rp=A/'LW后半154_当前封面清单_20261120.json';reg=read(rp);old={v['key']:v for v in read(ledger['source_registry'])['rows']};new={v['key']:v for v in reg['rows']};assert set(old)==set(new) and {k for k in old if old[k]!=new[k]}==set(cfg['lighting_cover_registry_keys'])==set(r['keys'])&set(new)
assert reg['last_site_receipt_sha256']==sha(dest) and read(reg['coverage_receipt'])['current_cover_registry_sha256']==sha(rp)
audit=read(E/'binary-backing-audit.json');assert audit['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0 and read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
titles=['LW修复10_D特效10','LW发黑修复第二10','LW发黑修复第三10高光','LW发黑修复第四10','LW发黑修复第五10','LW发黑修复第六10','LW发黑修复尾9','LW发黑修复回收请求10'];receipts=[read(A/(v+'_线上交付_20261120.json')) for v in titles];assert all(v['result']=='PASS' for v in receipts)
fixed=set().union(*(set(v['replacement_keys']) for v in receipts));assert len(fixed)==sum(v['replacement_count'] for v in receipts)==79
run(S/'render_reviewed_media_contacts.py','--evidence-dir',E);finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed'];(E/'fresh-finish.json').write_text(json.dumps(finish,ensure_ascii=False,indent=2),encoding='utf-8')
method=E/'方法与接管.md';assert not method.exists();method.write_text('''# LW角色发黑修复回收请求10：接管要点

17:13仅批准16149/16154/16176/16189/16215/16041/16059/16075/16080/16082。本批同ID替换10，新增A/B/C/D均0；16189/16215原偏小标签保留。正式替换序列累计79个不同ID；不由旧方法样本批准推断其他新版媒体已上线。源manifest c226ac23045edb4a3972268035a81ab42fcd6a4a0fd91444cede5a7c690935cc与独立producer40媒体SHA绑定。原input/manifest旗标不改，源Shader/材质/贴图、根与全部bundle依赖SHA及原时序保持。

横/竖幅原尺寸保留：16176原PNG和MP4为1536×1024；16059/16075/16080/16082为1024×1536，其余768×768。2260新原帧与MP4实读尺寸/帧数/12fps一致，接库不重编码；封面与详情GIF按批准原字节和各自长宽保持，页面contain展示。封面≤6秒/3MiB，全区间GIF和原尺寸MP4进详情，旧封面/详情媒体历史留档，不删除。

旧PNG缺档五款16041/16059/16075/16080/16082：初始固定diagnostic路径不存在，未apply就停止。原accepted manifest.original_evidence_directory实际保留完整probe.json/done.json/原request，不是诊断。新显式retained_old_evidence_ids分支核原accepted manifest SHA/原root与全部依赖SHA、原MP4真实12fps/帧数、保留probe组件计数及done完整时钟；来源目录必须与已冻结旧request目录相同。旧ZIP仍available=false、bytes_rehashed=false、old_png_rehashed=false；重核的是当前留存独立文件，不声称从旧ZIP读取，也不把完整probe伪作diagnostic。其余5旧ZIP实读。既有仅诊断兜底分支保留，未显式指定仍不允许缺档绕过。

后半当前清单旧名154、实际162行；本批5个后半key更新、其余157行保持，前半5key不硬塞入此清单。旧来源历史保留，lighting-cover-registry-update.json记录精确差集，当前receipt/coverage SHA同步。overlay只改批准10key，其他key不变。

复用纯LW链：approved_scope/keys/inputs冻结→attachment-plan218项→apply一次→build/local→run_ss_gallery_acceptance按cfg选择LW verifier/通用close→online复制/来源下载/实际媒体SHA/新MP4播放/历史、390px/登录正反/严格性能/默认已验/共享旧增量→GUI finish+complete。SS原排序飞艇10为全站基线，尾9是其后第1批，本批第2批；下一次第3批或既定两小时截止先到全站回归，无后台调度，不把本批增量说成全站。

全库资源GIF仍A493/B14/C0/D12、主城静图63；SS171/314、LW主城特效12/12不变。新媒体/分片元数据/TEMP实际D，E保护目录只读，本窗渲染/设备/删除/移动/AWM提交均0。AWM17:10限流保留在接管和整点脚本，编码本机、每窗job≤1/全窗≤3、至少5款一job、同款失败2次停；本窗不生产。新批用新目录，勿重跑本批apply或重复上传。
''',encoding='utf-8')
doc=A/'LW发黑修复回收请求10_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');marker='<!-- lw-light-recovered10-method -->';assert marker not in text;doc.write_text(text+'\n'+marker+'\n同ID替换10，正式修复序列79，新增外观0。[横竖幅原尺寸、旧ZIP缺档凭据、5行清单同步及恢复](网页验收_LW发黑修复回收请求10_20261120/方法与接管.md)。\n',encoding='utf-8')
with Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md').open('a',encoding='utf-8') as f:f.write('\n- LW回收请求10：5旧ZIP缺档以原manifest指向的完整probe/done+实际旧MP4核证，原横竖幅MP4/原帧保持；后半清单只更新5行。见[接管](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_LW发黑修复回收请求10_20261120/方法与接管.md)。\n')
free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'17:13 LW回收请求精确10已替换上线，原ID/配置/标签/旧媒体历史保留；16189/16215保偏小，新A/B/C/D=0，正式替换序列累计79不同ID。原PNG/MP4横1536x1024、竖1024x1536、方768x768原尺寸保留，接库不转码；sourcec226ac…及producer40媒体SHA对应，2260新原帧。5旧ZIP实读，5缺档按原accepted manifest指向的完整probe/done+实际旧MP4/原请求核证，明确旧ZIP未重核，不把完整probe当diagnostic。local/online复制/来源/媒体/新视频/历史/390px/登录/严格性能/默认已验/共享回归与GUI{r["gui_views"]}finish-complete/fresh finish PASS。后半162行仅更新5行、157行保持；全库GIF A493/B14/C0/D12+静图63。回执{dest}；接触表审查接触表/20261120/LW发黑修复回收请求10/lighting_replacement_首中帧.png。新{audit["new_binary_count"]}媒体/{audit["new_binary_bytes"]}B均D，{audit["legacy_binary_count"]}旧URL保留，E0写入，设备/渲染/删除/移动/AWM提交0。已批待接0，本次基线后第2批，下次第3批或{policy["next_full_web_regression_due_at"]}先到；C/D/E余GiB={free}。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg));print(json.dumps({'result':'FINAL_PASS','replaced':10,'formal_replacements_cumulative':79,'new_A_B_C_D':[0,0,0,0],'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))

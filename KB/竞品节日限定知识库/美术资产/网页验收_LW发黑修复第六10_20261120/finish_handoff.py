"""Finish the exact fifth10 with history retained and incremental acceptance."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
 v=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert v.returncode==0,v.stdout+v.stderr;return v.stdout
dest=A/'LW发黑修复第六10_线上交付_20261120.json';r=read(dest);cfg=read(E/'batch.json');scope=read(E/'approved_scope.json');packet=read(E/'attachment.json')
assert r['result']=='PASS' and r['replacement_count']==10 and r['new_A_B_C_D']==[0,0,0,0] and not r['quality_warning_ids'] and r['gui']['complete']['passed']
assert set(r['keys'])==set(scope['approved_keys'])==set(packet['replacement_keys']) and r['resource_gif_appearance_totals_4']==dict(city=483,march_skin=14,march_fx=0,city_fx=12)
assert sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
src=scope['sources'][0];assert sha(src['original_path'])==sha(src['path'])==src['sha256'];m=read(src['path']);p=scope['supplements']['producer_approved.json'];pd=read(p['path']);assert sha(p['path'])==p['sha256'] and pd['source_review_manifest_sha256']==src['sha256']
for row in m['records']:
 approved=next(v for v in pd['records'] if v['id']==row['id'])
 for key in ['cover','detail','mp4','original_frames']:assert row[key]['sha256']==approved[key]['sha256']
assert sum(v['frames'] for v in m['records'])==2326 and cfg['missing_old_frames_ids']==[] and not (E/'dynamic_audit_before.json').exists()
assert all(v['source_proof']['old_original_frames'].get('available') is not False and v['source_proof']['source_bundles_identical_to_prior'] for v in packet['actions'])
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==2 and cfg['full_regression'] is False
assert read(E/'shared-regression/online-verification.json')['result']=='PASS'
ledger=read(E/'lighting-cover-registry-update.json');assert ledger['result']=='PASS' and ledger['row_count_unchanged']==162 and ledger['nonlisted_rows_unchanged'] and len(ledger['changes'])==10
rp=A/'LW后半154_当前封面清单_20261120.json';reg=read(rp);old={v['key']:v for v in read(ledger['source_registry'])['rows']};new={v['key']:v for v in reg['rows']};assert set(old)==set(new) and {k for k in old if old[k]!=new[k]}==set(r['keys'])==set(cfg['lighting_cover_registry_keys'])
assert reg['last_site_receipt_sha256']==sha(dest) and read(reg['coverage_receipt'])['current_cover_registry_sha256']==sha(rp)
assert read(E/'binary-backing-audit.json')['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0 and read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
run(S/'render_reviewed_media_contacts.py','--evidence-dir',E);finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed'];(E/'fresh-finish.json').write_text(json.dumps(finish,ensure_ascii=False,indent=2),encoding='utf-8')
method=E/'方法与接管.md';assert not method.exists();method.write_text('''# LW发黑修复第六10：接管要点

11-20 16:53精确批准16270/16275/16276/16281/16282/16290/16292/16298/16300/16302，本批同ID媒体替换10，新增A/B/C/D均0。源manifest e72a98bb…与独立producer第六10批准副本逐40媒体SHA绑定，原manifest/原input旗标不改。原标签、配置、资源根及旧GIF/MP4保留，旧媒体在详情历史留档，原PNG证据不删。封面≤6秒/3MiB，全区间GIF与原帧MP4进详情，非原客户端实拍；本批没有新增警告。

10款新旧PNG ZIP均实际核SHA和probe/done，共2326新原帧，无缺档兜底。最小input保持原package/revision/sha，通过精确ID、冻结sample_stage、原请求及全bundle依赖SHA、固定V28 APK97ef21d289cdeabc39241d9a0ae892f0cfb5f3bebadb4ec8c1f85102ce4c7b3e绑定；源Shader/材质/贴图和原机位/时序不改。14:04只批准方法，当前版本资格按16:53精确批准。

后半当前封面清单旧名154、实际162行，本批仅10行更新当前封面与V28新媒体来源，其余152行实比不变。前次封面来源保留历史，原overlay cover_replacement_proof仍为旧历史，新媒体看original_world_proof.lighting_media_replacement。lighting-cover-registry-update.json保旧表SHA/差集，当前receipt与coverage SHA同步，原154基准回执不改。

第四10已完成全站回归并重置基线，本批为其后第2批：本地/线上逐key复制、来源下载、真实媒体SHA/新MP4播放/历史留档、390px/登录正反/严格性能、默认已验和共享旧增量回归均通过，GUI finish/complete收口。下一次第3批或既定2小时截止先到全站回归，无后台调度；不重复宣称本批又跑全站。

恢复链路：approved_scope/keys/inputs → attachment预检189项/apply一次 → build/local → run_ss_gallery_acceptance（按cfg选择LW verifier和通用close）→ online/verified-scope/performance/shared → GUI与正式回执/10行清单同步。新批用新目录，不重跑本批apply或重复上传。纯LW媒体替换不会修改has_dynamic缓存，后续准备不再复制无引用的SS-only dynamic_audit_before约161MiB；SS准入仍自行冻结并验其缓存。已有快照未删。

全库资源GIF仍A483/B14/C0/D12、静图63；SS161/314、LW主城特效12/12不变。新网页媒体/分片元数据/TEMP在D，E保护19528文件只读，本窗设备/渲染/删除/移动0。接触表原GIF首帧/中帧及原名字体见审查接触表/20261120/LW发黑修复第六10/lighting_replacement_首中帧.png；当前交付、源码和机器回执挂在父目录交付与接管及本目录inputs。
''',encoding='utf-8')
doc=A/'LW发黑修复第六10_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');marker='<!-- lw-light-fix5-method -->';assert marker not in text;text+='\n'+marker+'\n**本批只替换同ID媒体10，新增0。** [版本/原ZIP证据、10行清单同步与增量批验恢复](网页验收_LW发黑修复第六10_20261120/方法与接管.md) · [清单精确差集](网页验收_LW发黑修复第六10_20261120/lighting-cover-registry-update.json)。\n';doc.write_text(text,encoding='utf-8')
with Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md').open('a',encoding='utf-8') as f:f.write('\n- LW修复第六10：增量批验、10行清单同步；纯LW准备省去未引用SS-only before快照约161MiB，不删已有文件。见[接管](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_LW发黑修复第六10_20261120/方法与接管.md)。\n')
audit=read(E/'binary-backing-audit.json');free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'16:53 LW发黑修复第六10已替换上线：16270/16275/16276/16281/16282/16290/16292/16298/16300/16302；ID/配置/原标签/原资源与旧媒体历史保留，新A/B/C/D=0。累计GIF A483/B14/C0/D12+静图63，SS161/314、LW特效12/12不变。sourcee72a…及producer批准40媒体SHA匹配，新旧ZIP实核、2326新原帧，无缺档适配。local/online复制/来源/实际媒体/新视频/历史/390px/登录/性能/默认已验/共享回归及GUI{r["gui_views"]}finish-complete/fresh finish全PASS。后半162行清单仅改10行、152行不变，当前receipt/coverage SHA同步、历史基准不改。回执{dest}；接触表审查接触表/20261120/LW发黑修复第六10/lighting_replacement_首中帧.png。新{audit["new_binary_count"]}媒体/{audit["new_binary_bytes"]}B均D，{audit["legacy_binary_count"]}旧URL保留；E保护19528文件0写入，设备/渲染/删除/移动0，待接0。当前为全站基线后第2批，下次第3批或{policy["next_full_web_regression_due_at"]}先到。纯LW已省不必要161MiB快照，旧文件未删；C/D/E余GiB={free}。'
prior_titles=['LW修复10_D特效10','LW发黑修复第二10','LW发黑修复第三10高光','LW发黑修复第四10','LW发黑修复第五10','LW发黑修复第六10']
prior_receipts=[read(A/(v+'_线上交付_20261120.json')) for v in prior_titles];assert all(v['result']=='PASS' for v in prior_receipts)
fixed_keys=set().union(*(set(v['replacement_keys']) for v in prior_receipts));assert len(fixed_keys)==60 and sum(v['replacement_count'] for v in prior_receipts)==60
msg+='本接库修复序列首六批累计60条同ID媒体替换，不当作60个新增外观。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg));print(json.dumps({'result':'FINAL_PASS','replaced':10,'new_A_B_C_D':[0,0,0,0],'registry_changed_rows':10,'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))

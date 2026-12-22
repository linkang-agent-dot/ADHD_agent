"""Close nine approved media replacements; do not count them as new appearances."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
 r=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;return r.stdout
dest=A/'LW发黑修复尾9_线上交付_20261120.json';r=read(dest);cfg=read(E/'batch.json');scope=read(E/'approved_scope.json');packet=read(E/'attachment.json')
assert r['result']=='PASS' and r['replacement_count']==9 and r['new_A_B_C_D']==[0,0,0,0] and r['gui']['complete']['passed']
assert set(r['keys'])==set(scope['approved_keys'])==set(packet['replacement_keys']) and not r['quality_warning_ids']
assert r['resource_gif_appearance_totals_4']==dict(city=493,march_skin=14,march_fx=0,city_fx=12)
assert sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
src=scope['sources'][0];assert sha(src['path'])==sha(src['original_path'])==src['sha256'];m=read(src['path']);pd=read(scope['supplements']['producer_approved.json']['path']);assert pd['source_review_manifest_sha256']==src['sha256']
for row in m['records']:
 approved=next(v for v in pd['records'] if v['id']==row['id'])
 for key in ['cover','detail','mp4','original_frames']:assert row[key]['sha256']==approved[key]['sha256']
assert sum(v['frames'] for v in m['records'])==2101 and cfg['missing_old_frames_ids']==[]
assert all(v['source_proof']['old_original_frames'].get('available') is not False and v['source_proof']['source_bundles_identical_to_prior'] for v in packet['actions'])
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==1 and not cfg['full_regression']
assert read(E/'shared-regression/online-verification.json')['result']=='PASS'
ledger=read(E/'lighting-cover-registry-update.json');assert ledger['result']=='PASS' and ledger['row_count_unchanged']==162 and ledger['nonlisted_rows_unchanged'] and len(ledger['changes'])==9
rp=A/'LW后半154_当前封面清单_20261120.json';reg=read(rp);old={v['key']:v for v in read(ledger['source_registry'])['rows']};new={v['key']:v for v in reg['rows']}
assert set(old)==set(new) and {k for k in old if old[k]!=new[k]}==set(r['keys']) and reg['last_site_receipt_sha256']==sha(dest) and read(reg['coverage_receipt'])['current_cover_registry_sha256']==sha(rp)
audit=read(E/'binary-backing-audit.json');assert audit['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0
assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
titles=['LW修复10_D特效10','LW发黑修复第二10','LW发黑修复第三10高光','LW发黑修复第四10','LW发黑修复第五10','LW发黑修复第六10','LW发黑修复尾9']
receipts=[read(A/(v+'_线上交付_20261120.json')) for v in titles];assert all(v['result']=='PASS' for v in receipts)
fixed=set().union(*(set(v['replacement_keys']) for v in receipts));assert len(fixed)==sum(v['replacement_count'] for v in receipts)==69
run(S/'render_reviewed_media_contacts.py','--evidence-dir',E)
finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed'];(E/'fresh-finish.json').write_text(json.dumps(finish,ensure_ascii=False,indent=2),encoding='utf-8')
method=E/'方法与接管.md';assert not method.exists()
method.write_text('''# LW角色发黑修复尾9：接管要点

17:00精确批准16303/16305/16306/16307/16310/16311/16312/16314/16317，已替换本版封面/全区间GIF/原帧MP4。ID、原配置、原标签和原Shader/材质/贴图及全部依赖保持，旧封面/详情媒体进历史，不删除。新A/B/C/D=0，本窗正式替换序列首六10+尾9合计69个不同ID；leader所称72=样本3+正式69，不能将这69写成新增外观，也不能将旧方法批准自动当作3样本新版已上线。

批准绑定源manifest SHA22ec95c8d33ab7e768eb6bec96272c4cf6034cc70a7e58b5a8a9a7e43d8d630d和独立producer批准36媒体SHA。历史manifest/input旗标不改；原V28宿主APK、sample_stage、原请求、全依赖SHA核对，9款新旧原PNG ZIP均在，共2101新原帧，无缺档兜底。方法样本批准仅作方法证据，当前媒体资格取17:00精确源版本。封面不超6秒/3MiB，全区间进详情，非原客户端实拍，不宣称随机粒子严格回相。

后半当前清单旧名154、实际162行，仅本9行改V28封面与媒体来源，其余153行保持；前版来源历史保留。lighting-cover-registry-update.json记录前表与差集，当前网页回执/coverage SHA同步，历史基准不改。overlay仅9key变化，非本批不改。

采用已验证纯LW媒体替换链：approved_scope/keys/inputs冻结→attachment-plan171项→apply一次→build/local→run_ss_gallery_acceptance按cfg选择LW verifier/通用close→online逐key check-copy/来源下载/真实媒体SHA/新MP4播放/历史留档、390px/登录正反/严格性能/默认已验/共享旧增量→GUI finish+complete。SS原排序飞艇10刚完成全站回归，本批为其后第1批；本批不重复跑全站，下次第3批或既定2小时截止先到。

全库资源GIF仍A493/B14/C0/D12，主城静图63；SS171/314、LW主城特效12/12不变。新网页媒体/元数据/TEMP全部实际D，E保护目录只读；本窗渲染/设备/删除/移动0。纯LW不复制无引用的SS动态缓存before快照。接触表为原GIF首帧+中帧，沿用原名称多语字体；审查接触表/20261120/LW发黑修复尾9/lighting_replacement_首中帧.png。新批用新目录，勿重跑本批apply或重复上传。
''',encoding='utf-8')
doc=A/'LW发黑修复尾9_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');marker='<!-- lw-light-tail9-method -->';assert marker not in text
doc.write_text(text+'\n'+marker+'\n本批同ID媒体替换9，正式替换序列累计69，新增外观0。[原帧/版本绑定、9行清单同步和批验恢复](网页验收_LW发黑修复尾9_20261120/方法与接管.md)。\n',encoding='utf-8')
with Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md').open('a',encoding='utf-8') as f:f.write('\n- LW发黑修复尾9：9行版本清单与原媒体历史保留，正式替换序列69，新增0。见[接管](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_LW发黑修复尾9_20261120/方法与接管.md)。\n')
free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'17:00 LW发黑修复尾9已替换上线，ID/配置/标签/原资源不变，旧媒体历史留档，新A/B/C/D=0。正式修复序列累计69不同ID（首六10+尾9）；leader72口径=样本3+正式69，本次只接精确9。累计GIF A493/B14/C0/D12+静图63，SS171/314、LW特效12/12不变。source22ec95…和producer36媒体SHA绑定，新旧ZIP实核、2101新原帧。local/online复制/来源/媒体/新MP4/历史/390px/登录/严格性能/默认已验/共享回归及GUI{r["gui_views"]}finish-complete/fresh finish PASS。162行后半清单仅改9、153不变；回执{dest}；接触表审查接触表/20261120/LW发黑修复尾9/lighting_replacement_首中帧.png。新{audit["new_binary_count"]}媒体/{audit["new_binary_bytes"]}B均D，{audit["legacy_binary_count"]}旧URL保留，E保护目录0写入，渲染/设备/删除/移动0。待接0，本次为全站基线后第1批；下次第3批或{policy["next_full_web_regression_due_at"]}先到。C/D/E余GiB={free}。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg))
print(json.dumps({'result':'FINAL_PASS','replaced':9,'formal_replacements_cumulative':69,'new_A_B_C_D':[0,0,0,0],'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))

"""Finalize the approved third ten, preserving explicit highlight and half-registry provenance."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
 r=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;return r.stdout
dest=A/'LW发黑修复第三10高光_线上交付_20261120.json';r=read(dest);cfg=read(E/'batch.json');packet=read(E/'attachment.json');scope=read(E/'approved_scope.json')
assert r['result']=='PASS' and r['replacement_count']==10 and r['new_A_B_C_D']==[0,0,0,0]
assert set(r['keys'])==set(packet['replacement_keys'])==set(scope['approved_keys']) and r['quality_warning_ids']==['16092']
assert r['resource_gif_appearance_totals_4']==dict(city=483,march_skin=14,march_fx=0,city_fx=12) and r['gui']['complete']['passed']
assert sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
source=scope['sources'][0];assert sha(source['original_path'])==sha(source['path'])==source['sha256'];m=read(source['path'])
producer=scope['supplements']['producer_approved.json'];pd=read(producer['path']);assert sha(producer['path'])==producer['sha256'] and pd['source_review_manifest_sha256']==source['sha256']
for row in m['records']:
 approved=next(v for v in pd['records'] if v['id']==row['id'])
 for key in ['cover','detail','mp4','original_frames']:assert row[key]['sha256']==approved[key]['sha256']
for sid,start in cfg['approved_highlight_start_seconds'].items():
 row=next(v for v in m['records'] if v['id']==sid);action=next(v for v in packet['actions'] if v['key'].endswith('-'+sid));assert row['cover_excerpt_start_seconds']==start==action['cover_start_seconds']
missing={v['key'].rsplit('-',1)[-1] for v in packet['actions'] if v['source_proof']['old_original_frames'].get('available') is False};assert missing==set(cfg['missing_old_frames_ids']) and len(missing)==5
assert sum(v['frames'] for v in m['records'])==2273
ledger=read(E/'lighting-cover-registry-update.json');assert ledger['result']=='PASS' and ledger['row_count_unchanged']==162 and ledger['nonlisted_rows_unchanged'] and {v['key'] for v in ledger['changes']}==set(cfg['lighting_cover_registry_keys'])
registry_path=A/'LW后半154_当前封面清单_20261120.json';reg=read(registry_path);prior=read(ledger['source_registry']);old={v['key']:v for v in prior['rows']};current={v['key']:v for v in reg['rows']};assert set(current)==set(old) and {k for k in current if current[k]!=old[k]}==set(cfg['lighting_cover_registry_keys'])
assert reg['last_site_receipt_sha256']==sha(dest) and read(Path(reg['coverage_receipt']))['current_cover_registry_sha256']==sha(registry_path)
assert read(E/'binary-backing-audit.json')['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0
assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==2
run(S/'render_reviewed_media_contacts.py','--evidence-dir',E)
finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed'];(E/'fresh-finish.json').write_text(json.dumps(finish,ensure_ascii=False,indent=2),encoding='utf-8')
method=E/'方法与接管.md';assert not method.exists()
method.write_text('''# LW修复第三10高光：接管要点

11-20 16:23精确批准16119/16046/16085/16092/16133/16163/16170/16171/16177/16179。仅第三10_高光冻结版获本批接入，不接受普通第三10草稿；源ee92f07e…与独立producer批准副本逐40媒体SHA绑定。16163/16170/16179封面取段分别从原区间8.6666667/8.0833333/4.0833333秒起，6秒原速高光，原全区间GIF/MP4留详情。16092原小主体标签保留，其他原标签和ID/配置/资源根不变，旧媒体在历史留档不删除。新增A/B/C/D均0，累计资源GIF A483/B14/C0/D12、静图63，SS161/314及LW特效12/12不变。

工具生成的派送摘要曾把中文批次标签写为“第二10”，但16:23、精确10ID、scope third10 highlight、源ee92…和producer批准均正确。[标签勘误](inputs/派送摘要批次标签勘误.md)保留更正，冻结摘要不覆盖，不影响已绑版本；不要把模板摘要当成用户逐字原文。

## 来源与可复用边界

本10款最小input保原字段，按原package/revision和固定APK97ef21d289cdeabc39241d9a0ae892f0cfb5f3bebadb4ec8c1f85102ce4c7b3e、冻结sample_stage绑定原根/原请求与闭包，不给input补写color_approval字段。14:04仅方法批准，当前新版本媒体准入取16:23精确派单和producer冻结批准，不能凭ID继承旧版资格。

前5款旧PNG ZIP不可用，沿用第二10已验方法：旧保留MP4实际12fps/帧数、旧冻结批准manifest、旧封面SHA、原请求与diagnostic_probe；不称重核旧ZIP或旧cycle done。后5款旧ZIP仍在，实际读取SHA及probe/done。新ZIP/当前request/probe/done与APK所有条目都读取核验，共2273新原帧，新旧根bundle/依赖SHA及获批同帧时序一致。原Shader/材质/贴图不改，原报告和旗标不改写，非原客户端实拍。

后半封面清单旧名154但当前实际162行，本批5个key属于此表：16163/16170/16171/16177/16179。通用close在批验通过后校对冻结旧表SHA、旧封面SHA/不变root，按新批准媒体更新这5行；其余157行逐字典比较保持，表不扩行、不改初始154历史总回执。当前cover_replacement_source记录approved_v28_full_media_replacement_v1，新GIF/全GIF/MP4 SHA及source_evidence；此前封面修订来源保留到previous_cover_replacement_source。原overlay内既有cover_replacement_proof作为旧历史保留，当前媒体以original_world_proof.lighting_media_replacement.new_cover/new_full/new_video校对。

lighting-cover-registry-update.json记精确差集、源快照SHA和零新增；当前表last_site_receipt_sha256及coverage.current_cover_registry_sha256随本批正式回执更新。不要跳过整表校对，也不要用只支持154行/纯封面替换的旧audit_lw_cover_revision硬套全媒体替换。cfg.lighting_cover_registry_keys及lighting_cover_registry_before是边界，未指定批仍要求所有既有封面不变。

链路：本目录approved_scope/keys/inputs → attachment预检212项/apply一次 → build/local → publish/online/verified-scope/performance/共享回归 → GUI finish/complete → 线上回执和5行清单同步。基线后第2批，下次第3批或既定2小时截止先到全站回归；无后台调度。所有新媒体/元数据/TEMP在D，E保护19528文件只读，本窗设备/渲染/删除/移动0。

接触表原GIF首帧+中帧位于审查接触表/20261120/LW发黑修复第三10高光/lighting_replacement_首中帧.png，原名字体正确；GUI证据为本地/线上复制、原来源凭据下载、新视频与历史、390px、登录正反。媒体和来源完整版本见父目录交付与接管及线上回执。
''',encoding='utf-8')
marker='<!-- lw-light-fix3-highlight-method -->';doc=A/'LW发黑修复第三10高光_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');assert marker not in text;text+='\n'+marker+'\n**本批为同ID媒体替换10，新增0。** [三款高光、前5款旧缓存证据与后半清单5行同步](网页验收_LW发黑修复第三10高光_20261120/方法与接管.md) · [封面清单差集机器证明](网页验收_LW发黑修复第三10高光_20261120/lighting-cover-registry-update.json)。\n';doc.write_text(text,encoding='utf-8')
storage=Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md')
with storage.open('a',encoding='utf-8') as f:f.write('\n- LW修复第三10高光：精确全媒体替换，后半当前清单162行只改5行、历史来源保留，通用close同步覆盖链与receipt SHA。见[接管](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_LW发黑修复第三10高光_20261120/方法与接管.md)。旧154行专用cover-only审计不能直接用于此类。\n')
audit=read(E/'binary-backing-audit.json');free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'16:23 LW修复第三10高光已替换上线，精确16119/16046/16085/16092/16133/16163/16170/16171/16177/16179。16163/16170/16179按8.6667/8.0833/4.0833秒高光6s；16092小主体保留，ID/配置/资源根/旧媒体历史不改不删。新增A/B/C/D=0，累计GIF A483/B14/C0/D12+静图63，SS161/314及LW特效12/12不变。local+online复制/来源/全媒体SHA/新视频/历史/390px/登录/严格性能/默认合格/共享回归及GUI{r["gui_views"]}finish-complete/fresh finish全PASS。后半清单162行只更新本批5行、其他157行实比不变，receipt/coverage SHA同步，旧基准不改。源manifest ee92…及producer批准40媒体SHA一致，前5旧PNG不可用边界明记、后5旧ZIP实核、2273新原帧。回执{dest}；接触表审查接触表/20261120/LW发黑修复第三10高光/lighting_replacement_首中帧.png。新{audit["new_binary_count"]}媒体/{audit["new_binary_bytes"]}B均D，{audit["legacy_binary_count"]}旧URL保留；E保护19528文件0写入，设备/渲染/删除/移动0。待接0；基线后第2批，下一批或{policy["next_full_web_regression_due_at"]}先到全站；C/D/E余GiB={free}。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg))
print(json.dumps({'result':'FINAL_PASS','replaced':10,'new_A_B_C_D':[0,0,0,0],'registry_changed_rows':5,'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))

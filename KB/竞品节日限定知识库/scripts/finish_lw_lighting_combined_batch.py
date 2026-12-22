"""Check a completed combined LW release and record reusable handoff/report evidence."""
import argparse,json,shutil,subprocess,sys
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';S=R/'scripts';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def run(p,*args):
 v=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert v.returncode==0,v.stdout+v.stderr;return v.stdout

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);args=ap.parse_args();e=args.evidence_dir;cfg=read(e/'batch.json');plan=read(e/'source-plan.json');scope=read(e/'approved_scope.json');packet=read(e/'attachment.json');dest=A/(cfg['title']+'_线上交付_20261120.json');r=read(dest)
 assert r['result']=='PASS' and r['replacement_count']==len(cfg['ids']) and r['new_A_B_C_D']==[0,0,0,0] and r['gui']['finish']['passed'] and r['gui']['complete']['passed']
 assert sha(C/'demo/index.html')==r['page_sha256'] and set(r['keys'])==set(scope['approved_keys'])==set(packet['replacement_keys'])
 assert r['resource_gif_appearance_totals_4']==dict(city=cfg['expected_A'],march_skin=14,march_fx=0,city_fx=12)
 total_frames=0
 for n,source in enumerate(scope['sources']):
  assert sha(source['original_path'])==sha(source['path'])==source['sha256'];m=read(source['path']);pdref=scope['supplements']['producer_approved_'+str(n)+'.json'];assert sha(pdref['path'])==pdref['sha256'];pd=read(pdref['path']);assert pd['source_review_manifest_sha256']==source['sha256']
  for row in [v for v in m['records'] if v['id'] in source['ids']]:
   approved=next(v for v in pd['records'] if v['id']==row['id']);total_frames+=row.get('frames',0)
   for field in (['cover','detail','mp4'] if cfg.get('lw_replacement_policy_2127') else ['cover','detail','mp4','original_frames']):assert approved[field]['sha256']==row[field]['sha256']
 assert len(scope['sources'])==cfg['combined_source_batches']==read(e/'combined-release-plan.json')['source_batch_count']
 before=read(e/'overlay_before.json');after=read(C/'native_appearance_overlays.json');assert {k for k in set(before)|set(after) if before.get(k)!=after.get(k)}==set(r['keys'])
 fixed_before={k for k,v in before.items() if k.startswith('last_war-skin-') and v.get('original_world_proof',{}).get('lighting_media_replacement')};fixed_after={k for k,v in after.items() if k.startswith('last_war-skin-') and v.get('original_world_proof',{}).get('lighting_media_replacement')};assert fixed_after==fixed_before|set(r['keys'])
 missing=[]
 for action in packet['actions']:
  p=action['source_proof'];assert not p['source_flags_modified'];assert after[action['key']]['preview_image']['sha256']==action['cover']['sha256']
  if cfg.get('lw_replacement_policy_2127'):
   from lw_approved_media_replacement import POLICY_ID
   assert p['replacement_admission_policy_id']==POLICY_ID and not p['old_frame_archive_required'] and not p['old_frame_archive_rehashed']
   assert p['old_cover_sha256_matched']==action['prior_cover']['sha256']
   if p['old_original_frames']['available'] is False:
    assert p['old_original_frames']['status']=='旧原帧已按授权清理';missing.append(action['key'].rsplit('-',1)[-1])
   continue
  assert p['source_bundles_identical_to_prior']
  if p['old_original_frames'].get('available') is False:
   missing.append(action['key'].rsplit('-',1)[-1]);f=p['unavailable_old_png_evidence'];assert f['old_png_rehashed'] is False
   if f.get('old_diagnostic_probe'):assert read(f['old_diagnostic_probe']['path'])['diagnosticOnly'] and f['old_cycle_probe_rehashed'] is False
   else:assert f['retained_files_rehashed'] and not f['probe_read_from_original_zip']
 assert set(missing)==set(cfg['missing_old_frames_ids']) and set(r['quality_warning_ids'])==set(cfg['quality_warning_ids'])
 regpath=A/'LW后半154_当前封面清单_20261120.json';reg=read(regpath);old={v['key']:v for v in read(cfg['lighting_cover_registry_before'])['rows']};current={v['key']:v for v in reg['rows']};changed={k for k in old if old[k]!=current[k]};assert set(old)==set(current) and changed==set(cfg['lighting_cover_registry_keys'])
 if changed:
  update=read(e/'lighting-cover-registry-update.json');assert update['result']=='PASS' and update['nonlisted_rows_unchanged'] and len(update['changes'])==len(changed)
 assert reg['last_site_receipt_sha256']==sha(dest) and read(reg['coverage_receipt'])['current_cover_registry_sha256']==sha(regpath)
 policy=read(A/'网页接库_批验收节奏_20261119.json');counter=0 if cfg['full_regression'] else cfg['expected_batches_since_full'];assert policy['published_batches_since_full_regression']==counter
 if cfg['full_regression']:assert read(e/'sequential-regression.json')['result']=='PASS'
 else:assert read(e/'shared-regression/online-verification.json')['result']=='PASS'
 assert policy['sprint']['AWM_jobs_per_window_max']==1 and not policy['sprint']['AWM_encode_allowed']
 audit=read(e/'binary-backing-audit.json');assert audit['legacy_binary_urls_preserved'] and read(e/'E-freeze-integrity.json')['E_new_writes']==0 and read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
 matrix=read(A/'核心四类_进度矩阵_20261120.json')['matrix'];ss=next(v for v in matrix if v['game']=='State of Survival' and v['category']=='city');static_count=sum(v['verified_static_appearances'] for v in matrix)
 run(S/'render_reviewed_media_contacts.py','--evidence-dir',e)
 integrity=e/'combined-publication-integrity.json';assert not integrity.exists();write(integrity,dict(result='PASS',receipt=str(dest),receipt_sha256=sha(dest),source_approved_batches=len(scope['sources']),actual_publications=1,replacements=len(r['keys']),new_A_B_C_D=[0,0,0,0],current_V28_repaired_unique_ids=len(fixed_after),newly_repaired_unique_ids=len(fixed_after-fixed_before),original_frame_count=total_frames,missing_old_PNG_archive_ids=missing,old_PNG_rehash_claimed_for_missing=False,registry_changed_keys=sorted(changed),registry_unchanged_rows=len(current)-len(changed),regression_counter_after=counter,SS=dict(verified=ss['verified_appearances'],total=ss['source_configurations']),page_sha256=r['page_sha256']))
 if cfg.get('lw_replacement_policy_2127'):
  detail=read(integrity);detail.update(old_PNG_archives_rehashed_this_batch=False,old_new_component_timing_compared_this_batch=False,original_frame_count_scope='source manifest declaration only; PNG ZIP not required or read',replacement_policy_id=cfg['lw_replacement_policy_2127']['id']);write(integrity,detail)
 method=e/'方法与接管.md';assert not method.exists();source_lines='\n'.join('- '+v['original_path']+'；SHA '+v['sha256'] for v in scope['sources']);resolution=plan.get('version_resolution',{})
 method.write_text(f'''# {cfg['title']}：合批接管

精确{len(r['keys'])}个ID合成一次实际发布，来源报审包{len(scope['sources'])}个。ID/配置/原标签、原根和依赖、Shader/材质/贴图及历史媒体保持，新增A/B/C/D均0。现网V28同ID修复共{len(fixed_after)}个不同ID，本批新完成{len(fixed_after-fixed_before)}个；不把媒体替换当新增外观。偏小标签保留：{','.join(cfg['quality_warning_ids']) or '本批无'}。

## 冻结来源与版本

{source_lines}

每份原manifest及独立producer批准均冻结，逐款4媒体SHA对应，原ready/qualified/leader历史旗标不改。原stage逐份保存；combined_native_stage只做精确ID行并集，保留原行及原stage SHA。版本取舍：{json.dumps(resolution,ensure_ascii=False)}。普通参考稿不是 active source，不替代正式高光批准；未批或已上线版本不为凑批加入。

共{total_frames}新原帧。旧PNG缺档{len(missing)}款：{','.join(missing)}。只有这些缺档项标old_png_rehashed=false，按原接受manifest、原请求/全依赖SHA、实际旧MP4的12fps/帧数和已留存诊断或完整probe/done核证；仅诊断不声称完整周期，独立保留文件不冒称从旧ZIP读取。其余已存在或已恢复的原帧ZIP均实际读取并核SHA；恢复原帧的新ZIP容器不冒称与已退休旧ZIP的容器字节相同。原V28冻结APK、原机位/时序和新capture done/probe保持，封面≤6秒/3MiB，全区间GIF/原帧MP4进详情，非原客户端实拍。

后半当前清单{len(current)}行，本批只更新其交集{len(changed)}行，其余{len(current)-len(changed)}行保持；旧来源保历史，当前receipt/coverage SHA同步。overlay差集严格等于本批{len(r['keys'])}key。

## 一轮发布与复用

`prepare_lw_lighting_combined_batch.py --config 本目录/source-plan.json`校验多份source/producer/stage，冻结精确scope/keys、原媒体before与清单before，登记一个合批。`attach_lw_reviewed_media_batch.py --evidence-dir 本目录`预检全部来源后，build_reviewed_gallery_batch只apply一次并构建一次；run_ss_gallery_acceptance或到期全站accept_reviewed_gallery_batch只发布一次，批内复制/来源下载/实际媒体SHA/新视频/历史/390px/登录/严格性能/默认合格/共享回归和GUI finish+complete全过。源包数不增加网页发布计数，本次计数为{counter}；下一第3次实际合并发布或{policy['next_full_web_regression_due_at']}先到回归。

本批已收齐不足30尾批一次收口，已按推荐执行，可调。新批用新的title/marker/archive，不重跑本批apply或重复上传。当前模板针对首轮V28修复；若同ID另有新V28修订，先核历史媒体ID唯一性，不将旧版SHA资格泛给新版。

SS仍{ss['verified_appearances']}/{ss['source_configurations']}；资源GIF A{r['resource_gif_appearance_totals_4']['city']}/B14/C0/D12、主城静图{static_count}不变。新媒体/JSON/TEMP实际D，E保护目录只读，设备/渲染/删除/移动/AWM提交0。旧方法样本3款不自动算新版替换；本批批准不扩大给其他ID。实际合批机器证据见combined-publication-integrity.json。
''',encoding='utf-8')
 if cfg.get('lw_replacement_policy_2127'):
  method.write_text(f'''# {cfg['title']}：21:27口径接管

本批同ID替换{len(r['keys'])}款，一次发布；新增A/B/C/D均0，累计LW修复{len(fixed_after)}不同ID。只对收到的精确ID及冻结manifest/producer批准版本接库，不凭ID继承新版。

{source_lines}

依据11-20 21:27裁定，新封面/完整GIF/MP4与manifest SHA绑定，旧封面SHA匹配当前已批版本；旧媒体、原标签、原源及历史旗标保持。旧帧ZIP不必要，不追、不重渲；缺档{len(missing)}款标「旧原帧已按授权清理」。本轮未读取旧ZIP，不宣称旧新逐帧、组件、时钟或依赖等价；旧proof只作为原批准版本的历史凭据。新媒体实际SHA、播放/下载/copy、390px、登录、性能、所需回归与GUI均通过，完整交付见{dest.name}。

后续使用prepare_lw_lighting_combined_batch.py（默认21:27准入）→attach_lw_reviewed_media_batch.py预检→apply/build一次→批验与发布一次。lw_approved_media_replacement.py只消费新manifest/媒体和当前旧封面，不要求旧stage/宿主/APK/恢复报告。历史逐帧核证支路仅供旧案复核，不作为后续替换前置。

源manifest内原帧声明数{total_frames}仅抄录，不代表本轮重核PNG。后半清单只改{len(changed)}行，其余保持；SS{ss['verified_appearances']}/{ss['source_configurations']}、GIF A{cfg['expected_A']}/B14/C0/D12、静图{static_count}，待接0。发布计数{counter}，下次第3批或{policy['next_full_web_regression_due_at']}先到回归。新证据/媒体D，E只读；不重复本批apply或上传。
''',encoding='utf-8')
 doc=A/(cfg['title']+'_交付与接管_20261120.md');text=doc.read_text(encoding='utf-8');marker='<!-- '+cfg['marker']+'-method -->';assert marker not in text;doc.write_text(text+'\n'+marker+'\n**合批一次发布，非按源包重复发布。** [版本、缺档核证与工具复用]('+e.name+'/方法与接管.md) · [一次合批机器证据]('+e.name+'/combined-publication-integrity.json)。\n',encoding='utf-8')
 with Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md').open('a',encoding='utf-8') as f:f.write('\n- '+cfg['title']+'：多来源合一轮，源包不计发布次数；[复用与恢复]('+str(method)+')。\n')
 free={d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in 'CDE'}
 msg=f'{cfg["authority_label"]}已合批上线：本次新增0/媒体替换{len(r["keys"])}，{len(scope["sources"])}源包共一次预检/构建/发布/增量copy+GUI；当前V28修复{len(fixed_after)}不同ID，SS{ss["verified_appearances"]}/{ss["source_configurations"]}，GIF A{cfg["expected_A"]}/B14/C0/D12+静图{static_count}。原ID/标签/旧媒体历史保持，原源及旗标不改；偏小保留{cfg["quality_warning_ids"]}；版本取舍{resolution}。producer{4*len(r["keys"])}媒体SHA绑定，{total_frames}新原帧；旧ZIP实读{len(r["keys"])-len(missing)}款，缺档{len(missing)}款才标未重核。local/online复制/来源/媒体/播放/历史/390px/登录/性能/默认合格/所需回归与GUI{r["gui_views"]}finish-complete PASS。回执{dest}；合批机器证据{integrity}；接触表{r["contact_sheet"]}。后半清单仅改{len(changed)}行/{len(current)}，其他保持。新{audit["new_binary_count"]}媒体/{audit["new_binary_bytes"]}B均D，{audit["legacy_binary_count"]}旧URL保持；E0写入，设备/渲染/删除/移动/AWM本小时提交0。待接0，发布计数{counter}，下次第3次实际合并发布或{policy["next_full_web_regression_due_at"]}先到；C/D/E余GiB={free}。'
 if cfg.get('lw_replacement_policy_2127'):
  msg=f'{cfg["authority_label"]}按21:27口径上线：同ID媒体替换{len(r["keys"])}，新增0，一次发布；LW累计{len(fixed_after)}不同ID，SS{ss["verified_appearances"]}/{ss["source_configurations"]}，GIF A{cfg["expected_A"]}/B14/C0/D12。新manifest/封面/GIF/MP4 SHA与旧封面SHA绑定；旧ZIP不必要，缺档{len(missing)}款标授权清理，不追找/重渲，不宣称旧新逐帧或组件时钟等价。旧媒体/标签保持，local+online+GUI通过。回执{dest}；方法{method}。待接0，发布计数{counter}，C/D/E余GiB={free}。'
 print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg));print(json.dumps(dict(result='FINAL_PASS',replaced=len(r['keys']),new_A_B_C_D=[0,0,0,0],source_batches=len(scope['sources']),actual_publications=1,LW_repaired_unique=len(fixed_after),SS=ss['verified_appearances'],gui_views=r['gui_views'],page_sha256=r['page_sha256'],free_GiB=free),ensure_ascii=False))
if __name__=='__main__':main()

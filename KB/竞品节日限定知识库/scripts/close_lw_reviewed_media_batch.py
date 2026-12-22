"""Close a mixed replacement/D-admission batch with explicit four-category counts."""
import argparse,json,shutil,subprocess,sys
from datetime import datetime,timedelta
from pathlib import Path
from gallery_external_media import sha
from core_appearance_scope import progress
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';S=R/'scripts';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');SID='01a1ef08-691e-78f2-a20e-5c4421016f27'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def run(path,*args):
 r=subprocess.run([sys.executable,'-X','utf8',str(path),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;return r.stdout
def prepend(p,marker,note):
 text=p.read_text(encoding='utf-8-sig');assert '<!-- '+marker+' -->' not in text;first,rest=text.split('\n',1);p.write_text(first+'\n\n<!-- '+marker+' -->\n'+note+'\n<!-- /'+marker+' -->\n'+rest,encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);args=ap.parse_args();e=args.evidence_dir;cfg=read(e/'batch.json');packet=read(e/'attachment.json');scope=read(e/'approved_scope.json');keys=set(scope['approved_keys']);assert packet['applied'] and keys==set(packet['keys']) and len(keys)==20
 before=read(e/'overlay_before.json');after=read(C/'native_appearance_overlays.json');assert {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}==keys
 assert len(packet['replacement_keys'])==10 and packet['new_A_B_C_D']==[0,0,0,10]
 for key in packet['replacement_keys']:
  old=before[key];new=after[key];assert old['native_resource_key']==new['native_resource_key']
  for field in ['native_display_prior_cover','source_level','dynamic_review']:assert old.get(field)==new.get(field)
  for field in old['preview_image']:
   if field not in ['path','sha256','width','height','frames']:assert old['preview_image'][field]==new['preview_image'][field]
  assert all(any(v['sha256']==prior['sha256'] and v['path']==prior['path'] for v in new['additional_preview_media']) for prior in old['additional_preview_media'])
  assert any(v['sha256']==old['preview_image']['sha256'] and '历史留档' in v['label'] for v in new['additional_preview_media'])
 assert sha(A/'核心三类_has_dynamic_缓存扫描_20261119.json')==sha(e/'dynamic_audit_before.json'),'Existing core scans are not rewritten by this media-only batch'
 matrix=progress(read(A/'八款游戏皮肤索引.json')['records']);totals={c:sum(v['resource_gif_appearances'] for v in matrix if v['category']==c) for c in ['city','march_skin','march_fx','city_fx']};assert totals==dict(city=473,march_skin=14,march_fx=0,city_fx=10)
 before_matrix=read(e/'before-matrix.json')['matrix'];assert sum(v['resource_gif_appearances'] for v in before_matrix if v['category']=='city_fx')==0
 assert [v for v in matrix if v['category']!='city_fx']==[v for v in before_matrix if v['category']!='city_fx']
 full=read(e/'sequential-regression.json');assert full['result']=='PASS'
 proofs=[e/'performance-local/verification.json',e/'verified-scope-local/verification.json',e/'verified-scope-online/verification.json']
 for name in cfg['extra_acceptance_proofs']:
  p=e/name
  if p not in proofs:proofs.append(p)
 for p in proofs:assert read(p)['result']=='PASS'
 assert read(e/'verified-scope-online/verification.json')['online'] is True
 performance=read(e/'performance-online/verification.json');assert performance['result']=='PASS' and len(performance['performance'])==2
 assert all(v.get('cold_first_screen_seconds_raw',v['cold_first_screen_seconds'])<2 and v['main_resource_body_bytes']<8_000_000 for v in performance['performance'])
 backing=read(e/'binary-backing-audit.json');assert backing['result']=='PASS' and backing['new_binary_on_E']==backing['new_binary_on_C']==0 and backing['legacy_binary_urls_preserved']
 frozen=read(e/'E-freeze-integrity.json');assert frozen['result']=='PASS' and frozen['E_new_writes']==0
 dest=A/(cfg['title']+'_线上交付_20261120.json');doc=A/(cfg['title']+'_交付与接管_20261120.md');collect=['--evidence-dir',e,'--receipt',dest,'--include-full']
 for p in proofs:collect+=['--extra-proof',p]
 run(S/'collect_lw_partition_acceptance.py',*collect)
 tool=Path('C:/ADHD_agent/KB/方法论/tools/gui_sop.py');finish=json.loads(run(tool,'check','--manifest',e/'gui-evidence.json','--phase','finish'));assert finish['passed'];complete=json.loads(run(tool,'complete','--session-id',SID));assert complete['passed'];write(e/'gui-close.json',dict(finish=finish,complete=complete))
 run(S/'finalize_lw_partition.py','--receipt',dest);run(S/'core_appearance_scope.py')
 q=read(A/'网页接库_待接队列_20261119.json');assert q['approved_pending_keys']==0
 policy_path=A/'网页接库_批验收节奏_20261119.json';policy=read(policy_path);assert policy['published_batches_since_full_regression']==3
 now=datetime.now().astimezone();r=read(dest);r.update(gui=dict(finish=finish,complete=complete),operation='LW发黑媒体替换10＋D主城特效新增10',new_A_B_C_D=[0,0,0,10],replacement_keys=packet['replacement_keys'],replacement_count=10,resource_gif_appearance_totals={k:v for k,v in totals.items() if k!='city_fx'},resource_gif_appearance_totals_4=totals,verified_static_configurations=sum(v['verified_static_configurations'] for v in matrix),verified_static_appearances=sum(v['verified_static_appearances'] for v in matrix),quality_warning_ids=scope['quality_warning_ids'],approved_scope=str(e/'approved_scope.json'),approved_scope_sha256=sha(e/'approved_scope.json'),source_SHA=packet['source_SHA'],new_media_storage_drive='D',old_media_retained_as_history=True,old_media_deleted=0,nonlisted_keys_unmodified=True,root_device_leases=0,root_renders=0,free_GiB={x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in 'CDE'},accepted_appearance_totals=read(e/'verified-scope-online/verification.json')['accepted_appearance_totals'],binary_backing_audit={'path':str(e/'binary-backing-audit.json'),'sha256':sha(e/'binary-backing-audit.json')},E_readonly_integrity={'path':str(e/'E-freeze-integrity.json'),'sha256':sha(e/'E-freeze-integrity.json')},full_regression=True,contacts=list(map(str,(e/'contacts').glob('*.png'))));write(dest,r)
 policy.update(last_full_web_regression_at=now.isoformat(),last_full_web_regression_page_sha256=r['page_sha256'],full_web_regression_proofs=[v['path'] for v in r['proofs']],published_batches_since_full_regression=0,next_full_web_regression_due_at=(now+timedelta(hours=2)).isoformat());write(policy_path,policy)
 run(S/'record_skin_demo_deployment.py','--receipt',e/'index-upload-response.json','--change',cfg['authority_label'],'--proof',e/'online/verification.json','--proof',e/'performance-online/verification.json','--proof',e/'full-delta-online/online-verification.json')
 registry_path=A/'LW后半154_当前封面清单_20261120.json';reg=read(registry_path);current={v['key']:v for v in read(A/'八款游戏皮肤索引.json')['records']};assert all(current[v['key']]['preview_image']['sha256']==v['cover_sha256'] for v in reg['rows'])
 reg.update(current_page_sha256=r['page_sha256'],current_page_bytes=(C/'demo/index.html').stat().st_size,resource_gif_appearance_totals=r['resource_gif_appearance_totals'],last_site_receipt=str(dest),last_site_receipt_sha256=sha(dest),last_site_update_at=now.isoformat());write(registry_path,reg)
 if reg.get('coverage_receipt'):
  p=Path(reg['coverage_receipt']);cov=read(p);cov.update(page_sha256=r['page_sha256'],resource_gif_appearance_totals=r['resource_gif_appearance_totals'],last_site_receipt=str(dest),last_site_receipt_sha256=sha(dest),current_cover_registry_sha256=sha(registry_path),last_site_update_at=now.isoformat());write(p,cov)
 metrics=r['performance'];note=f'**当前执行状态（{now:%m-%d %H:%M}）：** LW同ID发黑修复10已替换封面/全GIF/MP4，旧媒体保原URL转详情历史留档，10008/16019既有偏小标签保留；独立D主城特效新增10已上线，默认只看已验收下D从0变10。新增A/B/C/D=0/0/0/10，资源GIF累计A473/B14/C0/D10，A静图63另计。精确批准20key以外不改；40005/40013不在本批范围。增量、390px、登录正反、严格性能、默认合格筛选与到期全站回归均PASS，GUI{r["gui_views"]}状态finish/complete通过。已批待接0，DW4候选仍待审。[交付与接管]({doc.name}) · [回执]({dest.name})。'
 doc.write_text(f'''# LW发黑修复10与D主城特效10：交付与接管

{note}

替换ID：{', '.join(cfg['replacement_ids'])}。新增D：40001,40002,40003,40004,40006,40007,40009,40010,40011,40012。批准绑定冻结manifest及媒体SHA，原source ready/qualified/leader字段均不改；未按ID继承其他版本。16100只替换原帧档案路径，补取SHA与冻结源一致，网页不挂AWM路径。

替换媒体继续使用原表ID/名称/配置/标签；旧GIF和MP4保留原文件及URL，在详情标“历史留档”。10008/16019偏小标签保留。新V28版本保原资源、Shader、材质、贴图、机位及帧时序；角色受光修复不计新增A。

D为原特效＋默认世界城体ModelGo/Normal组合预览，非原客户端装备/购买实拍。固定45度/FOV10；封面为≤6秒、≤3MiB已批高光，完整源区间MP4和原帧归档保留，不宣称随机粒子严格回相。原SceneLODEffect仅按本批源请求LOD0重放证据接受，未知脚本不泛放。

页面{(C/'demo/index.html').stat().st_size/1e6:.2f}MB，线上冷首屏桌面{metrics[0]['cold_first_screen_seconds']}s、390px {metrics[1]['cold_first_screen_seconds']}s。均为隔离Chromium与登录/剪贴板stub；不涉及真实账号。新增媒体、JSON和浏览器TEMP均D；E受保护归档与元数据目录新增/更改/删除0，本窗设备/渲染/删除0。

恢复入口：本目录同名网页验收目录的batch.json、approved_scope.json、attachment.json和gui-evidence.json。attach_lw_reviewed_media_batch先预检再apply一次；run_lw_configured_batch_steps构建/局部；到期用full-local-all与run_lw_partition_final_regression的本批subset verifier；新卷另跑本地/线上gate；close_lw_reviewed_media_batch统一计数和收口。全站回归时钟已重置，下次第3批或{policy['next_full_web_regression_due_at']}先到。
''',encoding='utf-8')
 for p in [A/'原资源动态还原_接管.md',R/'README.md',R/'进度.md']:prepend(p,cfg['marker'],note if p.parent==A else note.replace(']('+doc.name,'](美术资产/'+doc.name).replace(']('+dest.name,'](美术资产/'+dest.name))
 dnote='**D已验动态成品更新（'+now.strftime('%m-%d %H:%M')+'）：** LW10/12、LA0/6（另有6款实拍参考）、Top Force0/3、WOS0/12来源记录；后者包含未绑定原表/公开参考，不冒称12个不同外观。默认合格D10，来源缺口23条；无特效默认项另排除。其他游戏D未取到不等于没有。['+doc.stem+']('+doc.name+')。'
 prepend(A/'D主城特效_核查与补齐清单_20261120.md',cfg['marker'],dnote)
 print(json.dumps({'result':'PASS','replaced':10,'new_A_B_C_D':[0,0,0,10],'GIF_totals':totals,'gui_views':r['gui_views'],'receipt':str(dest),'free_GiB':r['free_GiB']},ensure_ascii=False))
if __name__=='__main__':main()

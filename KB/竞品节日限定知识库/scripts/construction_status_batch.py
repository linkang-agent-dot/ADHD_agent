"""Inspect/build/close metadata-only construction status with no media admission."""
import argparse,json,os,re,shutil,subprocess,sys
from datetime import datetime,timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright
from verified_gallery_filter import R,A,S,C,T,SOURCE,read,write
from gallery_external_media import sha
from gallery_test_support import gallery_url,wait_gallery_ready
from construction_status_reviews import attach_payload,REGISTRY
from close_lw_configured_batch import prepend
from verify_external_gallery import assert_performance_rows
SID='01a1ef08-691e-78f2-a20e-5c4421016f27'
def run(script,*args):
 r=subprocess.run([sys.executable,'-X','utf8',str(script),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;return r.stdout
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--phase',choices=['inspect','build','close'],required=True);a=ap.parse_args();e=a.evidence_dir;os.environ['TEMP']=os.environ['TMP']=str(e.resolve()/'browser-temp')
 if a.phase=='inspect':
  run(S/'verified_gallery_filter.py','--evidence-dir',e,'--phase','inspect');inspection=read(e/'inspection.json');inspection['targets']+=list(map(str,[S/'construction_status_reviews.py',S/'construction_status_batch.py',S/'verify_construction_status.py',S/'build_resource_hub.py',REGISTRY,e/'interface-batch.json',e/'inputs/mapping.json']))
  with sync_playwright() as pw:
   b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport=dict(width=1440,height=1080));ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();p.goto(gallery_url(T,verified=True)+'&game=State%20of%20Survival&core=city');wait_gallery_ready(p)
   for sel in ['#construction-section','#construction-groups','.construction-card']:
    inspection['nodes'].append(dict(path=sel,parent_chain=['html','body','main','#construction-section',sel],layout_owner='Existing responsive construction grid and text-only group card',layout=p.locator(sel).first.evaluate('(n)=>({tag:n.tagName,parent:n.parentElement.tagName,width:n.getBoundingClientRect().width,display:getComputedStyle(n).display,columns:getComputedStyle(n).gridTemplateColumns,overflow:getComputedStyle(n).overflow})'),binding_review='Read ten explicit suspended rows; no images, admission flags or count changes. Five approved source IDs excluded.'))
   p.locator('#construction-section').scroll_into_view_if_needed();p.screenshot(path=str(e/'before-SS-construction.png'));b.close()
  inspection['targets']=list(dict.fromkeys(inspection['targets']));write(e/'inspection.json',inspection)
  before=read(e/'before.json');before['queue']=read(A/'网页接库_待接队列_20261119.json');before['policy']=read(A/'网页接库_批验收节奏_20261119.json');write(e/'before.json',before)
 elif a.phase=='build':
  if read(e/'interface-batch.json').get('source_note_keys'):
   from source_notes_metadata_batch import build
   build(e);print('PASS: derived source notes rebuilt; no media admission');return
  raw=re.search(r'id="resource-data">(.*?)</script>',SOURCE.read_text(encoding='utf-8'),re.S).group(1);payload=json.loads(raw);original=json.loads(raw);attach_payload(payload);assert {k:v for k,v in payload.items() if k!='construction_records'}=={k:v for k,v in original.items() if k!='construction_records'}
  if original.get('construction_records'):assert payload['construction_records'][:len(original['construction_records'])]==original['construction_records']
  encoded=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026');text=(S/'appearance_gallery.html.template').read_text(encoding='utf-8').replace('__RESOURCE_DATA__',encoded).replace('__EMBEDDED_IMAGES__','').replace('__KB_URL__','https://gamelab.tap4fun.com');SOURCE.write_text(text,encoding='utf-8',newline='');(e/'build.log').write_text(run(S/'prepare_skin_demo.py'),encoding='utf-8')
  assert all(sha(p)==h for p,h in read(e/'before.json')['immutable_files'].items());write(e/'build.json',dict(result='PASS',media_and_catalog_unchanged=True,page_sha256=sha(T),page_bytes=T.stat().st_size,construction_count=len(payload['construction_records'])))
 else:
  before=read(e/'before.json')
  if read(e/'interface-batch.json').get('source_note_keys'):
   from source_notes_metadata_batch import protect
   protect(e)
  else:assert all(sha(p)==h for p,h in before['immutable_files'].items())
  q=read(A/'网页接库_待接队列_20261119.json');assert q==before['queue'],'Pending asset admissions must remain intact'
  cfg=read(e/'interface-batch.json');full=cfg.get('full_regression',False)
  paths=['local/verification.json','online/verification.json','performance-local/verification.json','performance-online/verification.json']+(['full-native-local/verification.json','full-native-online/online-verification.json','full-abc-local/verification.json','full-abc-online/online-verification.json','full-delta-local/verification.json','full-delta-online/online-verification.json'] if full else ['shared-local/verification.json','shared-online/online-verification.json']);files=[e/v for v in paths];shared=e/('full-delta-online/online-verification.json' if full else 'shared-online/online-verification.json');targets={p:sha(p) for p in read(e/'inspection.json')['targets']};runtime={}
  for p in files:
   proof=read(p);assert proof['result']=='PASS'
   for v in proof['views']:
    assert all(v['tested_targets'].get(k)==h for k,h in targets.items());runtime[v['view']]={**v,'receipt':str(p)}
   perf=read(e/'performance-online/verification.json')['performance'];assert_performance_rows(perf)
  g=read(e/'gui-evidence.json');g.update(targets=targets,runtime=list(runtime.values()),build=dict(status='not_applicable',reason='Current static HTML/JavaScript exercised in Chromium; source asset bytes unchanged.'));write(e/'gui-evidence.json',g);tool=Path('C:/ADHD_agent/KB/方法论/tools/gui_sop.py');finish=json.loads(run(tool,'check','--manifest',e/'gui-evidence.json','--phase','finish'));assert finish['passed'];complete=json.loads(run(tool,'complete','--session-id',SID));assert complete['passed'];write(e/'gui-close.json',dict(finish=finish,complete=complete))
  cfg=read(e/'interface-batch.json');now=datetime.now().astimezone();dest=A/(cfg['title']+'_线上交付_20261121.json');doc=A/(cfg['title']+'_交付与接管_20261121.md');online=read(e/'online/verification.json');from core_appearance_scope import progress
  matrix=progress(read(A/'八款游戏皮肤索引.json')['records']);totals={c:sum(v['resource_gif_appearances'] for v in matrix if v['category']==c) for c in ['city','march_skin','march_fx']};four={**totals,'city_fx':sum(v['resource_gif_appearances'] for v in matrix if v['category']=='city_fx')}
  result=dict(result='PASS',url='https://demo.tap4fun.com/gamelab-skin-library_c201/?verified=1&game=State%20of%20Survival&core=city',operation='施工中状态更新',accepted_at=now.isoformat(),page_sha256=sha(T),page_bytes=T.stat().st_size,keys=[],construction_keys=online['construction_keys'],excluded_approved_ids=online['excluded_ids'],excluded_pending_ids=online.get('excluded_pending_ids',[]),new_construction_ids=cfg.get('new_construction_ids',[]),full_regression=full,new_A_B_C=[0,0,0],new_A_B_C_D=[0,0,0,0],new_media=0,resource_gif_appearance_totals=totals,resource_gif_appearance_totals_4=four,accepted_appearance_totals=online['accepted_appearance_totals'],accepted_appearances_by_game=online['accepted_appearances_by_game'],verified_static_configurations=sum(v['verified_static_configurations'] for v in matrix),verified_static_appearances=sum(v['verified_static_appearances'] for v in matrix),performance=perf,gui=dict(finish=finish,complete=complete),gui_manifest=str(e/'gui-evidence.json'),gui_views=len(runtime),proofs=[dict(path=str(p),sha256=sha(p)) for p in files],deployment=dict(path=str(e/'deployment.json'),sha256=sha(e/'deployment.json')),media_and_catalog_unchanged=True,approved_pending_unchanged=q['approved_pending_keys'],root_AWM_jobs=0,free_GiB={d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in 'CDE'});write(dest,result)
  if cfg.get('source_note_keys'):
   result.update(operation='施工中来源说明修正',corrected_source_note_keys=cfg['source_note_keys'],original_auto_scan_cache_unchanged=True,new_qualified=0,metadata_only_integrity=read(e/'metadata-only-integrity.json'));write(dest,result)
  policy_path=A/'网页接库_批验收节奏_20261119.json';policy=read(policy_path);assert policy['published_batches_since_full_regression']==before['policy']['published_batches_since_full_regression']
  if full:assert read(e/'sequential-regression.json')['result']=='PASS'
  else:assert policy['published_batches_since_full_regression']+1<3 and now<datetime.fromisoformat(policy['next_full_web_regression_due_at'])
  policy['published_batches_since_full_regression']+=1;policy.setdefault('published_partition_receipts',[]).append(str(dest));policy.update(last_incremental_at=now.isoformat(),last_incremental_page_sha256=sha(T),last_incremental_receipt=str(dest));
  if full:policy.update(last_full_web_regression_at=now.isoformat(),last_full_web_regression_page_sha256=sha(T),full_web_regression_proofs=[str(p) for p in files],published_batches_since_full_regression=0,next_full_web_regression_due_at=(now+timedelta(hours=2)).isoformat())
  write(policy_path,policy)
  registry=A/'LW后半154_当前封面清单_20261120.json';reg=read(registry);reg.update(current_page_sha256=sha(T),current_page_bytes=T.stat().st_size,last_site_receipt=str(dest),last_site_receipt_sha256=sha(dest),last_site_update_at=now.isoformat());write(registry,reg)
  coverage=Path(reg['coverage_receipt']);d=read(coverage);d.update(page_sha256=sha(T),last_site_receipt=str(dest),last_site_receipt_sha256=sha(dest),current_cover_registry_sha256=sha(registry),last_site_update_at=now.isoformat());write(coverage,d)
  run(S/'record_skin_demo_deployment.py','--receipt',e/'index-upload-response.json','--change','SS十条施工中状态和凭据，非媒体接库，合格数不变','--proof',e/'online/verification.json','--proof',e/'performance-online/verification.json','--proof',shared)
  ss=next(v for v in matrix if v['game']=='State of Survival' and v['category']=='city');validation='local/online及本轮全站回归' if full else 'local/online及既有增量';body=f'**当前状态（{now:%m-%d %H:%M}）：** SS施工中清单共{len(online["construction_keys"])}条，本轮新增{len(cfg.get("new_construction_ids",[]))}条，逐项名称/ID/原因/状态凭据可见；原暂停条目保持。排除已批{len(online["excluded_ids"])}条与待批{len(online.get("excluded_pending_ids",[]))}条，原媒体/索引/overlay不改。新增媒体/合格外观0，SS仍{ss["verified_appearances"]}/{ss["source_configurations"]}、GIF A{totals["city"]}/B{totals["march_skin"]}/C{totals["march_fx"]}/D{four["city_fx"]}；待接{q["approved_pending_keys"]}原样保留。{validation}、390px、登录、性能及GUI{len(runtime)}状态PASS。'
  doc.write_text('# '+cfg['title']+'：交付与接管\n\n'+body+f'\n\n[在线施工中清单]({result["url"]}) · [回执]({dest.name}) · [来源]({e.name}/inputs/mapping.json)。本批只加顶层construction_records并使用现有施工中组，record/card/detail分片、原索引、overlay与媒体manifest字节保持；不把参考或空主体当成品。不重试原渲染。状态凭据下载含原映射SHA与原因证据路径/SHA。后续由construction_status_reviews读取单一registry，新的正式批准若撞暂停ID须先明确更正暂停清单，不能按ID静默继承。分组全量进度仍不随名称搜索过滤，关闭合格模式恢复既有参考行为。\n',encoding='utf-8')
  if cfg.get('source_note_keys'):
   body=f'**当前状态（{now:%m-%d %H:%M}）：** SS 29200848/29200849 保持施工中，已取得原根；网页来源说明及动态标记更正为有动态，原Mesh播放/事件/Shader属性链未恢复。无合格静图，不挂参考封面。17条施工中记录不变，新增媒体/合格0；SS仍{ss["verified_appearances"]}外观/{ss["verified_configurations"]}合格配置/{ss["source_configurations"]}来源配置。三龙既有正式批准保持。原索引、overlay、自动扫描缓存与全部二进制媒体不变，仅更新派生来源说明及其JSON路由。local/online、390px、登录、性能和GUI {len(runtime)}状态PASS。'
   doc.write_text('# '+cfg['title']+'：交付与接管\n\n'+body+f'\n\n[线上]({result["url"]}) · [回执]({dest.name})。来源证据见本批 inputs/mapping.json、Mesh2_施工中.json及其冻结SHA。后续正式成品须另经批准；有动态不代表已有合格展示，原自动扫描缓存不改写。复用 appearance_source_status.py 的逐款证据覆盖与 source_notes_metadata_batch.py 的零新增媒体保护。\n',encoding='utf-8')
  for p,prefix in [(A/'原资源动态还原_接管.md',''),(R/'README.md','美术资产/'),(R/'进度.md','美术资产/'),(A/'State of Survival_原资源接库_接管_20261120.md','')]:prepend(p,cfg['marker'],body+f'[交付]({prefix}{doc.name}) · [回执]({prefix}{dest.name})。')
  print(json.dumps(dict(result='PASS',receipt=str(dest),construction=len(online['construction_keys']),pending=q['approved_pending_keys'],gui_views=len(runtime)),ensure_ascii=False))
if __name__=='__main__':main()

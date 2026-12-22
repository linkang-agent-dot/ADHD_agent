"""Close the verified-only UI batch, preserve media and refresh current handoff counts."""
import argparse,json,shutil
from datetime import datetime
from pathlib import Path
from verified_gallery_filter import read,write,R,A,S,C,T
from gallery_external_media import sha
from core_appearance_scope import progress
from close_lw_explicit_batch import run,SID
from close_lw_configured_batch import prepend
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'interface-batch.json') if (e/'interface-batch.json').exists() else {};title=cfg.get('title','仅已验收筛选');dest=A/(title+'_线上交付_20261120.json');doc=A/(title+'_交付与接管_20261120.md');before=read(e/'before.json');assert all(sha(p)==h for p,h in before['immutable_files'].items())
    files=[e/'local/verification.json',e/'online/verification.json',e/'performance-local/verification.json',e/'performance-online/verification.json',e/'shared-local/verification.json',e/'shared-online/online-verification.json']
    targets={p:sha(p) for p in read(e/'inspection.json')['targets']};runtime={}
    for p in files:
        r=read(p);assert r['result']=='PASS',p
        for v in r['views']:
            assert all(v['tested_targets'].get(path)==digest for path,digest in targets.items()),(str(p),v['view']);runtime[v['view']]={**v,'tested_targets':targets,'receipt':str(p)}
    perf=read(e/'performance-online/verification.json')['performance'];assert len(perf)==2 and all(v['cold_first_screen_seconds']<2 and v['main_resource_body_bytes']<8_000_000 for v in perf)
    g=read(e/'gui-evidence.json');g.update(targets=targets,runtime=list(runtime.values()),build={'status':'not_applicable','reason':'Static HTML/JavaScript; current generated source exercised in Chromium, original assets unchanged.'});write(e/'gui-evidence.json',g)
    tool=Path(r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py');finish=json.loads(run(tool,'check','--manifest',e/'gui-evidence.json','--phase','finish'));assert finish['passed'];complete=json.loads(run(tool,'complete','--session-id',SID));assert complete['passed'];write(e/'gui-close.json',{'finish':finish,'complete':complete})
    matrix=progress(read(A/'八款游戏皮肤索引.json')['records']);totals={c:sum(row['resource_gif_appearances'] for row in matrix if row['category']==c) for c in ['city','march_skin','march_fx']};accepted={c:sum(row['verified_appearances'] for row in matrix if row['category']==c) for c in totals};assert totals=={'city':380,'march_skin':14,'march_fx':0} and accepted=={'city':443,'march_skin':14,'march_fx':0}
    now=datetime.now().astimezone();r={'result':'PASS','url':'https://demo.tap4fun.com/gamelab-skin-library_c201/?verified=1','all_url':'https://demo.tap4fun.com/gamelab-skin-library_c201/?verified=0','operation':'默认仅已验收筛选','page_sha256':sha(T),'page_bytes':T.stat().st_size,'accepted_at':now.isoformat(),'keys':[],'new_A_B_C':[0,0,0],'new_media':0,'resource_gif_appearance_totals':totals,'accepted_appearance_totals':accepted,'accepted_appearances_by_game':read(e/'online/verification.json')['accepted_appearances_by_game'],'verified_static_configurations':sum(v['verified_static_configurations'] for v in matrix),'verified_static_appearances':sum(v['verified_static_appearances'] for v in matrix),'accepted_record_count':read(e/'online/verification.json')['accepted_record_count'],'performance':perf,'gui':{'finish':finish,'complete':complete},'gui_manifest':str(e/'gui-evidence.json'),'gui_views':len(runtime),'proofs':[{'path':str(p),'sha256':sha(p)} for p in files],'deployment':{'path':str(e/'deployment.json'),'sha256':sha(e/'deployment.json')},'media_and_catalog_unchanged':True,'free_GiB':{d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in ['C','D','E']},'qualification_rule':'Existing core_progress.verified_ids (explicit approved GIF/static); public/low-resolution/unapproved references excluded; default march examples separate.','count_correction':'LW17001/17002 bound to distinct original model_world_advanced roots; original-index identity now matches browser: 63 static appearances rather than 62. No new approvals/media.'};write(dest,r)
    run(S/'core_appearance_scope.py')
    r['operation']=title
    if cfg.get('construction_groups'):r.update(construction_groups=read(e/'online/verification.json')['construction_groups'],construction_pending_unit='unverified eligible source configurations; unknown stays null',new_approved_assets=0)
    if cfg.get('construction_groups'):
        active=[row for row in r['construction_groups'] if row['pending'] or row['approved']==0]
        r['construction_stats']={'in_progress_groups':len(active),'zero_approved_groups':sum(row['approved']==0 for row in active),'partial_groups':sum(row['approved']>0 for row in active)}
    write(dest,r)
    policy_path=A/'网页接库_批验收节奏_20261119.json';policy=read(policy_path);assert policy['published_batches_since_full_regression']==cfg.get('expected_batches_before',0)
    policy['published_batches_since_full_regression']+=1;policy.setdefault('published_partition_receipts',[]).append(str(dest));policy.update(last_incremental_at=now.isoformat(),last_incremental_page_sha256=sha(T),last_incremental_receipt=str(dest));write(policy_path,policy)
    assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
    # Keep the approved LW coverage registry tied to the newest accepted page.
    p=A/'LW后半154_当前封面清单_20261120.json';registry=read(p);current={v['key']:v for v in read(A/'八款游戏皮肤索引.json')['records']};assert all(current[v['key']]['preview_image']['sha256']==v['cover_sha256'] for v in registry['rows']);(e/'cover_registry_before.json').write_bytes(p.read_bytes());registry.update(current_page_sha256=sha(T),current_page_bytes=T.stat().st_size,last_site_receipt=str(dest),last_site_receipt_sha256=sha(dest),last_site_update_at=now.isoformat());write(p,registry)
    if registry.get('coverage_receipt'):
        p=Path(registry['coverage_receipt']);coverage=read(p);coverage.update(page_sha256=sha(T),last_site_receipt=str(dest),last_site_receipt_sha256=sha(dest),current_cover_registry_sha256=sha(A/'LW后半154_当前封面清单_20261120.json'),last_site_update_at=now.isoformat());write(p,coverage)
    run(S/'record_skin_demo_deployment.py','--receipt',e/'index-upload-response.json','--change','默认仅已验收；URL直达、游戏×ABC计数、全量参考模式；媒体不改','--proof',e/'online/verification.json','--proof',e/'performance-online/verification.json','--proof',e/'shared-online/online-verification.json')
    rows='\n'.join('|'+game+'|'+str(v['city'])+'|'+str(v['march_skin'])+'|'+str(v['march_fx'])+'|' for game,v in r['accepted_appearances_by_game'].items())
    extra=('新增施工中分组：按游戏×A/B/C展示未完成组的纯文字占位，无img/video或低清封面；零合格组明确施工中，部分完成组保留已验成品。N按合格外观去重，M按eligible_source_configurations−verified_configurations未验配置项计，原分母未取到则标未知；默认B样例不混入。全组进度不受名称搜索影响，关闭合格开关隐藏占位并恢复参考卡。\n' if cfg.get('construction_groups') else '')
    if cfg.get('construction_groups'):extra+=f"当前{r['construction_stats']['in_progress_groups']}组施工中（零合格{r['construction_stats']['zero_approved_groups']}组、部分完成{r['construction_stats']['partial_groups']}组）。[零合格截图]({e.name}/online/construction_zero.png) · [部分完成]({e.name}/online/construction_partial.png) · [390px占位]({e.name}/online/construction_mobile.png)。\n"
    doc.write_text(f'''# {title}：交付与接管

{extra}

[只看合格]({r['url']}) · [全部资料]({r['all_url']})。顶部开关默认打开；开关旁及游戏按钮显示游戏×A/B/C合格数，关闭恢复参考与待审展示并保留原角标。显式URL优先且清除未指定的旧会话条件，无参数默认为开启。沿用现有已验ID名单，合格模式同图别名也只保留已验项；默认行军样例单列不计B，不把公开/低清/未批诊断计合格。

|游戏|A主城皮肤合格外观|B行军皮肤合格外观|C行军特效合格外观|
|---|---:|---:|---:|
{rows}
|合计|443|14|0|

A443=380资源GIF+63已批静图。原索引曾将LW17001/17002按共同loading键误并，现以各自`original_world_static_binding.configured_root`真实S2_moren/S2_mao根去重，和网页原计数对齐；静图63配置/63外观。此次新增媒体、审批、A/B/C产出均0，原索引/overlay/媒体清单SHA保持。

本地与线上8游戏×3类、默认开关、全部参考模式、Frost低清排除/角标、同图别名、URL优先级、复制/详情、390px、未登录不取分片均PASS；既有LA/LZ/LW增量本地/线上回归PASS，GUI{r['gui_views']}状态finish/complete通过。主体{T.stat().st_size/1e6:.2f}MB；线上冷首屏桌面{perf[0]['cold_first_screen_seconds']}s、390px {perf[1]['cold_first_screen_seconds']}s。隔离Chromium、登录/剪贴板stub、无带宽限速。短默认页可全部在视口，懒加载在LW已批长列表实际滚动验证。

截图：[桌面]({e.name}/online/verified_default.png) · [390px]({e.name}/online/verified_mobile.png) · [全量参考]({e.name}/online/verified_all.png)。[机器回执]({dest.name})记录逐项源码指纹、性能与计数。

维护：`appearance_gallery.html.template`使用`core_progress.verified_ids`，不另建模糊的GIF合格规则；新接库继续走既有builder。纯界面变更用`verified_gallery_filter.py --phase build`重套模板、复用原payload，`prepare_skin_demo`保持登录；本地合格/性能PASS后`--phase publish`仅更新同站index。`verify_verified_gallery_filter.py`验真实交互与原索引对账，`close_verified_gallery_filter.py`收口。旧回归明确用`gallery_url(...,verified=False)`检查全部参考，性能与新交互测试使用真实默认模式。已批待接0；本批为全站基线后第{policy['published_batches_since_full_regression']}批，下次第3批或{policy['next_full_web_regression_due_at']}先到回归。
''',encoding='utf-8')
    marker=cfg.get('marker','verified-filter-current');body=f'**当前执行状态（{now:%m月%d日%H:%M}）：** {title}已上线，支持verified=1/0；合格A443（GIF380+静图63）/B14/C0，默认行军样例另计。{extra}新增A0/B0/C0，原媒体不变，已批待接0。桌面/390px/URL/登录正反/旧增量及GUI{r["gui_views"]}状态PASS；主体{T.stat().st_size/1e6:.2f}MB，桌面{perf[0]["cold_first_screen_seconds"]}s、手机{perf[1]["cold_first_screen_seconds"]}s（模拟登录）。'
    for p,prefix in [(A/'原资源动态还原_接管.md',''),(R/'README.md','美术资产/'),(R/'进度.md','美术资产/')]:prepend(p,marker,body+f'[交付与接管]({prefix}{doc.name}) · [回执]({prefix}{dest.name})。以下为历史状态。')
    run(S/'write_skin_gallery_shift_summary.py','--receipt',dest)
    print(json.dumps({'result':'PASS','receipt':str(dest),'gui_views':r['gui_views'],'accepted':accepted,'free_GiB':r['free_GiB']},ensure_ascii=False))
if __name__=='__main__':main()

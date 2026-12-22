"""Small read-only gallery reset audit; never starts browsers, builds or publishers."""
import argparse,hashlib,json,re,shutil,subprocess,urllib.request
from datetime import datetime
from pathlib import Path

R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');STORE=Path('D:/gamelab_cache/skin_gallery_storage_20261120');T=C/'demo/index.html';SITE='https://demo.tap4fun.com/gamelab-skin-library_c201/'

def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def payload(text):return json.loads(re.search(r'id="resource-data">(.*?)</script>',text,re.S).group(1))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output-prefix',type=Path,required=True);a=ap.parse_args();base=a.output_prefix;assert not base.with_suffix('.json').exists() and not base.with_suffix('.md').exists()
    now=datetime.now().astimezone();data=payload(T.read_text(encoding='utf-8'));last=A/'SS霓虹梦园1564默认静图_线上交付_20261120.json';accepted=read(last);assert sha(T)==accepted['page_sha256'] and accepted['result']=='PASS'
    queue_path=A/'网页接库_待接队列_20261119.json';queue=read(queue_path);policy_path=A/'网页接库_批验收节奏_20261119.json';policy=read(policy_path)
    with urllib.request.urlopen(SITE,timeout=30) as response:remote=response.read();http=response.status
    remote_data=payload(remote.decode('utf-8'));assert http==200 and data==remote_data
    groups=data['core_progress'];ss=next(g for g in groups if g['game']=='State of Survival' and g['category']=='city');approved=set(ss['verified_ids']);construction={v['key']:v for v in data['construction_records']};missing=[r for r in data['records'] if r['game']=='State of Survival' and r['core_category']=='city' and r['id'] not in approved];assert len(missing)==ss['source_configurations']-ss['verified_configurations']==19
    producer=A/'交付暂存/A主城_20261119/SS_后半_01a1f32a';extras={'29201336':producer/'当前施工中_0430剩1336.json','29201387':producer/'报审_0430默认形态1387静图/29201387.json'};pending=[]
    for stub in missing:
        key=stub['id'];sid=key.rsplit('-',1)[-1];detail_path=T.parent/stub['detail_data_url'];assert detail_path.is_file() and sha(detail_path)==stub['detail_data_sha256'];detail=read(detail_path)['record'];assert not stub['image']
        row={'id':sid,'key':key,'name':stub['name'],'published_construction_row':key in construction,'qualified':False,'detail_source':str(detail_path),'detail_sha256':stub['detail_data_sha256']}
        if key in construction:
            status=construction[key];row.update(status=status['display_status'],reason=status['reason'],evidence=status.get('evidence',[]),status_source=status['status_source'])
        else:
            src=extras[sid];original=read(src)
            if sid=='29201336':row.update(status='制作已停；未单列进现网17项',reason=original['reason'],automatic_retry_allowed=False)
            else:assert original['leader_verdict']=='pending' and not original['ready_for_gallery'];row.update(status='默认PNG候选待正式批准；未接库',reason='136×128上方主体静图候选，远投影在原全幅；完整动态未还原，未收到精确批准。',automatic_retry_allowed=False)
            row['producer_source']={'path':str(src),'sha256':sha(src)}
        pending.append(row)
    overlay_path=C/'native_appearance_overlays.json';overlays=read(overlay_path);web={v['id']:v for v in data['records']};fixed={key:value for key,value in overlays.items() if key.startswith('last_war-skin-') and value.get('original_world_proof',{}).get('lighting_media_replacement')};assert len(fixed)==154 and all(web[key]['image']['ref']==value['preview_image']['sha256'] for key,value in fixed.items());del overlays
    ps=r'''$pattern='(?i)[\\/](build_eight_skin_catalog|build_resource_hub|prepare_skin_demo|publish_gallery_volumes|publish_metadata_shards|build_reviewed_gallery_batch|run_ss_gallery_acceptance|run_default_stills_lighting_acceptance|run_lw_configured_batch_steps|verify_native_gallery|verify_abc_appearance_scope|verify_external_gallery|attach_ss_city_explicit_batch|attach_ss_approved_default_frame)\.py\b';$jobs=@(Get-CimInstance Win32_Process -Filter "Name = 'python.exe' OR Name = 'pythonw.exe'" | Where-Object {$_.CommandLine -match $pattern} | ForEach-Object {$m=[regex]::Match($_.CommandLine,$pattern);[pscustomobject]@{pid=$_.ProcessId;parent_pid=$_.ParentProcessId;name=$_.Name;script=$m.Groups[1].Value;started=$_.CreationDate}});ConvertTo-Json -InputObject $jobs -Depth 3'''
    result=subprocess.run(['pwsh','-NoProfile','-Command',ps],capture_output=True,encoding='utf-8',errors='replace');assert result.returncode==0,result.stderr;jobs=json.loads(result.stdout)
    lock_names=[]
    for root in [C,T.parent,STORE]:
        for p in root.iterdir():
            if p.is_file() and (p.suffix in ['.lock','.building'] or p.name.lower() in ['lock','build.lock','writer.lock']):lock_names.append({'path':str(p),'bytes':p.stat().st_size,'modified_at':datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat()})
    counts={c:sum(g['resource_gif_appearances'] for g in groups if g['category']==c) for c in ['city','march_skin','march_fx','city_fx']};static=sum(g['verified_static_appearances'] for g in groups);assert list(counts.values())==[589,14,0,12] and static==82
    formal=sorted(A.glob('*线上交付*.json'),key=lambda p:p.stat().st_mtime,reverse=True)[:7];snapshot={'as_of':now.isoformat(),'result':'READONLY_BASELINE_CONFIRMED_FRESH_GUI_PENDING','authority':'LEADER_DISPATCH 2026-11-22 12:20 root01a1fcdb total reset','unique_web_writer':'01a1ef08-691e-78f2-a20e-5c4421016f27','site':SITE,'HTTP_status':http,'remote_body_bytes':len(remote),'resource_data_equal_local':True,'page_sha256':sha(T),'accepted_receipt':{'path':str(last),'sha256':sha(last),'accepted_at':accepted['accepted_at']},'resource_GIF_A_B_C_D':counts,'qualified_static_appearances':static,'SS_qualified_appearances':ss['verified_appearances'],'SS_qualified_configurations':ss['verified_configurations'],'SS_source_configurations':ss['source_configurations'],'construction_records':len(construction),'SS_unqualified':pending,'LW_lighting_replacements_confirmed':154,'overlay_sha256':sha(overlay_path),'approved_pending_keys':queue['approved_pending_keys'],'queue_source':{'path':str(queue_path),'sha256':sha(queue_path)},'DW_candidates_not_approved':4,'DW_original_PS_missing_counts':[3,7,5,10],'active_gallery_jobs':jobs,'top_level_lock_or_building_files':lock_names,'independent_global_writer_lock_not_confirmed':True,'latest_formal_files':[{'path':str(p),'mtime':datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat()} for p in formal],'free_GiB':{d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in 'CDE'},'new_browser_sessions':0,'new_builds':0,'new_publications':0,'new_admissions':0,'new_AWM_jobs':0,'real_SSO_verified':False,'fresh_browser_acceptance_run':False,'full_regression_overdue_since':policy['next_full_web_regression_due_at'],'expected_readonly_acceptance_minutes_after_space_release':'8–12','proposed_D_working_budget_GiB':0.5,'new_E_writes':0,'overlay_or_qualified_status_changed':False,'deleted_or_moved_files':0}
    base.with_suffix('.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
    table='\n'.join('|'+v['id']+' '+v['name']+'|'+v['status']+'|'+v['reason'].replace('|','／')+'|' for v in pending)
    md=f'''# 竞品网页总重置：只读基线与唯一续做入口（01a1ef08）

截至 {now.isoformat()}。leader本轮最重要的是知道：当前真实已验版本、未合格19项的原因、是否有写入作业，以及何时能恢复新鲜验收。旧未执行派单/容量预测作废，不重发旧批。

当前在线HTTP {http}，内嵌resource-data与本地完全一致，仍是{accepted['accepted_at']}验收版。[机器核对]({base.with_suffix('.json').name})保存页面/回执/队列/overlay SHA。GIF A主城589 / B行军皮14 / C行军特效0 / D主城特效12，另合格静图82。SS为286去重外观（GIF267+静图19），295/314配置合格，未合格19；现网单列施工中17。LW受光154个封面全部与当前已验overlay相符，不能重复发布当进度。

已批待接{queue['approved_pending_keys']}，已读现役正式回执最后修改仍11-21 11:58；未看到后续正式新增，不声称穷举其他窗口私聊。DW4仍仅补件候选，原PS各缺3/7/5/10，不能升完整合格。新精确批准齐备前不生成发布计划、不改overlay/qualified。

实测C/D/E余{snapshot['free_GiB']['C']}/{snapshot['free_GiB']['D']}/{snapshot['free_GiB']['E']}GiB。空间由root/recover_space处理；本窗未删挪、未安装、未开浏览器/构建/AWM，E新增写入0。当前匹配图库构建/发布/验收进程{len(jobs)}个，顶层实际.lock/.building文件{len(lock_names)}个；三份现役入口未确认全局写锁实现，不能把“没看到锁文件”当作获得跨窗口锁，继续唯一写者约定。

## 缺19配置的逐项原因

|ID／名称|当前状态|有据原因|
|---|---|---|
{table}

1387仅待审默认PNG，1336已停；这两条未列入现网17条明细，但都已计入19条未合格，不能因计数差而擅自接库。其余17项取现网施工中原映射；原根与候选保留，诊断不得作合格封面。

## 空间恢复后的唯一续做链

业务总入口仍为[原资源动态还原_接管](原资源动态还原_接管.md)，本重置报告是该入口当前指针。先等root通知实际空间稳定，再复测三盘及构建/发布进程。新证据/TEMP/TMP只放获准D目录，保守预留约0.5GiB工作量；继续保留用户5GiB底线及余量，不向E新增。预计8–12分钟完成，只读验收失败则按实际原因另报。

在新目录建立inspection/源指纹，真实导出当前DOM；旧批回执只读。参数已对照当前脚本定义，按顺序跑：

1. `verify_native_gallery.py --evidence-dir <新目录> --output-dir <新目录/native-local> --no-gui-write --check-copy`；online另加`--online`、独立`native-online`。
2. `verify_abc_appearance_scope.py --evidence-dir <新目录> --output-dir <新目录/abc-local> --no-gui-write`；online同理独立目录。
3. `verify_external_gallery.py --evidence-dir <新目录> --output-dir <新目录/performance-local> --first-screen-limit 2`；online另加`--online`。核性能、媒体下载/复制、390px、懒加载及模拟登录正反边界。

这些脚本当前使用隔离Chromium登录/剪贴板stub，**真实SSO未核**，不得写成真人账号登录通过。此次只核HTTP/索引/来源，**新鲜GUI验收尚未执行**；11-21到期全站回归已超时，不沿用旧PASS冒称今天通过。

不运行含发布的`run_ss_gallery_acceptance.py`，不拿`run_lw_partition_final_regression.py`覆盖旧证据；不重置发布计数或队列。待新只读证据通过后，独立报当前版本验收结论；之后只收新精确批准，仍由01a1ef08唯一写网页。
'''
    base.with_suffix('.md').write_text(md,encoding='utf-8');print(json.dumps({'result':snapshot['result'],'report':str(base.with_suffix('.md')),'HTTP':http,'SS_missing':len(pending),'approved_pending':queue['approved_pending_keys'],'LW_fixed':154,'active_gallery_jobs':len(jobs),'free_GiB':snapshot['free_GiB']},ensure_ascii=False))

if __name__=='__main__':main()

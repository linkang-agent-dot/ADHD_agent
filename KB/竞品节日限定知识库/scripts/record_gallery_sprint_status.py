"""Evidence-bound status for the single gallery writer; never promote pending candidates."""
import argparse,json,shutil,subprocess,sys
from datetime import datetime,timedelta
from pathlib import Path
from gallery_external_media import sha
from gallery_media_volumes import read,write
S=Path(__file__).resolve().parent;R=S.parent;A=R/'美术资产';SID='01a1ef08-691e-78f2-a20e-5c4421016f27'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-hourly',action='store_true');a=ap.parse_args();now=datetime.now().astimezone();cutoff=now.replace(minute=0,second=0,microsecond=0);start=cutoff-timedelta(hours=1)
    queue_path=A/'网页接库_待接队列_20261119.json';q=read(queue_path);mp=A/'核心四类_进度矩阵_20261120.json';matrix=read(mp)['matrix'];categories=['city','march_skin','march_fx','city_fx']
    receipts=[]
    for path in A.glob('*_线上交付_*.json'):
        row=read(path)
        if row.get('result')!='PASS' or not row.get('accepted_at'):continue
        at=datetime.fromisoformat(row['accepted_at']);at=at.replace(tzinfo=now.tzinfo) if at.tzinfo is None else at
        receipts.append((at,path,row))
    assert receipts;latest_at,latest_path,latest=max(receipts,key=lambda row:row[0]);assert sha(Path('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html'))==latest['page_sha256'],'Unaccepted working page: report explicitly instead of claiming latest accepted state'
    new=[0,0,0,0];replacement_operations=0
    for at,path,row in receipts:
        if start<=at<cutoff:
            values=row.get('new_A_B_C_D',row.get('new_A_B_C',[0,0,0])+[0])
            for i,n in enumerate(values[:4]):new[i]+=n
            replacement_operations+=row.get('replacement_count',len(row.get('replacement_keys',[])))
    gifs={c:sum(row['resource_gif_appearances'] for row in matrix if row['category']==c) for c in categories};qualified={c:sum(row['verified_appearances'] for row in matrix if row['category']==c) for c in categories};remaining=sum(max(0,row['eligible_source_configurations']-row['verified_configurations']) for row in matrix)
    target=datetime.fromisoformat('2026-11-23T00:00:00+08:00');pending=q['approved_pending_keys'];candidate_count=sum(row.get('configurations',len(row.get('keys',[]))) for row in q.get('awaiting_review',[]))
    policy_path=A/'网页接库_批验收节奏_20261119.json';policy=read(policy_path);policy['hourly_report_format']='本小时新增A/B/C/D / 累计 / 本窗已批待接 / 待审另计 / ETA；赶不上周日写[需加人]'
    sprint=dict(authority='LEADER_DISPATCH 2026-11-20 13:56 用户DDL11-23，冲刺覆盖旧时间/设备/清盘规则',production_cutoff=target.isoformat(),monday_scope='网页验收和补漏',single_item_minutes=30,review_every_items=10,integrate_on_approval=False,root_role='web_only_single_writer',root_render_allowed=False,root_device_production_allowed=False,night_and_weekend_idle_devices_unlimited=False,no_stealing_jobs_or_mirrors=True,device_release_and_uninstall_required=True,storage_authority='LEADER_DISPATCH 2026-11-20 14:25，E停写',preferred_new_large_artifact_drive='D',new_outputs_drive='D',E_new_writes_allowed=False,minimum_free_GiB=5,any_drive_below_threshold_report_leader=True,existing_registered_media_not_moved=True,deletion_requires_leader_approval=True,auto_delete_due_to_threshold=False)
    # 17:10 overrides the former night/weekend unlimited-device policy.
    sprint.pop('day_idle_devices_per_producer_window',None)
    sprint.update(AWM_authority='LEADER_DISPATCH 2026-11-20 17:10，覆盖夜里/周末不限台',night_and_weekend_idle_devices_unlimited=False,AWM_jobs_per_window_max=1,AWM_jobs_all_windows_max=3,AWM_encode_allowed=False,encoding_location='local_ffmpeg',device_job_min_items=5,device_job_target_items='5–10',mac13_new_mirrors_allowed=False,same_item_failure_limit=2,automatic_retry_bursts_allowed=False,inflight_jobs_finish_without_force_kill=True,root_AWM_jobs_submitted_in_report_window=0,root_AWM_count_basis='web_only_single_writer; no AWM submissions by this window')
    policy['hourly_report_format']+='；本小时提交AWM job数（本窗）'
    bulk=dict(authority='LEADER_DISPATCH 2026-11-20 17:38',target_min=30,target_max=50,priority=['LW同ID发黑替换','SS主城','D主城特效'],precise_ID_and_frozen_version_required=True,already_published_versions_replayed=False,preflight_build_publish_incremental_verification_once_per_release=True,regression_counter_unit='actual combined publication, not producer review batches of ten',short_final_approved_tail='不足30的已收齐尾批一次收口，不混入未批或已上线款；已按推荐执行，可调',after_release_report_fields=['新增数','替换数','SS已验/314','A/B/C/D累计'])
    policy['bulk_publication']=bulk
    policy['batch_acceptance']='按已批精确ID和冻结源版本合并30–50款，一次构建/发布/增量check-copy与GUI；三次实际合并发布或两小时先到才全站回归，原每十款报审不单独触发'
    policy['hourly_report_format']+='；媒体替换操作数/SS已验数，每次发布另报本次新增和替换'
    sprint.update(publication_authority=bulk['authority'],integrate_on_approval=False,enqueue_on_approval=True,publication_batch_target=[30,50],publication_priority=bulk['priority'],one_acceptance_per_combined_release=True)
    policy['sprint']=sprint;write(policy_path,policy)
    if 'legacy_last_accepted_batch' not in q:q['legacy_last_accepted_batch']=q.get('last_accepted_batch')
    q.update(observed_at=now.isoformat(),last_site_receipt=str(latest_path),last_accepted_batch=dict(receipt=str(latest_path),at=latest_at.isoformat(),operation=latest.get('operation'),new_qualified_A_B_C_D=latest.get('new_A_B_C_D',latest.get('new_A_B_C',[0,0,0])+[0]),note='Latest accepted site operation; interface-only is not new media'))
    admissions=[(at,path,row) for at,path,row in receipts if sum(row.get('new_A_B_C_D',row.get('new_A_B_C',[0,0,0])+[0]))>0]
    if admissions:
        at,path,row=max(admissions,key=lambda row:row[0]);q['last_resource_admission']=dict(receipt=str(path),at=at.isoformat(),new_qualified_A_B_C=row['new_A_B_C'],new_qualified_A_B_C_D=row.get('new_A_B_C_D',row['new_A_B_C']+[0]))
    write(queue_path,q)
    out=A/'冲刺_网页接库_20261120.json';old=read(out) if out.exists() else {};free={d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in ['C','D','E']}
    data=dict(as_of=now.isoformat(),session=SID,sprint=sprint,latest_receipt=str(latest_path),latest_receipt_sha256=sha(latest_path),matrix_source=str(mp),matrix_sha256=sha(mp),source_window=dict(start=start.isoformat(),end=cutoff.isoformat()),new_qualified_A_B_C_D=new,resource_GIF_totals=gifs,qualified_appearance_totals=qualified,approved_pending_keys=pending,awaiting_review_configurations=candidate_count,global_unqualified_eligible_source_rows=remaining,global_remaining_rows_are_not_unique_appearances=True,remaining_hours_to_cutoff=round((target-now).total_seconds()/3600,2),ETA='已批队列已清' if pending==0 else '按本批预检后更新；未批生产到达时间不纳入确定承诺',free_GiB=free,last_hourly_report=old.get('last_hourly_report'))
    data['AWM_jobs_submitted']=dict(session=SID,start=start.isoformat(),end=cutoff.isoformat(),count=0,basis='本窗仅网页接库；该时段未提交AWM job；不代表其他窗口或全账号数量')
    if pending and all(v.get('stage')=='frozen_preflight_waiting_bulk' for v in q.get('approved_pending',[])):
        data['ETA']=f'已预检待合批{pending}款，目标30–50；后续精确批准到达时间未知'
    ss=next(v for v in matrix if v['game']=='State of Survival' and v['category']=='city')
    data['bulk_publication']=bulk;data['replacement_operations_in_report_window']=replacement_operations
    data['latest_release_summary']=dict(receipt=str(latest_path),accepted_at=latest_at.isoformat(),new_A_B_C_D=latest.get('new_A_B_C_D',latest.get('new_A_B_C',[0,0,0])+[0]),replacement_count=latest.get('replacement_count',len(latest.get('replacement_keys',[]))),SS_verified=ss['verified_appearances'],SS_total=ss['source_configurations'],GIF_A_B_C_D=gifs,qualified_A_B_C_D=qualified)
    write(out,data)
    md=A/'冲刺_网页接库_20261120.md';md.write_text(f'# 周一DDL：网页接库冲刺入口\n\n截至{now:%m-%d %H:%M}，本窗已批待接{pending}key，预计：{data["ETA"]}；待审候选{candidate_count}配置另计。累计资源GIF A{gifs["city"]}/B{gifs["march_skin"]}/C{gifs["march_fx"]}/D{gifs["city_fx"]}，合格外观含静图A{qualified["city"]}/B{qualified["march_skin"]}/C{qualified["march_fx"]}/D{qualified["city_fx"]}。全库未验来源{remaining}条含重复配置和公开参考，不等于独立外观或本窗已批待接数。\n\n周日11-22 24:00前完成本窗已批接库，周一11-23只留验收/补漏。保持唯一网页写者，不接回渲染/AWM生产；按17:38口径，精确已批版本先入队，目标30–50款合并一次构建/发布/增量验收，顺序LW媒体替换→SS→D。不为凑批重复发布已上线款；不足30的已收齐尾批可一次收口，不混未批件（已按推荐执行，可调）。单款源适配超过30分钟标待续+原因，先接其他能过的；共享站故障先恢复已验版本，不悬空坏站。每满10款由生产侧报审；生产侧10款报审不再等于一次网页发布；本窗合批后只验一轮，三次实际合并发布或两小时先到跑全站。当前下一全站期限{policy["next_full_web_regression_due_at"]}，不表示后台已有执行任务。\n\n磁盘按最新14:25紧急派送：停止E盘新增写入，新产物一律D，保持D≥5GiB；任一盘低于5GiB立即报leader、不自行删挪。既有E媒体/归档只读保留；新增媒体与元数据已用独立media_d真实D目录，唯一活动分卷账本在D:/gamelab_cache/skin_gallery_storage_20261120/active_media_registry/media-volumes.json，归档/证据及浏览器TEMP也用D，旧E新增仍拦截。保持已登记缓存/归档和旧资源，不碰x3-project、共享Unity、配置仓。AWM按11-20 17:10降量：ffmpeg编码只在本机；真机job每批至少5款、目标5–10款；每窗同时最多1个AWM job、全部窗口合计最多3个，mac13不新开镜像。失败不连发重试，同款失败2次停下报leader。在途job自然跑完不强杀，从下一job起执行，覆盖夜里/周末不限台旧规。不抢job/镜像，用完归还；本窗只做网页，提交AWM job为0。\n\n每次实际发布后报本次新增/替换数、SS已验/314、A/B/C/D累计。每整点报本小时新增/替换/累计/已批待接/候选/ETA，以及本小时提交AWM job数；本窗为0，不代报其他生产窗口。预计赶不上周日时报[需加人]，由leader分配只读预检或生产，唯一网页数据写者不变。不能把未审候选或网页PASS当素材新批准。当前已批队列0不需要新增写者；未来生产及审批到达时间未知，不承诺全项目素材已齐。\n\n[状态JSON]({out.name}) · [最新已验回执]({latest_path.name}) · [D缺口派工清单](D主城特效_核查与补齐清单_20261120.md)。使用record_gallery_sprint_status.py刷新事实；--write-hourly从已验回执统计前一整小时并按小时去重回报，不创建定时任务，不刷假进展。\n',encoding='utf-8')
    if a.write_hourly and data['last_hourly_report']!=cutoff.isoformat():
        msg=f'{cutoff:%m-%d %H:00}整点快照（{now:%H:%M}写入）：{start:%H:%M}–{cutoff:%H:%M}新增合格A/B/C/D={new}、媒体替换操作{replacement_operations}；SS{ss["verified_appearances"]}/{ss["source_configurations"]}；累计资源GIF={gifs}，含静图合格={qualified}；已批待接{pending}、待审候选{candidate_count}另计，ETA={data["ETA"]}。生产/审批未来到达时间未知，不冒称全项目已齐；全球未验来源{remaining}行非独立款数。D余{free["D"]}GiB，设备0/渲染0/删除0；本小时提交AWM job数（本窗）=0。证据：{md}；最新已验：{latest_path}。冲刺至11-22 24:00，按E停写、新产物一律D、任一盘<5GiB立即报告、不自行删挪规则执行。'
        subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session',SID,'--status','已提交','--msg',msg],check=True);data['last_hourly_report']=cutoff.isoformat();write(out,data)
    print(json.dumps(dict(result='RECORDED',approved_pending=pending,candidates=candidate_count,new_last_hour=new,replacements_last_hour=replacement_operations,latest_release_summary=data["latest_release_summary"],total_GIF=gifs,remaining_source_rows=remaining,ETA=data['ETA'],output=str(md)),ensure_ascii=False))
if __name__=='__main__':main()

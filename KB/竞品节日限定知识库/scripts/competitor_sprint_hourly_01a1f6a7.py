"""Hourly evidence-only dispatch until Sunday24:00. Never starts rendering or approves colors."""
import argparse,json,subprocess,sys,shutil
from datetime import datetime,timedelta
from pathlib import Path
from competitor_awm_submission_counts_01a1f6a7 import collect_registry_jobs,window_counts,collect_device_batches,workload_metrics,effective_awm_limits,SHANGHAI
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'LW角色发黑_01a1f6a7/冲刺_1356';STATE=D/'状态.json';SENT=D/'整点回报记录.json';SESSION='01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7';REPORT=Path('C:/ADHD_agent/CodexDispatch/reports')/(SESSION+'.md')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def snapshot(now):
 s=read(STATE);deadline=datetime.fromisoformat(s['deadline']);hour=now.replace(minute=0,second=0,microsecond=0);start=hour-timedelta(hours=1)
 ss=read(A/'SS_01a1f6a7/40款_状态汇总.json');old=read(A/'SS_01a1f6a7/20款_报审汇总.json');new=read(A/'SS_01a1f6a7/余20_报审汇总.json');ss_events=[{'id':sid,'at':old['at']} for sid in old['ids']]+[{'id':sid,'at':new['at']} for sid in new['ids']];assert len({x['id'] for x in ss_events})==40
 samples=read(A/'LW角色发黑_01a1f6a7/报审_三款对照.json');sample_events=[{'id':sid,'at':samples['at']} for sid in samples['ids']];bulk=s.get('LW_bulk_review_events',[]);assert len({x['id'] for x in bulk})==len(bulk)
 sample_ids=set(samples['ids']);bulk_ids={x['id'] for x in bulk};candidates=read(A/'LW角色发黑_修复清单_20261120.json')['repair_candidate_ids'];supplement_path=D/'筛外182_视觉补列候选.json';supplement=read(supplement_path)['candidate_ids'] if supplement_path.is_file() else [];priority_remaining=len(set(candidates)-sample_ids-bulk_ids);supplement_remaining=len(set(supplement)-sample_ids-bulk_ids);candidates=list(dict.fromkeys(candidates+supplement));remaining=len(set(candidates)-sample_ids-bulk_ids);official=s.get('official_replacement_ids',[])
 resolutions=s.get('LW_no_replacement_resolutions',[]);resolved_ids={r['id'] for r in resolutions};assert not resolved_ids&bulk_ids
 priority_remaining=len(set(read(A/'LW角色发黑_修复清单_20261120.json')['repair_candidate_ids'])-sample_ids-bulk_ids-resolved_ids);supplement_remaining=len(set(supplement)-sample_ids-bulk_ids-resolved_ids);remaining=len(set(candidates)-sample_ids-bulk_ids-resolved_ids)
 approved_bulk={sid for event in s.get('LW_bulk_approval_events',[]) for sid in event['ids']};assert approved_bulk<=bulk_ids
 def inhour(events):return sum(start<=datetime.fromisoformat(e['at'])<hour for e in events)
 observed=[x for x in bulk if now-timedelta(hours=4)<=datetime.fromisoformat(x['at'])<=now];rate=None
 if len(observed)>=10:
  begin=min(datetime.fromisoformat(x['at']) for x in observed);rate=len(observed)/max(1,(now-begin).total_seconds()/3600)
 approval=s['LW_color_approval'];eta='SS已交；LW批量速率未建立/ETA未定';need_people=False
 if rate:
  predicted=now+timedelta(hours=remaining/rate);eta='LW按近4小时有据速率'+str(round(rate,2))+'/h估算 '+predicted.strftime('%m-%d %H:%M');need_people=predicted>deadline
 elif now>=deadline and remaining:need_people=True
 storage=s.get('storage_blocker',{});space=shutil.disk_usage('E:/').free;storage_pending=bool(storage.get('active'));storage_low=storage_pending and space<storage.get('resume_free_bytes',3*2**30)
 if storage_pending:eta=('E空间不足，恢复后复算ETA' if storage_low else 'E空间已恢复至要求，待本窗实际接续，未自动渲染')
 reference_file=D/'剩余候选与原参考_当前.json';missing_reference=set(read(reference_file).get('missing_original_PNG_ids',[])) if reference_file.is_file() else set();blocked_reference=len(missing_reference&set(candidates)-sample_ids-bulk_ids);workable_remaining=remaining-blocked_reference
 if blocked_reference:
  eta=('具备原参考的'+str(workable_remaining)+'款按现速预计 '+(now+timedelta(hours=workable_remaining/rate)).strftime('%m-%d %H:%M') if rate else '具备原参考款尚无有效速率')+'；缺旧PNG '+str(blocked_reference)+'款待恢复原输出，无可靠完成ETA'
 if remaining==0:eta='候选采集已交审，待leader批准和夜班替换；原已V28 '+str(len(resolved_ids))+'款保旧媒体';need_people=False
 stale=(now-datetime.fromisoformat(s['checkpoint_at'])).total_seconds()>75*60
 counts={'SS_hour_new':inhour(ss_events),'LW_hour_sample_new':inhour(sample_events),'LW_hour_bulk_review_new':inhour(bulk),'SS_cumulative':ss['ready_for_gallery_count'],'SS_remaining':40-ss['native_media_count'],'LW_samples':len(sample_ids),'LW_bulk_reviewed':len(bulk_ids),'LW_risk_pool':len(candidates),'LW_risk_remaining_to_compare':remaining,'LW_official_replacements':len(official),'LW_color_approval':approval['status'],'rate_per_hour':rate,'ETA':eta,'need_people':need_people,'stale':stale}
 msg=f"[{hour:%H:00}整点] 本小时新增(有据)SS{counts['SS_hour_new']}；LW样本{counts['LW_hour_sample_new']}/批修自验{counts['LW_hour_bulk_review_new']}。SS累计{counts['SS_cumulative']}/40、剩余{counts['SS_remaining']}；LW累计样本{len(sample_ids)}、批修自验{len(bulk_ids)}、正式替换{len(official)}；风险池{len(candidates)}中待重录对照{remaining}（候选不等于已确认错色/全归本窗批量）。预计：{eta}。"
 counts.update(E_free_GiB=round(space/2**30,3),storage_pending=storage_pending,storage_low=storage_low,LW_all_character_shader_IDs=s.get('LW_character_scope_count',280),LW_priority98_remaining=priority_remaining,LW_supplement_candidates=len(supplement),LW_supplement_remaining=supplement_remaining,LW_other_character_cover_only_screened=182 if supplement else 0)
 counts.update(LW_missing_original_PNG_blockers=blocked_reference,LW_with_original_reference_remaining=workable_remaining,LW_no_replacement_source_audits=resolutions,LW_bulk_approved=len(approved_bulk),LW_bulk_pending_approval=len(bulk_ids-approved_bulk))
 if approved_bulk:msg+='批量媒体精确已批'+str(len(approved_bulk))+'、待批'+str(len(bulk_ids-approved_bulk))+'；已批仅待夜班替换，未收到实际上线回执前不清新原帧。'
 own_jobs,job_registries,job_errors=collect_registry_jobs();closed=window_counts(now,start,hour,own_jobs);open_hour=window_counts(now,hour,now,own_jobs)
 counts.update(AWM_job_submissions_reported_hour=closed['count'],AWM_jobs_reported_hour=closed['jobs'],AWM_job_submissions_current_open_hour=open_hour['count'],AWM_submission_registry_errors=job_errors)
 batches=collect_device_batches(job_registries);closed_work=workload_metrics(closed,batches);open_work=workload_metrics(open_hour,batches);limits_now=effective_awm_limits(now);limits_closed=effective_awm_limits(start);counts.update(AWM_reported_hour_workload=closed_work,AWM_current_hour_workload=open_work,AWM_jobs_per_hour_limit=limits_now['jobs_per_window_per_hour'],AWM_reported_hour_limit=limits_closed['jobs_per_window_per_hour'],AWM_current_limits=limits_now,AWM_reported_hour_limits=limits_closed)
 avg=closed_work['average_planned_skins_per_device_job'];avg_text=str(avg) if avg is not None else '—（无已识别device job）'
 msg+='AWM本窗该整点统计区间提交'+str(closed['count'])+'个job / device平均'+avg_text+'款每job；其中device '+str(closed_work['device_jobs'])+'、其他/未分类'+str(closed_work['other_or_unclassified_jobs'])+'，均款按实际batch计划distinct ID、旧encode/取源工具不混入；该统计时窗限额'+str(limits_closed['jobs_per_window_per_hour'])+'/小时，当前未闭小时提交'+str(open_hour['count'])+'个。17:43按上海时间分时：工作日09–21为5job/h、窗并发1/账号3；其余夜间周末为10job/h、窗并发2/账号6。当前'+limits_now['period']+'，限额'+str(limits_now['jobs_per_window_per_hour'])+'/小时、窗并发'+str(limits_now['concurrent_per_window'])+'/账号'+str(limits_now['concurrent_same_account'])+'。device10–20款、不足10攒，编码本机；不抢job/不新设备镜像，失败2次停报，在途不强杀。'
 if closed_work['device_unknown_batch_size_jobs']:msg+='[均款待核] '+str(len(closed_work['device_unknown_batch_size_jobs']))+'个device job缺完整batch明细，均款只按已知批量计算。'
 if closed['count']>limits_closed['jobs_per_window_per_hour']:msg+='[小时提交量提示] 此统计时窗超过其对应时段限额；历史提交不倒填成新规后提交，不强杀在途。'
 if job_errors:msg+='[AWM计数待核] 有提交登记解析失败，数字为可核实记录数。'
 policy_file=D/'磁盘规则_最新.json'
 if policy_file.is_file():
  policy=read(policy_file);free_bytes={x:shutil.disk_usage(x+':/').free for x in ['C','D','E']};low=[x for x,n in free_bytes.items() if n<policy['report_any_drive_below_bytes']]
  counts.update(disk_free_GiB={x:round(n/2**30,3) for x,n in free_bytes.items()},drives_below_5GiB=low,new_large_outputs_drive=policy['new_large_outputs_drive'])
  msg+='磁盘GiB='+str(counts['disk_free_GiB'])+'；后续新大产物放'+policy['new_large_outputs_drive']+'、D保留至少5GiB。'
  if low:msg+='[磁盘预警] '+','.join(low)+'低于5GiB，已报leader，不自行删除。'
 msg+=f'完整角色Shader清单280；原98待{priority_remaining}，筛外182封面三时点抽看补列{len(supplement)}疑似、待{supplement_remaining}，其余{182-len(supplement)}仅封面未见明显异常、非全周期无问题。批修自验不等于leader批量批准，正式替换数仅已收到回执。'
 if storage_pending:msg+=f'[需空间] E实测{space/2**30:.3f}GiB；'+('暂停新大文件，空间恢复先补16100 PNG ZIP，再第二10。' if storage_low else '空间已恢复，请接续归档与下一批；定时器未启动原生作业。')
 if approval['status']!='approved':msg+='[需确认颜色] 16166/16216/16054同机位同帧样本已交；此前明确批后三款再批量，未收到批准不启动LW批修。'
 if need_people:msg+='[需加人] 按当前有据速率/截止时间，剩余赶不上11-22 24:00，请leader分担。'
 elif not rate and remaining:msg+='尚无批量实测速率，不能据此保证周日必达；首10后复算ETA，超期预测即标[需加人]。'
 if stale:msg+='台账超过75分钟未更新，以上仅已存证据，不把未上报当成已持续执行或虚构新增。'
 msg+='入口A主城_20261119/LW角色发黑_01a1f6a7/README.md；截止11-22 24:00。'
 if now.minute:msg+=f'（实际补写{now:%H:%M}，不冒充准点执行）'
 hard_file=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120/状态.json')
 if hard_file.is_file():
  hard=read(hard_file);reviewed=set(hard.get('self_visual_qualified_ids',[]));hard_approved=set(hard.get('leader_approved_ids',[]));construction=[r['id'] for r in hard['records'] if r['status'].startswith('施工中')];waiting=[r['id'] for r in hard['records'] if '待合批' in r['status']];new_review=sum(start<=datetime.fromisoformat(r['self_visual_review_at'])<hour for r in hard['records'] if r.get('self_visual_review_at'))
  counts.update(SS_technical15_self_reviewed=len(reviewed),SS_technical15_leader_approved=len(hard_approved),SS_technical15_construction_ids=construction,SS_technical15_waiting_batch_ids=waiting,SS_technical15_hour_new_self_reviewed=new_review,SS_technical15_remaining_unreviewed=15-len(reviewed))
  msg=f"[{hour:%H:00}整点] 技术15本小时新增自验{new_review}；累计自验{len(reviewed)}/15、leader已批{len(hard_approved)}、未出{15-len(reviewed)}（施工中{len(construction)}、待合批{len(waiting)}）。原SS40已完成，LW按21:13收口150替换已批+3方法样本+16023保原，不重计新增；未收到新版本上线回执前不清新LW原帧。AWM统计区间{closed['count']}job/device均{avg_text}款；当前未闭小时{open_hour['count']}job，device均{open_work['average_planned_skins_per_device_job']}款，artifact补收计job但不计device。编码本机，当前{limits_now['period']}。技术15入口D:/CompetitorRender/SSHard15_01a1f6a7_20261120/README.md；未闭合原世界/材质分支无可靠ETA，限时到点留施工中；待合批不凭空凑已录根。磁盘GiB={counts.get('disk_free_GiB')}，新大产物D且D保留5GiB。截止11-22 24:00。"
  if now.minute:msg+=f'（实际补写{now:%H:%M}）'
 extra=s.get('LW_additional_user_named_followup',{})
 if extra:
  counts['LW_additional_user_named_pending_ids']=[] if extra.get('leader_approval')=='approved' else extra['ids'];counts['LW_total_risk_including_named_followup']=extra['scope_total_with_original154'];counts['LW_additional_followup_status']=extra['status'];msg+='另LW点名16122在原154外单列：'+extra['status']+'；风险总155不等于全错色。'
 if hard_file.is_file() and hard.get('tail940_exception'):
  counts['SS940_single_tail_exception_authority']='leader2026-11-21 00:24';msg+='940单款为leader00:24明确尾单例外，不泛放其他不足10；本次诊断原null主材质阻断、0成片，renderMode4=Mesh/None5误判已纠正，已卸载归还不重试。'
 nightsound_file=Path('D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121/状态.json')
 if nightsound_file.is_file():
  ns=read(nightsound_file);q=ns.get('qualified_ids',[]);approved=ns.get('approved_ids',[]);blocked=ns.get('construction_ids',[]);native=[r for r in ns['records'] if r.get('native_job')];new_count=sum(start<=datetime.fromisoformat(r['finished_at'])<hour for r in ns['records'] if r.get('qualified') and r.get('finished_at'))
  counts.update(SS_NightSound4_hour_new_self_reviewed=new_count,SS_NightSound4_self_reviewed_ids=q,SS_NightSound4_approved_ids=approved,SS_NightSound4_construction_ids=blocked,SS_NightSound4_remaining_active=4-len(q)-len(blocked),SS_NightSound4_checkpoint=ns['at'],AWM_policy_authority='leader2026-11-21 00:37统一规则')
  msg=f"[{hour:%H:00}整点] 新增NightSound4本小时新增自验{new_count}；累计自验{len(q)}/4（{','.join(q)}），已批{len(approved)}，施工中{len(blocked)}（{','.join(blocked)}），在做剩余{4-len(q)-len(blocked)}。832/690仅原生日间默认静图，夜间灯效未还原；1233原PlaySoundHelper事件/音效链未闭合、964原启用阴影网格空材质保两失败不重试。当前本轮已收口，施工中无可靠恢复ETA。旧技术15为5已批+10施工中收口，SS40与LW原154不重开。AWM该统计小时{closed['count']}job/device均{avg_text}款；当前未闭小时{open_hour['count']}job/device均{open_work['average_planned_skins_per_device_job']}款。00:37统一规则夜间/周末允许>=1尾单，尽量10–20款，窗并发2/账号6、每窗每小时10job；工作日白天窗1/账号3、每窗每小时5job。编码本机，失败2次停、不抢job/不开设备镜像。磁盘GiB={counts.get('disk_free_GiB')}；新大产物D，任一盘<5GiB停新构建并报告。证据D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121/README.md；2静图待leader批准，网页未操作。"
  if extra:
   extra_new=int(bool(extra.get('self_visual_review_at')) and start<=datetime.fromisoformat(extra['self_visual_review_at'])<hour);counts['LW_additional_hour_new_self_reviewed']=extra_new;msg+='另LW点名16122原154外单列：'+extra['status']+'；本小时新增自验'+str(extra_new)+'。旧侧为有损MP4解码参照，不冒称旧原PNG；新媒体批准与上线另计。'
  if now.minute:msg+=f'（实际补写{now:%H:%M}，不冒充准点）'
  if counts.get('drives_below_5GiB'):msg+='[磁盘预警] '+','.join(counts['drives_below_5GiB'])+'低于5GiB，停止新构建，不自行删除。'
 if nightsound_file.is_file() and len(approved)==2:
  msg=msg.replace('2静图待leader批准，网页未操作。','2静图已获leader01:49批准并转夜班，待实际上线回执，网页未操作。')
 return s,deadline,hour,counts,msg
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true');ap.add_argument('--seed-current-hour',action='store_true');args=ap.parse_args();now=datetime.now(SHANGHAI);s,deadline,hour,counts,msg=snapshot(now);key=hour.isoformat();ledger=read(SENT) if SENT.exists() else {}
 if args.preview:print(json.dumps({'at':now.isoformat(),'counts':counts,'message':msg},ensure_ascii=False));return
 if args.seed_current_hour:
  text=REPORT.read_text(encoding='utf-8-sig');marker=f'[{hour:%H:00}整点/冲刺启动]';assert marker in text,'No actual manual hourly dispatch evidence'
  ledger.setdefault(key,{'sent_at':now.isoformat(),'counts':counts,'scope':'Manual report already sent through dispatch.py, do not duplicate.','manual_report_marker':marker});SENT.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8');print('SEEDED_ACTUAL_MANUAL_HOUR');return
 if not s.get('active') or now>deadline+timedelta(minutes=5):print('SPRINT_REPORT_WINDOW_ENDED');return
 if key in ledger:print('ALREADY_REPORTED '+key);return
 p=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session',SESSION,'--status','阻塞' if counts.get('storage_low') else '已改未验','--msg',msg],capture_output=True,encoding='utf-8',errors='replace',check=True)
 ledger[key]={'sent_at':now.isoformat(),'counts':counts,'message':msg};SENT.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8');print(p.stdout.strip())
if __name__=='__main__':main()

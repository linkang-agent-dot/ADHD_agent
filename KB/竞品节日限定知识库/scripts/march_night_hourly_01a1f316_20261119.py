"""Report actual stage events hourly; this reporter does not run research or render."""
import argparse,json,subprocess,shutil
from pathlib import Path
from datetime import datetime,timedelta
from ss_awm_hourly_stats_01a1f316 import collect
ROOT=Path(__file__).resolve().parent.parent
D=ROOT/'美术资产/交付暂存/DW_20261119/01a1f316_夜班'
STATE=D/'夜班状态.json';LEDGER=D/'整点回报记录.json'
ap=argparse.ArgumentParser();ap.add_argument('--dry-run',action='store_true');args=ap.parse_args()
s=json.loads(STATE.read_text(encoding='utf-8'))
if not s.get('active'):print('NIGHT_REPORT_INACTIVE');raise SystemExit(0)
now=datetime.now().astimezone();end=now.replace(minute=0,second=0,microsecond=0);start=end-timedelta(hours=1);key=end.isoformat()
sent=json.loads(LEDGER.read_text(encoding='utf-8')) if LEDGER.is_file() else {}
if key in sent and not args.dry_run:print('ALREADY_REPORTED',key);raise SystemExit(0)
events=[e for e in s.get('qualified_events',[]) if start<=datetime.fromisoformat(e['at'])<end]
counts={c:sum(e['category']==c for e in events) for c in 'ABC'}
static_count=sum(bool(e.get('static_image')) for e in events)
last=datetime.fromisoformat(s['checkpoint_at']);stale=(now-last).total_seconds()>75*60
delivery=s.get('LW_delivery') or (s['DW_delivery']+'；'+s['PNS_delivery'])
msg=f"{end:%H:00}整点：本小时新增合格A/B/C={counts['A']}/{counts['B']}/{counts['C']}；夜班累计={len(s.get('qualified_events',[]))}。交付路径：{delivery}。最新台账{s['checkpoint_at']}；{s['phase']}。"
sprint=s.get('sprint')
if sprint:
 restored=sum(bool(e.get('requalification_not_new_appearance')) for e in events)
 first_count=len(events)-restored
 msg=f"{end:%H:00}冲刺整点：本小时新增合格A/B/C={counts['A']}/{counts['B']}/{counts['C']}（首次{first_count}、撤回后恢复资格{restored}，不冒称恢复款是新外观）；累计唯一合格事件{len(s.get('qualified_events',[]))}。SS已批配置{sprint['globally_approved']}（其中别名{sprint.get('alias_configuration_count',0)}不独立计外观）；本窗剩余制作{sprint['production_remaining']}、待leader{sprint['pending_leader']}。预计：{sprint['eta']}；截止11-22 24:00。交付：{sprint['ready_delivery']}。"
 if static_count:msg+=f"其中合格静图{static_count}，不计为动态图新增。"
 if sprint.get('globally_online') is not None:msg+=f"线上PASS{sprint['globally_online']}，已批待上线{sprint['globally_approved']-sprint['globally_online']}；二者分账，未上线不清中间件。"
 if sprint.get('needs_staff'):msg+='[需加人]'+sprint['needs_staff_reason']+'。'
elif s.get('LW_delivery'):msg+='A口径=原资源中性宿主预览自验，待leader验收。'
if stale:msg+='台账超过75分钟未更新，仅回报已存证据；此脚本不自动推进研究，不能据此声称本小时一直在执行。'
awm_stats=collect(ROOT/'美术资产/交付暂存/A主城_20261119/SS_01a1f316',start,end)
msg+=awm_stats['text']
disk_free={drive:round(shutil.disk_usage(drive+':/').free/2**30,3) for drive in 'CDE'}
msg+='磁盘余量GiB='+json.dumps(disk_free)+'。'
if any(free<5 for free in disk_free.values()):msg+='[磁盘低于5GiB]请leader处理；不自动删除，D低于5时停止新构建/渲染。'
if args.dry_run:print(msg);raise SystemExit(0)
result=subprocess.run(['C:/Python314/python.exe','-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1f316-d2da-7420-be35-e7b1cfa90582','--status','已改未验','--msg',msg],capture_output=True,encoding='utf-8',check=True)
sent[key]={'sent_at':now.isoformat(),'A_B_C':counts,'AWM':awm_stats,'message':msg};LEDGER.write_text(json.dumps(sent,ensure_ascii=False,indent=2),encoding='utf-8');print(result.stdout.strip())

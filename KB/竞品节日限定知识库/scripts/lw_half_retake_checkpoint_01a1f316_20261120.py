"""Track the explicit eight-ID retake request without replacing approved media."""
import argparse, json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--jobs',nargs='*',default=[]);ap.add_argument('--phase',required=True);ap.add_argument('--prepare-review',action='store_true');ap.add_argument('--close-reviewed',action='store_true');args=ap.parse_args()
now=datetime.now().astimezone().isoformat();ids=['16184','16189','16215','16255','16309','16176','16203','16274']
out=A/'主体回补_0221';out.mkdir(exist_ok=True)
warning=A/'主体偏小_0221.json'
if not warning.exists():write(warning,{'authority':'用户转发leader linkang-25 02:21逐名回补8ID；正文称6但实际5+3，按全部显式8ID执行。','directive_at':'2026-11-20T02:21:00+08:00','warnings':{sid:'主体偏小·待重取景' for sid in ids},'website_modified':False})
task=out/'任务与进度.json'
if task.exists():data=read(task)
else:
 master=read(A/'manifest.json');selected={r['id']:r for r in master['records'] if r['id'] in ids}
 data={'ids':ids,'goal':'原主体更可辨且保留全部原动画/PS；只在实际对照改善后报替换候选，不能以作业通过宣称放大成功。','prior_R7_evidence':str(A/'R7回补三根_六秒裁空白_0115/回补自验.json'),'prior_three_assessment':'16184/16189/16215已原生R7重录，封面候选改善；完整周期主体尺寸未修复，复用证据，不重复同参数。','new_five_ids':['16176','16203','16255','16274','16309'],'new_capture_size':[1536,1024],'host':'existing R8 APK with unchanged R7 framing; no new Unity build','approved_media_at_start':{sid:{k:r[k]['sha256'] for k in ('cover','details','original_frames','original_render_frames_mp4')} for sid,r in selected.items() if r['ready_for_gallery']},'new_A_B_C':[0,0,0],'website_modified':False}
data.update(at=now,phase=args.phase,active_jobs=args.jobs);write(task,data)
if args.prepare_review:
 media_root=Path('E:/CompetitorRender/LWHalf_01a1f316_20261120/交付')
 manifests=[media_root/'宽画幅回补_16176_16203_16274_0221/manifest.json',media_root/'宽画幅回补_16255_16309_0221/manifest.json']
 rows=[row for path in manifests for row in read(path)['records']]
 assert {r['id'] for r in rows}==set(data['new_five_ids']) and len(rows)==5
 write(out/'宽画幅5根_原捕获.json',{'at':now,'records':rows,'configuration_count':5,'ready_for_gallery':False,'self_review':'pending visual review','source_manifests':[str(p) for p in manifests],'website_modified':False})
progress=read(A/'后半进度.json');progress.update(at=now,active_jobs=args.jobs,phase=args.phase);write(A/'后半进度.json',progress)
state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path)
state.update(checkpoint_at=now,phase=args.phase,owned_active_AWM_jobs=args.jobs)
state.setdefault('current_files',{})['LW_retake_0221']=str(task)
state['next_steps']=['逐款验5个宽画幅重录结果并与旧版对照，前三个已留R7反例及候选','回补卡点记录后转WOS官方索引/有效bundle取源；不写网页']
if args.close_reviewed:
 audit=read(A/'交付自检.json');assert not args.jobs and audit['self_verified_A']==158 and audit['leader_accepted_count']==154 and audit['leader_pending']==4 and audit['blocked_count']==14 and not audit['owned_leases_remaining']
 candidate=A/'主体回补_5根候选_0221/manifest.json';review=read(candidate);assert review['self_review'].startswith('passed') and all(r['qualified'] and not r['ready_for_gallery'] for r in review['records'])
 wos=A.parent/'WOS_01a1f316/manifest.json';assert read(wos)['qualified_count']==0
 data.update(status='已提交候选；完整周期主体偏小仍保留提醒',new_A_B_C=[3,0,0],review_manifest=str(candidate),final_audit=str(A/'交付自检.json'),WOS_manifest=str(wos),full_interval_body_size_fixed=False)
 write(task,data)
 state['current_files'].update(LW_retake_candidates=str(candidate),WOS_DLC_probe=str(wos))
 state['next_steps']=['leader按精确5ID验收回补候选（3新自验+2替换），16199仍另待审；仅夜班接库','14根LW阻塞保留；WOS缺同版本CDN/完整原索引及有效原根，原10样本不重复空跑']
 (out/'README.md').write_text('''# 02:21后续任务接管

按实际列出的8ID执行：16184/16189/16215复用已做R7实录与六秒前景裁空白证据，夜班另有02:57封面替换交付；原完整周期尺度未修复。其余16176/16203/16255/16274/16309已用原R7取景逻辑/R8既有宿主、1536×1024宽画幅重录并选原速6秒高光，全部原源/时序/组件/边界与旧新实际GIF自验通过。

交付入口../主体回补_5根候选_0221/manifest.json、回补自验.json、旧新实际GIF_对照.png。新自验A3仅16176/16203/16274；16255/16309只替换候选不重计。16255封面相对本次全周期裁框线性增益1.0，不宣称尺度已改善；其他根增益见逐款数字，均不代表完整周期机位已解决小主体。全部候选ready=false待leader，已批旧媒体SHA与标签保留。

LW当前158自验=154已批+4待审（16176/16199/16203/16274），14阻塞、未核0；以交付自检.json/后半进度.json为准。两台已卸工具归还，源verify=true；新增大文件在本窗E盘，C交付用指针/目录连接，不删历史，不装新Unity，不改网页。

WOS已接续取源：../../WOS_01a1f316/README.md及manifest.json。新取10根仍60B；官方旧patch/split无CDN基址且不含该10根，1.33.9客户端和独立1.34.19索引不混。新增合格0，缺匹配有效原源，不假判静态或全游戏资源缺失。

复用脚本：lw_half_stage --e-stage --width/--height；awm_run_lw_owned_temp只接本窗C/E精确原生输入；lw_half_export --e-output；cover_middle --candidate-source仅生成未资格候选、仍须实际GIF目视与review_checkpoint。输入绑定job后不可改；stage/export/择窗必须新revision/name，已有封存目录不重跑覆盖。
''',encoding='utf-8')
write(state_path,state)
print(json.dumps({'at':now,'ids':ids,'active_jobs':args.jobs,'task':str(task)},ensure_ascii=False))

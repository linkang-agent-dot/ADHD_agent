import json,sys,datetime,secrets
from pathlib import Path
R=Path(__file__).parent;S=Path(r'C:\Users\linkang\.agents\skills\x3-media');P=R/'batch_plan.json';plan=json.loads(P.read_text(encoding='utf-8'));stage=sys.argv[1];limit=int(sys.argv[2]) if len(sys.argv)>2 else 3;new=[]
parents=plan['generation_tasks'] if stage=='matte' else [x for x in plan['processing_tasks'] if x['stage']=='matte']
review_path=R/'source_review_map.json';reviews=json.loads(review_path.read_text(encoding='utf-8')) if review_path.exists() else {}
parents=sorted(parents,key=lambda x:(0 if x['action']=='idle' else 1,0 if x['skin']=='103603' else 1))
for parent in parents:
 if reviews.get(parent['task_id'],{}).get('verdict')=='rejected':continue
 if stage=='matte' and reviews.get(parent['task_id'],{}).get('verdict')!='approved_for_processing':continue
 sid=parent['skin'];act=parent['action']
 if any(x['skin']==sid and x['action']==act and x['stage']==stage and x['revision']==parent['revision'] for x in plan['processing_tasks']):continue
 t=json.loads((S/'state/tasks'/(parent['task_id']+'.json')).read_text(encoding='utf-8'))
 if t['status']!='success':continue
 result=t['result'];c=result.get('candidates') or [];url=next((x['url'] for x in c if x.get('url') and str(x.get('local_path','')).lower().endswith(('.mp4','.webm','.mov'))),None) or result.get('source_url') or result.get('url');assert url
 tid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2);out=Path(parent['output_dir']);tool='video_remove_background' if stage=='matte' else 'export_sbs_video';pars={'video_path':url} if stage=='matte' else {'input_videos':[url],'quality':18};name=f'{sid}_{act}_alpha.webm' if stage=='matte' else f'{sid}_{act}_native_sbs.mp4'
 params={'model':'processing-only','prompt':f'{sid} {act} {tool} only','tool':tool,'grfal_tool':tool,'operation':tool,'tool_params':pars,'source_video_url':url,'source_video_local_path':result['saved_to'][0],'output_dir':str(out),'output_filename':name,'postprocess':'none','notes':'一个原子后处理任务。用全局call_grfal.py；按live schema核参数（export_sbs_video=input_videos数组+quality，旧video_path异步阶段才被拒绝）。只处理一次本tool，不新生视频、不做另一后处理、不写客户端。尽快提交并立即回填server_task_id，轮询同ID，无论成功失败保留候选和URL。首中尾验帧、全解码即可，不加多轮额外检查。你不是独占工作区，仅拥有本task json和output_dir，不覆盖他人文件。'}
 if stage=='matte':params['validation_requirements']=['源片人物服饰道具不变，灰底去干净，首中尾Alpha确有0/255','仅去背景并保存真实alpha视频，不导出SBS']
 else:params['validation_requirements']=['左右并排左RGB右alpha，原生输出保留，不做反预乘或人物裁切','仅导SBS不改仓']
 task={'schema_version':1,'task_id':tid,'status':'pending','type':'general','user_prompt':f'{sid}基础动作{act}批量后处理','goal':f'{tool}处理{sid}的{act}自身造型源片，保留手持物、全身边缘与动作供基础资源接入','params':params,'started_at':None,'finished_at':None,'result':{'saved_to':[],'candidates':[],'history_lines_appended':0,'backend':None},'error':None,'retry_count':0,'created_by':'main-agent'}
 (S/'state/tasks'/f'{tid}.json').write_text(json.dumps(task,ensure_ascii=False,indent=2),encoding='utf-8');rec={'skin':sid,'action':act,'revision':parent['revision'],'stage':stage,'task_id':tid,'parent_task_id':parent['task_id'],'output_dir':str(out)};plan['processing_tasks'].append(rec);new.append(rec)
 if len(new)>=limit:break
P.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(new,ensure_ascii=False))




import json,datetime,secrets,sys
from pathlib import Path
R=Path(__file__).parent;S=Path(r'C:\Users\linkang\.agents\skills\x3-media');stage=sys.argv[1] if len(sys.argv)>1 else 'matte';items=json.loads((R/('sample_tasks.json' if stage=='matte' else 'matte_tasks.json')).read_text(encoding='utf-8'));new=[]
ledger=R/('matte_tasks.json' if stage=='matte' else 'sbs_tasks.json');existing=json.loads(ledger.read_text(encoding='utf-8')) if ledger.exists() else []
for rec in items:
 if any(x['skin']==rec['skin'] for x in existing):continue
 j=json.loads((S/'state/tasks'/(rec['task_id']+'.json')).read_text(encoding='utf-8'))
 if j['status']!='success':print(rec['skin'],j['status']);continue
 sid=rec['skin'];tid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2);result=j['result'];urls=[c.get('url') for c in result.get('candidates',[]) if c.get('url')];url=urls[0] if urls else result.get('url')
 if not url:raise RuntimeError('Need result URL, do not upload local video unnecessarily')
 tool='video_remove_background' if stage=='matte' else 'export_sbs_video';outfile=f'{sid}_idle_alpha.webm' if stage=='matte' else f'{sid}_idle_native_sbs.mp4';out=R/'samples'/sid
 p={'model':'processing-only','prompt':f'{sid} idle {tool} only','tool':tool,'grfal_tool':tool,'operation':tool,'tool_params':{'video_path':url},'source_video_url':url,'source_video_local_path':result['saved_to'][0],'output_dir':str(out),'output_filename':outfile,'postprocess':'none','notes':f'仅一次原子GRFal {tool}调用；读取live --tool-schema确认参数和examples，video_path优先使用现有服务端URL。用全局.claude/skills/grfal-api/scripts/call_grfal.py，不用过期vendored/--download-dir/--params-file。不要重新生成视频，不改客户端，不执行下一步。全部返片落本task目录+台账；回填result.candidates URL；server_task_id立即写回，轮询卡住主动--check-task，不重复提交。你不是独占工作区，只拥有本task json和output_dir，不回滚其他人文件。'}
 if stage=='sbs':p['tool_params']={'input_videos':[url],'quality':18}
 if stage=='matte':p['validation_requirements']=['保留头发服装、哈妮的黑金花球和松鼠，赛米拉的杯瓶完整','透明结果首中尾合成黑白暖底目检，透明通道需有实际0与255，不是烤背景','只下载透明片，不导出SBS']
 else:p['validation_requirements']=['左右并排SBS左彩色右alpha，不得上下并排','保留原native输出，不自行改角色或裁切','只导出SBS，不做客户端覆盖']
 t={'schema_version':1,'task_id':tid,'status':'pending','type':'general','user_prompt':f'{sid} idle样片后处理','goal':f'将已生成的{sid}自身待机片做{tool}，保留外观与动作供样片审核','params':p,'started_at':None,'finished_at':None,'result':{'saved_to':[],'candidates':[],'history_lines_appended':0,'backend':None},'error':None,'retry_count':0,'created_by':'main-agent'}
 (S/'state/tasks'/f'{tid}.json').write_text(json.dumps(t,ensure_ascii=False,indent=2),encoding='utf-8');new.append({'skin':sid,'task_id':tid})
if new:ledger.write_text(json.dumps(existing+new,ensure_ascii=False,indent=2),encoding='utf-8')
print('CREATED',json.dumps(new,ensure_ascii=False))



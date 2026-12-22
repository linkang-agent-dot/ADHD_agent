"""Reconcile local manifests against actual server receipts, never just queues."""
from pathlib import Path
import datetime,json
ROOT=Path(__file__).resolve().parent
TASKS=Path(r'C:\Users\linkang\.agents\skills\x3-media\state\tasks')
p=ROOT/'视频任务.json';entries=json.loads(p.read_text(encoding='utf-8'))
for e in entries:
    if not e['task_id']:continue
    t=json.loads((TASKS/(e['task_id']+'.json')).read_text(encoding='utf-8'))
    e['status']=t['status'];e['server_task_id']=t['result'].get('server_task_id');e['error']=t.get('error')
    e['file_exists']=Path(e['clip']).is_file();e['generation_state']='not_submitted' if not e['server_task_id'] else ('submitted' if t['status']=='running' else t['status'])
p.write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
summary=[]
for code in ['zh','en','ru','de','fr']:
    shots=[e for e in entries if e['lang']==code];ready=sum(e.get('file_exists',Path(e['clip']).is_file()) for e in shots)
    summary.append({'lang':code,'voice_split':(ROOT/'音频'/code/'三句切分.json').is_file(),'spoken_clips_present':ready,'shots':[{k:e.get(k) for k in ['key','task_id','status','server_task_id','file_exists','generation_state']} for e in shots],'assembled':(ROOT/'成片'/code/'时间轴_UI侧.json').is_file()})
(ROOT/'实际制作状态.json').write_text(json.dumps({'updated_at':datetime.datetime.now().isoformat(),'languages':summary,'ui_status':'generated' if (ROOT/'预览/阿米娜_五语种_QTE1预览.html').is_file() else 'not_built','visual_final':'user_pending'},ensure_ascii=False,indent=2),encoding='utf-8')
for s in summary:print(s['lang'],'voice',s['voice_split'],'video',s['spoken_clips_present'],'assembled',s['assembled'])

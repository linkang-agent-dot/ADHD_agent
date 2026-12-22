import json,datetime,secrets,sys
from pathlib import Path
R=Path(__file__).parent;S=Path(r'C:\Users\linkang\.agents\skills\x3-media')
ACTIONS={
'idle':'全程睁眼看镜头，不眨眼、不闭眼、不说话。只轻微呼吸、发梢微动；双手酒杯和酒瓶全程维持原位。',
'greet':'0~0.8秒原姿势静停；0.8~2.3秒看向观众，眼睛明亮，轻轻点头一次并露出友好微笑，肩膀轻微响应；2.3~4秒缓慢回正；4~5秒回到首帧站姿静停。',
'reject':'0~0.8秒静停；0.8~2.6秒轻微蹙眉，头在原地缓慢左右轻摇一次表示拒绝，幅度不超过5度；2.6~4秒回正恢复原表情；4~5秒完全回到首帧。',
 'touch_head_low':'0~0.8秒静停；0.8~2.5秒头轻轻往旁边偏开一点点，眉毛轻蹙，表现礼貌但不熟悉的轻微抗拒；2.5~4秒回正；4~5秒回首帧。',
 'touch_head_high':'0~0.8秒静停；0.8~2.5秒头轻轻向侧面倾斜约3度，目光看观众，露出温柔微笑；2.5~4秒回正；4~5秒回首帧。',
 'touch_hand_low':'0~0.8秒静停；0.8~2.5秒看向观众，手腕很轻地收紧一下、眉毛轻挑，保持手中道具不掉落不变形，表现略有惊讶；2.5~4秒恢复；4~5秒回首帧。',
 'touch_hand_high':'0~0.8秒静停；0.8~2.5秒手腕轻轻转动约3度回应观众，微笑并小幅点头，完整握住原有道具；2.5~4秒回位；4~5秒回首帧。',
 'touch_body_low':'0~0.8秒静停；0.8~2.5秒双肩轻微收紧一次，轻微蹙眉，看向观众表现惊讶但保持全身站姿稳定；2.5~4秒放松恢复；4~5秒回首帧。',
 'touch_body_high':'0~0.8秒静停；0.8~2.5秒肩膀轻轻抬起再放松，头轻倾约2度，露出羞涩友好的微笑，目光始终看向观众；2.5~4秒恢复；4~5秒回首帧。'}
plan=R/'batch_plan.json'
if not plan.exists():
 jobs=[{'skin':'101705','action':'idle','revision':'v2'}]+[{'skin':sid,'action':a,'revision':'v1'} for a in list(ACTIONS)[1:] for sid in ['103603','101705']]
 plan.write_text(json.dumps({'approval':'leader_approval_1639.json','jobs':jobs,'generation_tasks':[],'processing_tasks':[]},ensure_ascii=False,indent=2),encoding='utf-8')
j=json.loads(plan.read_text(encoding='utf-8'));limit=int(sys.argv[1]) if len(sys.argv)>1 else 3;new=[]
for job in j['jobs']:
 if any(x['skin']==job['skin'] and x['action']==job['action'] for x in j['generation_tasks']):continue
 sid=job['skin'];act=job['action'];ref=str(R/'references'/f'{sid}_idle_anchor.png');tid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2);out=R/'batch'/sid/act/job['revision'];out.mkdir(parents=True,exist_ok=True)
 desc='金发绿眼、金胸黑裙黑袜金条、黑金花球和肩上小松鼠' if sid=='103603' else '粉色侧辫、白衬衫、酒红马甲、棕皮长围裙、金护腕，一手红酒杯另一手酒瓶'
 prompt=f'5秒单一成年游戏角色俱乐部互动短动作。完全忠于首帧已确认的角色外貌与造型：{desc}。{ACTIONS[act]} 全程睁眼看镜头，不允许长闭眼，不说话。镜头完全固定，人物身体大小、中心位置与脚底地面位置全程固定，双脚不能动，不能走步或换重心。全身、头顶、双手所有道具和鞋始终完整在画内。只做上面描述的一次小动作，不增加任何人、手、道具，不变装不变色，不更改脸、发型、服装、金属纹样或道具形状。保持原立绘的插画风格、光照与色调。背景均匀纯灰#555555，无地面、阴影、粒子、场景、文字、字幕、UI、水印。首尾同一姿势，起始和结束各停留约0.6秒。ABSOLUTELY NO text or letters. No camera motion, zoom, crop, walking, extra limb or extra prop.'
 params={'model':'seadance25','prompt':prompt,'tool':'generate_video','tool_params':{'model':'seadance25','prompt':prompt,'reference_images':[ref,ref],'ref_types':'首帧图像,尾帧图像','aspect_ratio':'3:4','duration':5,'resolution':'720p','skip_prompt_enhance':True},'reference_images':[ref,ref],'output_dir':str(out),'output_filename':f'{sid}_{act}_raw.mp4','postprocess':'none','operation':'one_atomic_generate_video','notes':'批量中一个原子generate_video任务。只拥有本task和output_dir，你不是独占工作区，不动其他文件。真实全局call_grfal.py按task参数尽快提交，服务端ID立即回填；轮询同ID不得重复生成。原始结果下载+台账+task回填，验首中尾3帧即可，不做多轮额外检查，不抠像/不导SBS/不碰客户端。闭眼是101705旧idle退回根因，务必检查并明确记录，不把success当视觉定稿。','shot_route':{'route':'SS','shot_id':sid+'_'+act,'visual_purpose':'基础俱乐部轻微表情/点头反应并回到原姿势','fixed_invariants':['自己的正式造型','人物大小和脚底固定','手持物不变','固定镜头','起止同姿势'],'start_state':'已批准形象的原始站姿','end_state':'同一原始站姿','subject_motion':ACTIONS[act],'camera_motion':'zero','main_drift_risk':'服饰或道具变形、脚底位移、长闭眼','reference_files':[ref],'acceptance_frames':['0s','2.5s','4.9s']}}
 task={'schema_version':1,'task_id':tid,'status':'pending','type':'general','user_prompt':f'批准后批量补{sid}基础动作{act}','goal':f'生成{sid}自己的{act}动作；同造型、固定取景和脚底、轻微可辨反应后归位，闭眼不得长停留','params':params,'started_at':None,'finished_at':None,'result':{'saved_to':[],'candidates':[],'history_lines_appended':0,'backend':None},'error':None,'retry_count':0,'created_by':'main-agent'}
 (S/'state/tasks'/f'{tid}.json').write_text(json.dumps(task,ensure_ascii=False,indent=2),encoding='utf-8');rec={**job,'task_id':tid,'output_dir':str(out)};j['generation_tasks'].append(rec);new.append(rec)
 if len(new)>=limit:break
plan.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(new,ensure_ascii=False))

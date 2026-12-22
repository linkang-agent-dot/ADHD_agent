"""Idempotent parent task preparation; generation stays in atomic media-workers."""
from pathlib import Path
import datetime,json,secrets,shutil
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'首段视频_至QTE1_20261109'
TASKROOT=Path(r'C:\Users\linkang\.agents\skills\x3-media\state\tasks')
FRAMES=ROOT/'首帧';FRAMES.mkdir(exist_ok=True)
for src,name in [(OLD/'原生说话_R2/S01_R2_原生说话_首帧候选.png','S01_五语共用_首帧.png'),(OLD/'首帧/S03_QTE1等待_留空修订首帧.png','S03_五语共用_首帧.png')]:
    if not (FRAMES/name).exists():shutil.copy2(src,FRAMES/name)
manifest=ROOT/'视频任务.json';entries=json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else []
known={e['key'] for e in entries}
for code in ['zh','en','ru','de','fr']:
    af=ROOT/'音频'/code/'三句切分.json'
    if not af.exists():continue
    for cue in json.loads(af.read_text(encoding='utf-8')):
        i=cue['line'];key=f'{code}-L{i:02d}'
        if key in known:continue
        frame=FRAMES/({1:'S01_五语共用_首帧.png',2:'S02_五语共用_留空首帧.png',3:'S03_五语共用_首帧.png'}[i])
        if not frame.exists():continue
        if code=='zh' and i==1:
            entries.append({'key':key,'lang':code,'line':i,'status':'reused_candidate','task_id':None,'clip':str(OLD/'原生说话_R2/S01_R2_第一句_短候选_2.2s.mp4'),'source_status':'root_viewed_trimmed_candidate_user_pending','cue':cue,'cut_seconds':2.208333});known.add(key);continue
        out=ROOT/'说话视频'/code;out.mkdir(parents=True,exist_ok=True)
        tid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)
        action={1:'Warmly offer the single rod while seated, keeping both existing character hands and the one player hand in their places.',2:'Her guiding hand stays gently on the player wrist, her other hand and the paired player hand keep holding the SAME rod; preserve all four hands.',3:'Keep the player hand at her clothed side, her supporting hand on the bench and the paired hands on the SAME rod; finish the short question with a small questioning eye expression.'}[i]
        prompt='The same adult woman in the provided fishing scene speaks the supplied audio naturally. Coordinate the lips, jaw, cheeks and eyes. Preserve the exact face, cap, clothing, hands, fishing rod and full original composition. Fixed camera, no zoom or new gestures. After the sentence gently close the mouth. No added words, music, captions, text, graphics or UI. Only the starting image and audio guide the performance.'
        task={'schema_version':1,'task_id':tid,'status':'pending','type':'general','user_prompt':'用户已授权五种语种实际制作开场至第一QTE，现逐句原生图片说话。','goal':f'{code}第{i}句在实际对白范围内形成自然整脸说话片段，保留脸服装手竿；以target_cut_seconds剪对白后短收口，长期静音另用无声视频，不要求长静音嘴完全不动才保存。','params':{'tool':'video_avatar','model':'auto_photo_audio_omnihuman_v2','prompt':prompt,'tool_params':{'image_path':str(frame),'audio_path':cue['driver'],'prompt':prompt},'route':'F','ref_types':'single starting image plus driving audio, no ending image','output_dir':str(out),'output_filename':f'{code}_L{i:02d}_原生说话候选.mp4','target_cut_seconds':cue['target_cut_seconds'],'spoken_text':cue['text'],'postprocess':'全部原生返片入台账。全画幅720x1280/H264 High/yuv420p/24fps带同步音轨副本，不烧UI，不贴旧视频尾段，不改语速。完整解码，抽原尺寸0/0.5/1/1.5/2/对白尾/末帧，查唇齿下颌脸颊、脸帽手竿和静音口动。若长静音又动嘴，保留全片并明确可用对白范围，不丢原片或自行重生成。主对话负责裁实际说话段与拼接。','workflow_note':'仅一个video_avatar调用，image_path+audio_path+prompt。不要传video_path或script/voice clone。驱动音频至少5秒，满足真实OmniHuman v2最少4秒要求，原台词无变速。图与音频本地文件按已验证文件上传方式发送；model仅记账，不是API参数。不是独占代码库，不撤销他人编辑；仅拥有本task、该视频、台账/history。主对话负责切片和UI。'},'started_at':None,'finished_at':None,'result':{'saved_to':[],'candidates':[],'history_lines_appended':0,'backend':None},'error':None,'retry_count':0,'created_by':'main-agent'}
        (TASKROOT/(tid+'.json')).write_text(json.dumps(task,ensure_ascii=False,indent=2),encoding='utf-8')
        entries.append({'key':key,'lang':code,'line':i,'status':'pending_dispatch','task_id':tid,'frame':str(frame),'clip':str(out/task['params']['output_filename']),'cue':cue,'cut_seconds':cue['target_cut_seconds']});known.add(key)
manifest.write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'key':e['key'],'task_id':e['task_id']} for e in entries if e['status']=='pending_dispatch'],ensure_ascii=False))

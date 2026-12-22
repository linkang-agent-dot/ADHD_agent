import json,subprocess,hashlib
from pathlib import Path
R=Path(__file__).parent;rows=json.loads((R/'sample_review_manifest.json').read_text(encoding='utf-8'));lines=['# 两款俱乐部基础动作 · 样片待审','','本次请确认两款各1支待机的造型、取景、动作和透明边缘。哈妮建议通过；赛米拉闭眼停留偏长，建议确认是否缩短。当前未批量余16支、未落库，无commit/MR。','']
for x in rows:
 sid=x['skin'];p=Path(x['review_preview']);q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]));assert q['streams'][0]['width']==810 and not any(v['codec_type']=='audio' for v in q['streams']);r=subprocess.run(['ffmpeg','-v','error','-i',str(p),'-f','null','-'],capture_output=True);assert r.returncode==0 and not r.stderr
 for f in [x['path'],x['comparison']]:assert Path(f).is_file()
 lines+=['## '+sid,'',x['visual_note']+'。','',f'- [直接看暖底预览]({x["review_preview"]})',f'- [同英雄首帧并排图]({x["comparison"]})',f'- [透明SBS样片]({x["path"]})',f'- 1620×1080 / 24fps / 5.042秒 / 无音轨；完整解码通过。五帧SBS Alpha相对透明源片的最大平均绝对差={max(z["alpha_source_mean_absolute_difference"] for z in x["frames"]):.6f}（0~1量程；编码差异，非零像素精确宣称）。',f'- [透明五帧三底]({R/"review"/(sid+"_透明五帧三底.jpg")})','']
lines+=['## 过样后继续','','派单明确要求“leader过了再批量出剩下8支”。请leader按款回复通过/返修；通过后继续余8支/款，再核最终点击遮罩、路径收集及自己的9支离线加载证据，最后独立资源提交df并按master合入方案准备。当前未进共享Unity，未改变HeroSkin或互动配置。','','生产过程及任务ID见README.md、sample_tasks.json、matte_tasks.json、sbs_tasks.json；所有6个媒体任务已终态，未留后台生成。']
(R/'样片交审.md').write_text('\n'.join(lines),encoding='utf-8')
p=R/'README.md';t=p.read_text(encoding='utf-8');t=t.replace('各1支idle源片已出并送leader初审，透明SBS处理中','各1支idle的源片、真实透明片、SBS及暖底预览均已出，详见样片交审.md');t=t.replace('review/各ID_同英雄首帧并排_源片.png：现役首帧与新源片首帧；尚非透明终版。','review/各ID_同英雄首帧并排_SBS.png：现役首帧与新SBS首帧；review/各ID_idle_审样预览.mp4可直接播放。源片并排仅留过程参考。');t=t.replace('sample_tasks.json、matte_tasks.json、后续sbs_tasks.json','sample_tasks.json、matte_tasks.json、sbs_tasks.json');t=t.replace('1. 两支video_remove_background返片后核真实Alpha、黑白暖底首中尾、道具和发丝，再独立派export_sbs_video原子worker。按现役3:4人物槽规范SBS为1620×1080、24fps、无音轨，做透明差分核验和同英雄首帧并排。','1. 样片三段管线已结束：生成→去背景→SBS。两支均1620×1080、24fps、无音轨，全解码及五帧透明差分通过；SBS检测为直通色，未额外反预乘。机器证据sample_validation.json，交审入口样片交审.md。');p.write_text(t,encoding='utf-8')
# All jobs complete and source repository remains untouched by sample production.
s=Path(r'C:\Users\linkang\.agents\skills\x3-media\state\tasks');ids=[]
for n in ['sample_tasks.json','matte_tasks.json','sbs_tasks.json']:
 for rec in json.loads((R/n).read_text(encoding='utf-8')):
  j=json.loads((s/(rec['task_id']+'.json')).read_text(encoding='utf-8'));assert j['status']=='success';ids.append({'skin':rec['skin'],'task':rec['task_id'],'server_task_id':j['result']['server_task_id']})
(R/'sample_phase_status.json').write_text(json.dumps({'stage':'samples_ready_awaiting_leader','repair_complete':False,'approval_pending':['103603','101705'],'jobs':ids,'commits':[],'mrs':[],'shared_unity_used':False,'remaining_videos':16},ensure_ascii=False,indent=2),encoding='utf-8');print('2 preview decode/spec passed; 6 media jobs success; awaiting explicit per-skin sample approval')

"""从原连续录像取全25格→10行列→大奖段，原片完整保留。"""
from pathlib import Path
import sys,json,datetime,subprocess,tempfile
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import x3_review_rec as rr
CASE=Path(__file__).parent
BASE=Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030')
tempfile.tempdir=str(BASE)
frames=sorted((BASE/'rec_20261030_014600').glob('f_*.jpg'))
first=frames[0].stat().st_mtime
start=datetime.datetime(2026,10,30,1,59,49).timestamp()
offset=start-first
assert 810<offset<860,offset
raw=BASE/'01_拼图原始连续录屏.mp4';clip=BASE/'01_拼图连续领奖片段.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(offset),'-i',str(raw),'-t','90','-c:v','libx264','-crf','22','-preset','veryfast',str(clip)],check=True)
events=json.loads((CASE/'server_reward_evidence.json').read_text(encoding='utf-8'))['reward_events']
def local(sec):return (datetime.datetime.fromisoformat(sec)+datetime.timedelta(hours=8)).timestamp()-start
steps=[{'t':0,'state':'真实逐格领奖','note':'3080服 / 玩家30978\n本段开始前用GM完成任务条件；领奖均点击原生按钮。\n前一格已领奖，其余24格在本段依次领取。','verdict':'ok','issue':''},
 {'t':local(events[25]['server_time'])-1,'state':'5行＋5列领奖','note':'每条线2把铲，原生按钮逐条领取。\n服务器日志记录10笔，共20把铲。','verdict':'ok','issue':''},
 {'t':local(events[-1]['server_time'])-1,'state':'全亮大奖到账','note':'新纪念卡×1、打捞铲×10\n传奇通用信物×2、钻石×5000\n服务器记录与客户端余额一致；卡自动激活一级。','verdict':'ok','issue':''}]
out=CASE/'验收';out.mkdir(exist_ok=True)
print(rr.compose(str(clip),steps,str(out/'01_海妖拼图真实领奖.mp4'),title='海妖拼图｜真实领奖验收',rules=['数值照大富翁拼图，罗盘等量换铲','25格＋10条线＋全亮奖＝55铲','完整原片保留，本段为连续90秒节选','服务器36笔领奖记录：server_reward_evidence.json']))
(out/'01_录屏来源.json').write_text(json.dumps({'raw':str(raw),'frames':str(frames[0].parent),'first_frame_wall':datetime.datetime.fromtimestamp(first).isoformat(),'source_offset_seconds':offset,'duration':90,'sampled_fps':25.2,'sid':3080,'pid':30978,'instance':'7702146599113195521'},ensure_ascii=False,indent=2),encoding='utf-8')

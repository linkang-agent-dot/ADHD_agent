"""Read current QA identity and capture one actual Game View, without focus changes."""
from pathlib import Path
import sys,json,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109'
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts');from _utils import http_post
events={}
for name,t,m in [('play','UnityEditor.EditorApplication','isPlaying'),('uid','Logic.G','PlayerID'),('sid','Logic.G','ServerID')]:
 x=http_post('http://127.0.0.1:21891/invoke',{'type':t,'member':m,'kind':'get'},timeout=10);events[name]=x
shot=D/('QA当前画面_'+datetime.datetime.now().strftime('%H%M%S')+'.png')
r=http_post('http://127.0.0.1:21891/invoke',{'type':'UnityEngine.ScreenCapture','member':'CaptureScreenshot','kind':'call','args':[str(shot),1],'argTypes':['System.String','System.Int32']},timeout=10)
events.update(capture=r,screenshot=str(shot));(D/'当前QA状态.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(events,ensure_ascii=False))

"""仅在确认取得本人 Unity 排队锁并检查环境后由夜间任务显式调用。"""
import sys, os, time, json, hashlib, subprocess, contextlib, uuid
from pathlib import Path
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import x3_game_rec as rec
from unity_bridge import Bridge
root=Path(__file__).resolve().parent
def run(code):
 br=Bridge()
 try:
  res=br.call('execute_code',dict(action='execute',code=code),retries=0)
  val=(res.get('result') or {}).get('data',{}).get('result')
  if val is None:raise RuntimeError("桥没有返回有效结果，检查编译、运行状态和返回值")
  return val
 finally:br.close()
def preflight():
 p=run('''var type=System.Type.GetType("UnityEditor.GameView,UnityEditor");
 var all=UnityEngine.Resources.FindObjectsOfTypeAll(type);
 if (all.Length!=1) return "GameView count="+all.Length;
 var rt=type.GetField("m_RenderTexture",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(all[0]) as UnityEngine.RenderTexture;
 if(rt==null||!rt.IsCreated())return "no RT";
 return string.Join("|",new string[]{UnityEngine.Application.dataPath,UnityEngine.Application.isPlaying.ToString(),rt.width.ToString(),rt.height.ToString(),UnityEngine.Time.frameCount.ToString(),UnityEngine.SystemInfo.graphicsDeviceType.ToString(),(System.AppDomain.CurrentDomain.GetData("x3_game_rec")==null&&System.AppDomain.CurrentDomain.GetData("marina_homerun")==null).ToString()});''')
 v=str(p).split('|')
 if len(v)!=7 or v[0].lower().replace(chr(92),'/')!='c:/x3-project/client/assets' or v[1]!='True' or int(v[2])>=int(v[3]) or v[6]!='True':raise RuntimeError('后台录制环境未就绪 '+str(p))
 if v[5]!='Direct3D11':raise RuntimeError('先根据当前图形API核对翻转方向 '+v[5])
 time.sleep(.45)
 if int(run('return UnityEngine.Time.frameCount;'))<=int(v[4]):raise RuntimeError('后台游戏未更新')
 return v
@contextlib.contextmanager
def capture():
 env=preflight()
 folder=root/'takes'/uuid.uuid4().hex[:10]
 folder.mkdir(parents=True)
 previous=rec.KEY
 rec.KEY='marina_homerun'
 try:
  if rec.start(str(folder),fps=30,width=720)!='rec started':raise RuntimeError('录制未启动')
  yield folder
 finally:
  error=sys.exc_info()[1]
  try:
   if rec.stop()!='rec stopped':raise RuntimeError('检查清理录制回调 '+rec.KEY)
  except Exception as e:
   if error is None:raise
   error.add_note(str(e))
  finally:rec.KEY=previous
 frames=sorted(folder.glob('f_*.jpg'))
 if len(frames)<3:raise RuntimeError('无有效采集')
 times=[int(f.stem[2:]) for f in frames]
 gap=max(b-a for a,b in zip(times,times[1:]))
 if len({hashlib.sha256(f.read_bytes()).digest() for f in frames[::max(1,len(frames)//40)]})<3:raise RuntimeError('疑似静帧，查GameView更新')
 movie=folder/'unity.mp4'
 report=rec.build(str(folder),str(movie),fps=30)
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-f','null','-'],check=True)
 subprocess.run(['ffmpeg','-v','error','-i',str(movie),'-vf','fps=2,scale=144:-2,tile=6x4','-fps_mode','vfr',str(folder/'review%03d.jpg')],check=True)
 (folder/'capture.json').write_text(json.dumps(dict(env=env,frames=len(frames),maxGapMs=gap,summary=report),ensure_ascii=False),encoding='utf8')
 print(report,'max gap',gap)


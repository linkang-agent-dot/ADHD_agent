import camera as c,sys,re,time,json,subprocess,uuid,os
from pathlib import Path
d=c.root
br=None
def run(code):
 global br
 if br is None:br=c.Bridge()
 r=br.call('execute_code',dict(action='execute',code=code),retries=0)
 val=(r.get('result') or {}).get('data',{}).get('result')
 if val is None:
  raise RuntimeError(re.sub(r'https?://\S+|(?i:token|secret|password|api.key)\S*[:=]\s*\S+','***',str(r))[:1500])
 return str(val)
c.run=run
c.rec.s.call=lambda code:(run(code),'')
who='HRMar-2215-f83c'
q=Path(r'C:\ADHD_agent\KB\方法论\tools\x3_agent_queue.py')
def confirm():
 r=subprocess.run([sys.executable,str(q),'heartbeat','--who',who,'--resource','unity','--no-demo-sync'],capture_output=True,text=True)
 print(r.stdout[:300],flush=True)
 assert r.returncode==0 and '"ok": true' in r.stdout
def src():
 code=(d/'runtime.inc').read_text(encoding='utf-8-sig').replace('__DIR__',d.as_posix())
 for ns,names in [('UnityEngine','GameObject RectTransform Canvas RenderMode Screen Font Texture2D TextureFormat Color Transform Vector2 Vector3 Rect Mathf'),('UnityEngine.UI','Text GraphicRaycaster RawImage Button'),('UnityEngine','TextAnchor FontStyle')]:
  code=re.sub(r'(?<![\w.])('+names.replace(' ','|')+r')\b',lambda m:ns+'.'+m[0],code)
 return (d/'gameLogic.inc').read_text(encoding='utf-8-sig')+'\n'+code
def probe():
 print(run('return UnityEngine.Application.dataPath+"|"+UnityEngine.Application.isPlaying+"|"+UnityEditor.EditorApplication.isCompiling+"|"+UnityEditor.EditorApplication.isPaused+"|"+UnityEngine.Time.frameCount;'))
 print(c.preflight())
def snap():
 f=d/('preflight-'+uuid.uuid4().hex[:7]+'.jpg')
 print(run('''var ty=System.Type.GetType("UnityEditor.GameView,UnityEditor");
 var rt=(UnityEngine.RenderTexture)ty.GetField("m_RenderTexture",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(UnityEngine.Resources.FindObjectsOfTypeAll(ty)[0]);
 var old=UnityEngine.RenderTexture.active;
 var t=new UnityEngine.Texture2D(rt.width,rt.height,UnityEngine.TextureFormat.RGB24,false);
 try{UnityEngine.RenderTexture.active=rt;t.ReadPixels(new UnityEngine.Rect(0,0,rt.width,rt.height),0,0);t.Apply();System.IO.File.WriteAllBytes(@"'''+f.as_posix()+'''",UnityEngine.ImageConversion.EncodeToJPG(t,94));}finally{UnityEngine.RenderTexture.active=old;UnityEngine.Object.DestroyImmediate(t);}return rt.width;'''))
 from PIL import Image
 im=Image.open(f).transpose(Image.Transpose.FLIP_TOP_BOTTOM);im.thumbnail((360,640));im.save(d/'probe.jpg')
def cleanup():
 print('clean',run('''var dom=System.AppDomain.CurrentDomain;var action=dom.GetData("HRMarF83") as System.Action;if(action!=null)action();return (dom.GetData("HRMarF83")==null&&dom.GetData("HRMarF83state")==null&&dom.GetData("marina_homerun")==null&&UnityEngine.GameObject.Find("HRMarF83")==null);'''))
def film():
 with c.capture() as folder:
  print(folder,flush=True)
  log=folder/'actions.jsonl'
  def act(n=''):
   button='' if not n else '''var obj=UnityEngine.GameObject.Find("HRMarF83");bool found=false;foreach(var b in obj.GetComponentsInChildren<UnityEngine.UI.Button>()){if(b.name=="'''+n+'''"){b.onClick.Invoke();found=true;break;}}if(!found)return "missing";'''
   s=run(button+'''return UnityEngine.Time.realtimeSinceStartupAsDouble.ToString("F3")+"|"+((System.Func<string>)System.AppDomain.CurrentDomain.GetData("HRMarF83state"))();''').split('|')
   with log.open('a',encoding='utf8') as f:print(json.dumps([n,*s],ensure_ascii=False),file=f)
   if n:print(n,s[:13],flush=True)
   assert len(s)==16,s
   return s
  def wait(idx,val,limit=15):
   end=time.time()+limit
   while time.time()<end:
    time.sleep(.24);s=act()
    if s[idx]==str(val):return s
   raise RuntimeError(s)
  time.sleep(1.6)
  assert act('Award3')[8]=='-1'
  for h in range(1,12):
   s=act('Buy');assert int(s[1])==h and int(s[2])==999*h-500
   time.sleep(2.9);s=wait(4,2);time.sleep(1.4);act('Continue');time.sleep(.68)
   if h in (3,5,8,11):
    k=(3,5,8,11).index(h);button='Award'+str(k)
    s=act(button);assert int(s[8])==k
    if k>=2:
     time.sleep(1.25);v=act();assert int(v[12])>=0
     assert act('Skip')[8]=='-1';time.sleep(.83);v=act(button);assert v[9:11]==s[9:11] and v[11]==s[11]
    time.sleep(2);v=act()
    if k:assert v[11].endswith(['','entry.mp4','whisper.mp4','cap.mp4'][k]) and int(v[12])>0
    wait(8,-1);time.sleep(.8)
  assert act()[9]=='1,1,1,1'
  time.sleep(1.1)
def main(mode):
 confirm()
 try:
  if mode=='clean':cleanup();return
  probe()
  if mode=='probe':snap();return
  try:
   print(run(src()),flush=True)
   time.sleep(.9)
   if mode=='test':
    with c.capture() as p:print(p,flush=True);time.sleep(2.2)
   elif mode=='film':film()
  finally:cleanup()
 finally:
  if br:br.close()
if __name__=='__main__':main(sys.argv[1])

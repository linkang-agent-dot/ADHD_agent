from pathlib import Path
v=Path('C:/x3p-wt-xmas-safe-dev-1221/client/Assets/Scripts/UI/Actv')
p=(v/'MonsterMonopolyHunterPreview.cs').read_text(encoding='utf-8-sig')
q=(v/'MonsterMonopolyVideoStage.cs').read_text(encoding='utf-8-sig')
update=p[p.index('        private void Update()'):p.index('        private void OnDecoderError')]
wait=q[q.index('                var waitDeadline'):q.index('                prepared = await pending;')]
src="""using System;using System.Threading.Tasks;
class Time{public static float realtimeSinceStartup;public static int frameCount=1;}
class UniTask{public static Task Yield(){Time.realtimeSinceStartup+=1;return Task.CompletedTask;}}
enum UniTaskStatus{Pending,Done}
class Waiter{public bool cancelled;public object Token=null;public void Cancel(){cancelled=true;}}
class MediaPlaybackUrlResolver{public static MediaPlaybackUrlResolver PrepareBundlePlaybackUrlAsync(string p,object t)=>new();public UniTaskStatus Status=>Time.realtimeSinceStartup<ready?UniTaskStatus.Pending:UniTaskStatus.Done;public static float ready;public void Forget(){}}
class Image{public object texture;public bool enabled;}
class VideoTest{
 const float AssetWaitTimeout=15f;
 object mSurface,mPreviewWait=new();Image mImage=new();float mDeadline=15;int mRevealOnFrame=-1;int releases;
 void Release(){releases++;mPreviewWait=null;}
 bool Current(int generation,bool skip,bool token)=>!skip&&!token;
 Waiter wait=new(); async Task<bool> Prepare(bool skip=false,bool token=false){int generation=1;string assetPath="clip";
"""+update.replace(update,'')+wait+"""
 return true;}
"""+update+"""
 static int n;static void Check(bool x){if(!x)throw new Exception("case "+n);n++;}
 static async Task Main(){
 var t=new VideoTest();Time.realtimeSinceStartup=14;t.Update();Check(t.releases==0);
 Time.realtimeSinceStartup=15;t.Update();Check(t.releases==1);
 t=new VideoTest{mSurface=new(),mRevealOnFrame=0};t.Update();Check(t.mImage.enabled&&t.releases==0);
 t=new VideoTest();Time.realtimeSinceStartup=0;MediaPlaybackUrlResolver.ready=99;Check(!await t.Prepare()&&t.wait.cancelled&&Time.realtimeSinceStartup==15);
 t=new VideoTest();Time.realtimeSinceStartup=0;Check(!await t.Prepare(true)&&t.wait.cancelled&&Time.realtimeSinceStartup==0);
 t=new VideoTest();Check(!await t.Prepare(false,true)&&t.wait.cancelled);
 t=new VideoTest();MediaPlaybackUrlResolver.ready=4;Check(await t.Prepare()&&!t.wait.cancelled);
 Console.WriteLine(n+" passed");}}
"""
d=Path('videoTests');d.mkdir(exist_ok=True)
(d/'Program.cs').write_text(src,encoding='utf8')
(d/'Test.csproj').write_bytes(Path('reviewTests/Test.csproj').read_bytes())

"""Read-only reuse of the tested half-window Timeline host in our own package/project."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;SCRIPTS=ROOT/'scripts';KB=SCRIPTS/'lw_city_original_preview'
UP=SCRIPTS/'lw_city_half_01a1f316';DEST=SCRIPTS/'lw_timeline_front_01a1f32a'
PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119');BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night')
assert not DEST.exists();DEST.mkdir();(DEST/'upstream').mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
origins=[]
for name in ['LwCityPlayer.cs','device_batch_internal.py','png_probe.py']:
    source=UP/name;raw=source.read_bytes();(DEST/'upstream'/name).write_bytes(raw)
    assert source.read_bytes()==raw,'Concurrent source update; use a fresh frozen revision'
    origins.append({'source':str(source),'sha256':sha(source),'mode':'read-only copy; upstream not modified'})
source=(DEST/'upstream/LwCityPlayer.cs').read_text(encoding='utf-8')
assert source.count('namespace LwCityOriginal {')==1 and source.count('public class LwCityPlayer : MonoBehaviour')==1
source=source.replace('namespace LwCityOriginal {','namespace LwTimelineFront {').replace('public class LwCityPlayer : MonoBehaviour','public class LwTimelinePlayer : MonoBehaviour')
source='using LwCityOriginal;\n'+source
(DEST/'LwTimelinePlayer.cs').write_text(source,encoding='utf-8',newline='')
device=(DEST/'upstream/device_batch_internal.py').read_text(encoding='utf-8')
assert device.count("PKG='com.tap4fun.lwcityhalf01a1f316'")==1
device=device.replace("PKG='com.tap4fun.lwcityhalf01a1f316'","PKG='com.tap4fun.lwcityoriginal'")
(DEST/'device_batch_internal.py').write_text(device,encoding='utf-8',newline='')
shutil.copyfile(DEST/'upstream/png_probe.py',DEST/'png_probe.py')
router='''using System;
using System.IO;
using UnityEngine;
namespace LwCityOriginal {
 public class LwModeRouter : MonoBehaviour {
  [Serializable] class Mode {public bool timelineMode;}
  void Start(){
   string internalRoot=Application.persistentDataPath;
#if UNITY_ANDROID && !UNITY_EDITOR
   using(var player=new AndroidJavaClass("com.unity3d.player.UnityPlayer"))using(var activity=player.GetStatic<AndroidJavaObject>("currentActivity"))using(var directory=activity.Call<AndroidJavaObject>("getFilesDir")){internalRoot=directory.Call<string>("getAbsolutePath");}
#endif
   string path=Path.Combine(internalRoot,"request.json");
   if(!File.Exists(path))path=Path.Combine(Application.persistentDataPath,"request.json");
   if(File.Exists(path)&&JsonUtility.FromJson<Mode>(File.ReadAllText(path)).timelineMode)gameObject.AddComponent<LwTimelineFront.LwTimelinePlayer>();
   else gameObject.AddComponent<LwCityPlayer>();
  }
 }
}
'''
(DEST/'LwModeRouter.cs').write_text(router,encoding='utf-8',newline='')
for name in ['LwTimelinePlayer.cs','LwModeRouter.cs']:
    target=PROJECT/'Assets/OriginalPreview'/name;assert not target.exists();shutil.copyfile(DEST/name,target)
timeline=BASE/'original_managed/Unity.Timeline.dll'
assert sha(timeline)=='8adadcd12e74ed92b768ebda0839af6b838369910ab70c220825fb769787830d'
plugins=PROJECT/'Assets/Plugins';plugins.mkdir(exist_ok=True);target=plugins/'Unity.Timeline.dll';assert not target.exists();shutil.copyfile(timeline,target)
build=KB/'LwCityBuild.cs';text=build.read_text(encoding='utf-8');old='.AddComponent<LwCityPlayer>();';assert text.count(old)==1
text=text.replace(old,'.AddComponent<LwModeRouter>();')
for target in [build,PROJECT/'Assets/Editor/LwCityBuild.cs']:target.write_text(text,encoding='utf-8',newline='')
proof={'source_window':'01a1f316','upstream':origins,'our_namespace':'LwTimelineFront','our_package':'com.tap4fun.lwcityoriginal','adaptations':['Separate namespace/class and import own native frame-request type','Owned package ID in device transfer','Mode router selects own Simple or copied Timeline host'],
 'original_timeline':{'path':str(timeline),'sha256':sha(timeline),'bytes':timeline.stat().st_size},'render_verified':False,'no_upstream_project_or_jobs_modified':True}
(DEST/'source_origins.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'copied_host':str(DEST),'original_timeline_sha256':sha(timeline),'our_package':proof['our_package']},ensure_ascii=False))

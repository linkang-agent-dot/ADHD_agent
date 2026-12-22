"""Preserve the prior host, add source-field checks for exact original effect scripts."""
import json,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';D=E/'宿主源码/v7_原VisualEffect';assert not D.exists();D.mkdir()
p=P/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8-sig');shutil.copyfile(p,D/'SsNativePlayer_before.cs')
def replace(old,new):
 global s
 assert s.count(old)==1,old[:100]
 s=s.replace(old,new)
replace('[Serializable] public class Request {','[Serializable] public class OriginalEffectExpected {public string path,className;public float duration,delay,simulateStartTime,speed;public Vector3 offset,rotation,scale;public bool autoPlay,autoDisable,autoDelete,updateLoopingOnAwake,loopingOnAwake;}\n [Serializable] public class Request {public OriginalEffectExpected[] originalEffects;')
replace('public List<string> originalSortingBindings=new List<string>();','public List<string> originalSortingBindings=new List<string>();public List<string> originalEffectBindings=new List<string>();')
old=next(line for line in s.splitlines() if 'bool SourceSortingInventoryMatches()' in line)
new='''  bool IsOriginalSorter(MonoBehaviour m){if(m==null)return false;var t=m.GetType();return t.Assembly.GetName().Name=="Assembly-CSharp-firstpass"&&(t.FullName=="NexgenDragon.RendererSortingLayerRecursiveModifier"||t.FullName=="NexgenDragon.RendererSortingLayerModifier");}
  bool IsOriginalEffect(MonoBehaviour m){if(m==null)return false;var t=m.GetType();return t.Assembly.GetName().Name=="Kingsgroup.NexgenDragonFramework.Runtime"&&(t.FullName=="NexgenDragon.ParticleVisualEffect"||t.FullName=="NexgenDragon.SimpleVisualEffect");}
  bool SourceSortingInventoryMatches(){var all=actor.GetComponentsInChildren<MonoBehaviour>(true);return all.All(m=>IsOriginalSorter(m)||IsOriginalEffect(m))&&all.Count(IsOriginalSorter)==cfg.expectedOriginalSorters&&all.Count(IsOriginalEffect)==(cfg.originalEffects==null?0:cfg.originalEffects.Length);}
  void CheckOriginalEffectBindings(){var all=actor.GetComponentsInChildren<MonoBehaviour>(true).Where(IsOriginalEffect).ToArray();foreach(var m in all){var t=m.GetType();var name=PathOf(m.transform);var matches=cfg.originalEffects.Where(e=>e.path==name&&e.className==t.FullName).ToArray();if(matches.Length!=1)throw new Exception("Original effect source identity mismatch "+name);var expected=matches[0];foreach(var f in typeof(OriginalEffectExpected).GetFields()){if(f.Name=="path"||f.Name=="className")continue;var original=t.GetField(f.Name);if(original==null||!object.Equals(original.GetValue(m),f.GetValue(expected)))throw new Exception("Original effect source field mismatch "+name+" / "+f.Name);}string proof=name+" | "+t.Assembly.GetName().Name+" | "+t.FullName+" | sourceFields="+JsonUtility.ToJson(expected)+" | no_added_lifecycle=true";if(!ev.originalEffectBindings.Contains(proof))ev.originalEffectBindings.Add(proof);}}
'''
replace(old,new)
replace('void CheckOriginalSortingBindings(){foreach(var m in actor.GetComponentsInChildren<MonoBehaviour>(true)){','void CheckOriginalSortingBindings(){CheckOriginalEffectBindings();foreach(var m in actor.GetComponentsInChildren<MonoBehaviour>(true).Where(IsOriginalSorter)){')
p.write_text(s,encoding='utf-8');shutil.copyfile(p,D/p.name)
p=P/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8-sig');shutil.copyfile(p,D/'SsNativeBuild_before.cs');assert s.count('outputs/v6r2')==2 and s.count('SsOriginalCapture_v6r2.apk')==1;s=s.replace('outputs/v6r2','outputs/v7').replace('SsOriginalCapture_v6r2.apk','SsOriginalCapture_v7.apk').replace('bundleVersion="0.6.1"','bundleVersion="0.7"').replace('bundleVersionCode=7','bundleVersionCode=8');p.write_text(s,encoding='utf-8');shutil.copyfile(p,D/p.name)
p=E/'build_ss_host_v6r2.ps1';s=p.read_text(encoding='utf-8-sig');assert 'v6r2' in s;s=s.replace('v6r2','v7');(E/'build_ss_host_v7.ps1').write_text(s,encoding='utf-8-sig')
print(json.dumps({'staged':str(D),'new_original_assembly':'Kingsgroup.NexgenDragonFramework.Runtime','scope':'Exact source VisualEffect serialization, original Simple native RET/true bodies, original Particle player branch; editor core explicitly unsupported. No new lifecycle or autoplay, no source bundles modified.'},ensure_ascii=False))

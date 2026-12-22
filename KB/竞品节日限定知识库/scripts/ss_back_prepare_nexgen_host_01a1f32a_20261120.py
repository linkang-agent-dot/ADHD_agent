"""Prepare asset-free Android host with audited original Nexgen runtime API semantics."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');F=U/'原生输入/ss_bulk_004_v4/runtime-source';P=E/'UnityProjectNexgenR1';assert not P.exists();assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=10*2**30
for folder in ('Assets/Preview','Assets/Editor','Assets/Nexgen','Packages','ProjectSettings','outputs','Temp'):(P/folder).mkdir(parents=True,exist_ok=True)
for name in ('manifest.json',):shutil.copyfile(U/'UnityProject/Packages'/name,P/'Packages'/name)
for name in ('ProjectVersion.txt','TagManager.asset'):shutil.copyfile(U/'UnityProject/ProjectSettings'/name,P/'ProjectSettings'/name)
for name in ('SsNativePlayer.cs','SsNativePipelineAsset.cs'):shutil.copyfile(F/name,P/'Assets/Preview'/name)
code=(F/'SsNativeBuild.cs').read_text(encoding='utf-8');old='E:\\CompetitorRender\\SSCity_01a1f316_20261120\\UnityProject';assert code.count(old)==1;code=code.replace(old,str(P));(P/'Assets/Editor/SsNativeBuild.cs').write_text(code,encoding='utf-8')
player=P/'Assets/Preview/SsNativePlayer.cs';code=player.read_text(encoding='utf-8');anchor='public bool capture;public Vector3 cameraEuler;';assert code.count(anchor)==1;code=code.replace(anchor,'public bool capture;public Vector3 cameraEuler;public string[] expectedScripts;')
old='if(ev.missingScripts!=0||actor.GetComponentsInChildren<MonoBehaviour>(true).Length!=0||';assert code.count(old)==1;code=code.replace(old,'ValidateOriginalScripts();if(ev.missingScripts!=0||')
anchor='  void CheckMaterials()';assert code.count(anchor)==1;validation='''  void ValidateOriginalScripts(){
   var scripts=actor.GetComponentsInChildren<MonoBehaviour>(true);
   if(scripts.Any(s=>s==null))throw new Exception("Missing original script");
   var actual=scripts.Select(s=>s.GetType().Assembly.GetName().Name+"::"+s.GetType().FullName).OrderBy(s=>s).ToArray();
   var expected=(cfg.expectedScripts??new string[0]).OrderBy(s=>s).ToArray();
   if(!actual.SequenceEqual(expected))throw new Exception("Original script identity/count mismatch: "+String.Join(",",actual));
   foreach(var s in scripts)if(s.GetType().Assembly.GetName().Name!="Kingsgroup.NexgenDragonFramework.Runtime"||(s.GetType().FullName!="NexgenDragon.ParticleVisualEffect"&&s.GetType().FullName!="NexgenDragon.SimpleVisualEffect"))throw new Exception("Unrestored original script: "+s.GetType().FullName);
   if(!Application.isPlaying)throw new Exception("Only original Android PlayerCore execution is qualified; EditorCore is not restored");
  }
''';code=code.replace(anchor,validation+anchor);player.write_text(code,encoding='utf-8')
(P/'Assets/Nexgen/Kingsgroup.NexgenDragonFramework.Runtime.asmdef').write_text(json.dumps({'name':'Kingsgroup.NexgenDragonFramework.Runtime','autoReferenced':True},indent=2),encoding='utf-8')
(P/'Assets/Nexgen/OriginalVisualEffects.cs').write_text('''// Original Android semantics transcribed from SS1.27.200 ARM64; see outputs/semantic-source.json.
// No Awake/Start/OnEnable hooks are added: those methods do not exist on these original types.
using System;
using System.Collections.Generic;
using UnityEngine;
namespace NexgenDragon {
 public interface IAttachable { GameObject gameObject{get;} void Attach(Transform parent); }
 public abstract class VisualEffect:MonoBehaviour,IAttachable {
  public float duration=-1,delay,simulateStartTime,speed=1;
  public Vector3 offset,rotation,scale=Vector3.one;
  public bool autoPlay,autoDisable,autoDelete,updateLoopingOnAwake,loopingOnAwake;
  public void Attach(Transform parent){var t=transform;t.SetParent(parent,false);t.localPosition=offset;t.localRotation=Quaternion.Euler(rotation);t.localScale=scale;}
  GameObject IAttachable.gameObject{get{return gameObject;}}
  public abstract void Play();public abstract void Stop();public abstract void Simulate(float dt);public abstract void SetLooping(bool loop);public abstract void UpdateSpeed(float speed);public abstract bool IsPlaying();
 }
 public interface IParticleVisualEffectCore {void Play(ParticleVisualEffect effect);void Stop(ParticleVisualEffect effect);void Simulate(ParticleVisualEffect effect,float dt);void SetLooping(ParticleVisualEffect effect,bool loop);void SetSpeed(ParticleVisualEffect effect,float speed);}
 public class ParticleVisualEffectCorePlayer:IParticleVisualEffectCore {
  public void Play(ParticleVisualEffect effect){if(!effect)return;foreach(var ps in effect.ParticleSystems){ps.Simulate(effect.simulateStartTime,false,true);ps.Play(false);}}
  public void Stop(ParticleVisualEffect effect){if(!effect)return;foreach(var ps in effect.ParticleSystems)ps.Stop(false);}
  public void Simulate(ParticleVisualEffect effect,float dt){if(!effect)return;foreach(var ps in effect.ParticleSystems){var main=ps.main;main.simulationSpeed=effect.speed;}}
  public void SetLooping(ParticleVisualEffect effect,bool loop){if(!effect)return;foreach(var ps in effect.ParticleSystems){var main=ps.main;main.loop=loop;}}
  public void SetSpeed(ParticleVisualEffect effect,float speed){if(!effect)return;foreach(var ps in effect.ParticleSystems){var main=ps.main;main.simulationSpeed=effect.speed;}}
 }
 public class ParticleVisualEffect:VisualEffect {
  private IParticleVisualEffectCore _playerEffectCore;
  private readonly List<ParticleSystem> _particleSystems=new List<ParticleSystem>();
  public List<ParticleSystem> ParticleSystems{get{return _particleSystems;}}
  private void InitOnce(){if(_playerEffectCore==null){if(!Application.isPlaying)throw new NotSupportedException("Original EditorCore is outside this Android capture scope");_playerEffectCore=new ParticleVisualEffectCorePlayer();}if(_particleSystems.Count==0)GetComponentsInChildren(true,_particleSystems);}
  public override void Play(){InitOnce();_playerEffectCore.Play(this);}
  public override void Stop(){InitOnce();_playerEffectCore.Stop(this);}
  public override void Simulate(float dt){InitOnce();_playerEffectCore.Simulate(this,dt);}
  public override void SetLooping(bool loop){InitOnce();_playerEffectCore.SetLooping(this,loop);}
  public override void UpdateSpeed(float speed){InitOnce();_playerEffectCore.SetSpeed(this,speed);}
  public override bool IsPlaying(){foreach(var ps in _particleSystems)if(ps.isPlaying)return true;return false;}
 }
 public class SimpleVisualEffect:VisualEffect {
  // These API bodies are RET in the original ARM64; preserving them is not a guessed empty shim.
  public override void Play(){} public override void Stop(){} public override void Simulate(float dt){} public override void SetLooping(bool loop){} public override void UpdateSpeed(float speed){}
  public override bool IsPlaying(){return true;}
 }
}
''',encoding='utf-8')
(P/'Assets/link.xml').write_text('<linker><assembly fullname="Assembly-CSharp" preserve="all"/><assembly fullname="Kingsgroup.NexgenDragonFramework.Runtime" preserve="all"/><assembly fullname="UnityEngine.ParticleSystemModule" preserve="all"/><assembly fullname="UnityEngine.AnimationModule" preserve="all"/><assembly fullname="UnityEngine.SpriteMaskModule" preserve="all"/></linker>',encoding='utf-8')
launch=(U/'build_ss_host.ps1').read_text(encoding='utf-8-sig');old='E:\\CompetitorRender\\SSCity_01a1f316_20261120\\UnityProject';assert old in launch;launch=launch.replace(old,str(P)).replace('E:\\CompetitorRender\\SSCity_01a1f316_20261120\\',str(E)+'\\');(E/'build_ss_nexgen_r1.ps1').write_text(launch,encoding='utf-8-sig')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();sources=E/'原脚本证据/Night与排序_原调用链.json';semantic={'at':datetime.now().astimezone().isoformat(),'method_evidence':str(sources),'method_evidence_sha256':sha(sources),'original_native_library_sha256':json.loads(sources.read_text(encoding='utf-8'))['source_library_sha256'],'original_frozen_v4_runtime':str(F),'original_frozen_player_sha256':sha(F/'SsNativePlayer.cs'),'changes':'Only restore exact Particle/SimpleVisualEffect original Android classes and validate exact request script identity/count. Original camera/pipeline/PS/materials/clock unchanged. No source component removed; no lifecycle Play call added. EditorCore not restored and explicitly rejected.','original_quirks_preserved':['SimpleVisualEffect.IsPlaying returns true','Particle.IsPlaying does not call InitOnce','CorePlayer.Simulate ignores dt and writes effect.speed to simulationSpeed','CorePlayer.SetSpeed writes effect.speed, not supplied parameter','Base defaults duration=-1,speed=1,offset/rotation=zero,scale=one,boolean fields=false'],'source_files':{str(p.relative_to(P)):sha(p) for p in (P/'Assets').rglob('*') if p.is_file()}}
(P/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8');(P/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'ss_nexgen_r1','project':str(P),'asset_free':True,'APK_installed':False,'capture_started':False,'source_semantics':str(P/'outputs/semantic-source.json')},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(P),'launcher':str(E/'build_ss_nexgen_r1.ps1'),'semantic_source':str(P/'outputs/semantic-source.json'),'APK_installed':False},ensure_ascii=False))

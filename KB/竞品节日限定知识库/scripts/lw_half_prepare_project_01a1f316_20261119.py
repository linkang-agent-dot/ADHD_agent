"""Small isolated clone of the validated native-pass host; original Timeline DLL.

No Library/Gradle/Packages clone and no edits to the first-half project.
"""
import hashlib,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent
S=R/'scripts/lw_city_original_preview'
D=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\half_01a1f316')
P=Path(r'D:\CompetitorRender\LWCityHalf_01a1f316_20261119')
OWN=R/'scripts/lw_city_half_01a1f316';OWN.mkdir(exist_ok=True)
assert not P.exists(),'Do not overwrite a project snapshot'
assert shutil.disk_usage('D:/').free>=5*2**30
source=Path(r'D:\CompetitorRender\LWCity_20261119')
(P/'Assets/OriginalPreview').mkdir(parents=True);(P/'Assets/Editor').mkdir();(P/'Assets/Plugins').mkdir();(P/'Packages').mkdir();(P/'outputs').mkdir();(P/'Temp').mkdir()
shutil.copytree(source/'ProjectSettings',P/'ProjectSettings')
manifest=json.loads((source/'Packages/manifest.json').read_text(encoding='utf-8'))
manifest['dependencies']={k:v for k,v in manifest['dependencies'].items() if k.startswith('com.unity.modules.')}
(P/'Packages/manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
code=(S/'LwCityPlayer.cs').read_text(encoding='utf-8')
def replace(old,new):
 global code
 assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
replace('public int fps=12, resolution=640,expectedParticles,width,height;', 'public int fps=12, resolution=640,expectedParticles,width,height,expectedAnimators,expectedDirectors,expectedManualLODCount;')
replace('public int loaded, particles, animators, directors, missingScripts,replayedLODObjects,framesWritten,preflightFrames,outputWidth,outputHeight;', 'public int loaded, particles, animators, directors, missingScripts,replayedLODObjects,framesWritten,preflightFrames,outputWidth,outputHeight;public string timelineAssetType,timelinePlaybackState,timelineWrap;public double timelineDuration;public bool timelinePlaying;')
replace('&&ev.animators==0&&ev.directors==0;','&&ev.animators==cfg.expectedAnimators&&ev.directors==cfg.expectedDirectors;')
replace('if(ev.animators!=0||ev.directors!=0)throw new Exception("This native emitter capture revision does not replace Animator/Timeline; use exact playback adapter first");','ValidateOriginalTimeline();if(ev.missingScripts!=cfg.expectedManualLODCount)throw new Exception("Unrestored non-LOD source scripts: "+ev.missingScripts);')
replace('cfg.originalScripts.Any(x=>x!="SceneLODEffect")','cfg.originalScripts.Any(x=>x!="SceneLODEffect"&&x!="ParticleRenderAdjuster"&&x!="TrailRenderAdjuster"&&x!="ObjectScalePasser"&&x!="ShadowLODComponent")')
replace('var primary=At(cfg.primaryParticlePath).GetComponent<ParticleSystem>();if(primary==null||!primary.main.loop||primary.main.duration<=0||primary.main.duration>120){Fail("Unreviewed framing emitter");yield break;}\n   int frames=Mathf.CeilToInt(primary.main.duration*cfg.fps);', 'double sourcePeriod=0;try{sourcePeriod=ValidateOriginalTimeline();}catch(Exception ex){Fail(ex.ToString());yield break;}\n   int frames=(int)Math.Ceiling(sourcePeriod*cfg.fps);')
replace('try{var primary=At(cfg.primaryParticlePath).GetComponent<ParticleSystem>();if(primary==null||!primary.main.loop)throw new Exception("No original looping primary emitter");period=primary.main.duration;if(period<=0||period>120)throw new Exception("Unreviewed source primary duration");ev.primarySourceDuration=period;ev.diagnosticOnly=false;valid=true;}', 'try{period=(float)ValidateOriginalTimeline();ev.primarySourceDuration=period;ev.diagnosticOnly=false;valid=true;}')
replace('one_original_primary_emitter_loop_with_native_attached_particles','one_original_timeline_interval_with_native_animation_and_particles')
replace('void Save(){ev.pipelineShaderTag=', 'void Save(){if(actor!=null){var d=actor.GetComponentInChildren<PlayableDirector>(true);if(d!=null){ev.timelinePlaybackState=d.state.ToString();ev.timelinePlaying=d.state==PlayState.Playing;}}ev.pipelineShaderTag=')
replace('  void Capture(string name){', '''  double ValidateOriginalTimeline(){
   var directors=actor.GetComponentsInChildren<PlayableDirector>(true);if(directors.Length!=cfg.expectedDirectors||directors.Length!=1)throw new Exception("Unreviewed director topology");
   var d=directors[0];if(d.playableAsset==null)throw new Exception("Original Timeline playable asset did not bind");
   ev.timelineAssetType=d.playableAsset.GetType().AssemblyQualifiedName;ev.timelineDuration=d.duration;ev.timelineWrap=d.extrapolationMode.ToString();
   if(d.playableAsset.GetType().Assembly.GetName().Name!="Unity.Timeline")throw new Exception("Wrong Timeline runtime assembly");
   if(!d.playOnAwake||d.extrapolationMode!=DirectorWrapMode.Loop)throw new Exception("Original director does not auto-loop; no invented playback");
   if(double.IsNaN(d.duration)||double.IsInfinity(d.duration)||d.duration<=0||d.duration>120)throw new Exception("Unreviewed original Timeline duration");
   return d.duration;
  }
  void Capture(string name){''')
(OWN/'LwCityPlayer.cs').write_text(code,encoding='utf-8');shutil.copyfile(OWN/'LwCityPlayer.cs',P/'Assets/OriginalPreview/LwCityPlayer.cs')
shutil.copyfile(S/'LwNativePipelineAsset.cs',OWN/'LwNativePipelineAsset.cs');shutil.copyfile(OWN/'LwNativePipelineAsset.cs',P/'Assets/OriginalPreview/LwNativePipelineAsset.cs')
build=(S/'LwCityBuild.cs').read_text(encoding='utf-8').replace(r'D:\CompetitorRender\LWCity_20261119',str(P)).replace('com.tap4fun.lwcityoriginal','com.tap4fun.lwcityhalf01a1f316')
(OWN/'LwCityBuild.cs').write_text(build,encoding='utf-8');shutil.copyfile(OWN/'LwCityBuild.cs',P/'Assets/Editor/LwCityBuild.cs')
for name in ['ParticleRenderAdjuster','TrailRenderAdjuster','ObjectScalePasser','ShadowLODComponent']:
 text=(D/'decompiled'/(name+'.cs')).read_text(encoding='utf-8')
 if name in ['ParticleRenderAdjuster','TrailRenderAdjuster']:
  assert 'MonoBehaviourWrapped' in text and 'base.Transform' in text
  text=text.replace('using BitBenderGames;','').replace('MonoBehaviourWrapped','MonoBehaviour').replace('base.Transform','base.transform')
 (OWN/(name+'.cs')).write_text(text,encoding='utf-8');shutil.copyfile(OWN/(name+'.cs'),P/'Assets/OriginalPreview'/(name+'.cs'))
shutil.copyfile(D/'Unity.Timeline.dll',P/'Assets/Plugins/Unity.Timeline.dll')
(P/'Assets/link.xml').write_text('<linker><assembly fullname="Assembly-CSharp" preserve="all"/><assembly fullname="Unity.Timeline" preserve="all"/></linker>',encoding='utf-8')
receipt={'project':str(P),'original_project_untouched':str(source),'source':'Original Timeline DLL from cached APK; original custom script methods decompiled from exact original Assembly-CSharp','timeline_original_sha256':hashlib.sha256((D/'Unity.Timeline.dll').read_bytes()).hexdigest(),'wrapper_adaptation':'Particle/TrailRenderAdjuster wrapper Transform getter -> MonoBehaviour.transform only; serialized fields and method logic unchanged','LOD_scope':'same source CIL LOD0 manual replay as first-half validated player; missing SceneLODEffect expected and counted, other missing components rejected','camera_euler':[45,0,0],'FOV':10,'background_rgb':[85,97,111],'Library_or_Gradle_copied':False,'new_Editor_installed':False,'source_files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OWN.glob('*.cs')}}
(P/'outputs/source-preparation.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False)[:2100])

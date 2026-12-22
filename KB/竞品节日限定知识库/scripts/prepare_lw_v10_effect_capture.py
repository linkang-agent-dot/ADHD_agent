"""Extend owned native host; preserve v9 and byte-exact original effect class."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
KB=ROOT/'scripts/lw_city_original_preview'
PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119')
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night')
archive=ROOT/'美术资产/交付暂存/A主城_20261119/原宿主V9_2336'
assert not archive.exists();archive.mkdir()
for p in [*KB.glob('*.cs'),*(KB/'original_runtime').glob('*.cs')]:shutil.copyfile(p,archive/p.name)
source=BASE/'decompiled_city_effect_v10/WorldBuildingAniEffect.decompiled.cs'
for dest in [KB/'original_runtime/WorldBuildingAniEffect.cs',PROJECT/'Assets/OriginalRuntime/WorldBuildingAniEffect.cs']:
    assert not dest.exists();shutil.copyfile(source,dest)
player=KB/'LwCityPlayer.cs';text=player.read_text(encoding='utf-8')
replacements={
 'expectedSimpleAnimations,expectedAnimators;':'expectedSimpleAnimations,expectedAnimators,expectedWorldEffects; public float cameraPadding=1.25f;',
 'simpleAnimations,requiredAnimatorsAdded;':'simpleAnimations,requiredAnimatorsAdded,worldEffects;',
 'ev.simpleAnimations=actor.GetComponentsInChildren<SimpleAnimation>(true).Length;':'ev.simpleAnimations=actor.GetComponentsInChildren<SimpleAnimation>(true).Length;ev.worldEffects=actor.GetComponentsInChildren<WorldBuildingAniEffect>(true).Length;',
 '&&animatorSupported&&ev.directors==0;':'&&animatorSupported&&ev.directors==0&&ev.worldEffects==cfg.expectedWorldEffects;',
 'x=="SimpleAnimation")))':'(x=="SimpleAnimation"||x=="WorldBuildingAniEffect"))))',
 'distance*1.25f':'distance*Mathf.Max(1.25f,cfg.cameraPadding)',
 'foreach(var state in OriginalAnimatorStates())period=Mathf.Max(period,state.length);}':'foreach(var state in OriginalAnimatorStates())period=Mathf.Max(period,state.length);foreach(var ps in actor.GetComponentsInChildren<ParticleSystem>(true)){var main=ps.main;if(main.duration>0&&main.duration<=120)period=Mathf.Max(period,main.duration);}float defaultLoop=states.Where(x=>x.loop).Select(x=>x.length/Mathf.Abs(x.speed)).DefaultIfEmpty(0).Max();if(defaultLoop>0)period=Mathf.Ceil((period-.00001f)/defaultLoop)*defaultLoop;}'
}
for old,new in replacements.items():
    assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new)
for p in [player,PROJECT/'Assets/OriginalPreview/LwCityPlayer.cs']:p.write_text(text,encoding='utf-8',newline='')
proof={'scope':'v10 original WorldBuildingAniEffect clone, exact decompiler output; no semantic edits; native finite emitter interval and source Default-loop span, original9999s stream retained, no strict particle phase-return claim',
 'source':str(source),'runtime_name':'WorldBuildingAniEffect.cs','sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'render_verified':False,'previous_host':str(archive)}
(BASE/'world_effect_source_restore.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(proof,ensure_ascii=False))

"""D-only native input for legacy-clock comparison; source assets unchanged, only original preflight clock restored."""
import argparse,json,hashlib,shutil
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['prepare','attach']);a=ap.parse_args()
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');target=D/'冲刺准备_原PNG恢复16024_R3';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if a.mode=='prepare':
 assert not target.exists() and shutil.disk_usage('D:/').free>6*2**30;target.mkdir();stage=read(D/'冲刺准备_原PNG恢复16024/sample_stage.json');row=stage['records'][0];source=Path(row['input']);inp=target/'native_inputs/16024'
 shutil.copytree(source,inp,ignore=shutil.ignore_patterns('LwCityOriginal.apk','input.json'))
 old_probe=read(Path('D:/CompetitorRender_fromE/LWFront_01a1f32a_20261119/原AWM作业/20261119-203919-57e21b/out/16024/cycle/probe.json'));assert old_probe['preflightFrames']==388
 cycle=inp/'requests/16024-cycle.json';cfg=read(cycle);assert cfg['fixedComparisonCamera'];cfg['comparisonPreflightFrames']=old_probe['preflightFrames'];cycle.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
 for b in cfg['bundles']:assert sha(inp/'original-bundles'/b['file'])==b['sha256']
 row['input']=str(inp);row['changes'].append('Capture adapter waits original388 native preflight frames; original automatic Simple/Timeline clock, no seek/Play')
 stage.update(at=datetime.now().astimezone().isoformat(),comparison_original_preflight_frames=388,legacy_source_components_modified=False,previous_insufficient_preroll_job='20261120-095544-447d8f')
 (target/'sample_stage.json').write_text(json.dumps(stage,ensure_ascii=False,indent=2),encoding='utf-8');(target/'jobs.json').write_text('{"jobs":{}}',encoding='utf-8')
 print(json.dumps({'batch':str(target),'original_preflight_frames':388,'bundles_unchanged':len(cfg['bundles'])}));raise SystemExit()
out=D/'UnityProjectOriginalPreroll/outputs_r2';assert read(out/'build-result.json')=={'result':'Succeeded','errors':0} and read(out/'android-process-result.json')['exitCode']==0
assert read(out/'ndk-preferences-before.json')==read(out/'ndk-preferences-after.json')
prep=read(out/'source_preparation.json');assert all(sha(D/'UnityProjectOriginalPreroll'/r['relative'])==r['sha256'] for r in prep['original_component_files_unchanged'])
apk=out/'LwCityOriginal.apk';inp=target/'native_inputs/16024';assert not (inp/'LwCityOriginal.apk').exists();shutil.copyfile(apk,inp/'LwCityOriginal.apk')
(inp/'input.json').write_text(json.dumps({'package':'com.tap4fun.lwlight01a1f6a7','revision':'V28-original-preflight-clock','sha256':sha(apk)},indent=2),encoding='utf-8')
print(json.dumps({'attached':'16024','apk_SHA256':sha(apk),'original_game_component_files_unchanged':len(prep['original_component_files_unchanged']),'NDK_restored':True}))

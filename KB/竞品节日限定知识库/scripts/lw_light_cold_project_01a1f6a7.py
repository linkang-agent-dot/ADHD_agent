"""Diagnose copied Unity import-cache binding with a fresh own project, retaining both failed attempts."""
import json,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');P=E/'UnityProject';Q=E/'UnityProjectCold';assert P.is_dir() and not Q.exists();assert shutil.disk_usage('D:/').free>=5*2**30
archive=E/'failed_build_02';archive.mkdir()
for name in ['android-original-build.log','android-process-result.json']:
    shutil.copyfile(P/'outputs'/name,archive/name)
for name in ['Assets','Packages','ProjectSettings','.android','.gradle']:shutil.copytree(P/name,Q/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir()
build=Q/'Assets/Editor/LwCityBuild.cs';s=build.read_text(encoding='utf-8');assert str(P).replace('/','\\') in s;build.write_text(s.replace(str(P).replace('/','\\'),str(Q).replace('/','\\')),encoding='utf-8')
launcher=(E/'build_lw_light.ps1').read_text(encoding='utf-8-sig');assert str(P).replace('/','\\') in launcher;(E/'build_lw_light_cold.ps1').write_text(launcher.replace(str(P).replace('/','\\'),str(Q).replace('/','\\')),encoding='utf-8-sig')
shutil.copyfile(P/'outputs/android-prepared.json',Q/'outputs/android-prepared.json')
(E/'cold_project_diagnostic.json').write_text(json.dumps({'retained_failed_project':str(P),'new_project':str(Q),'library_copied':False,'reason':'Two builds compiled the class but MonoScript.GetClass returned null with copied import cache. Fresh import tests that cache hypothesis without modifying original runtime logic or upstream project.'},indent=2),encoding='utf-8')
print(str(E/'build_lw_light_cold.ps1'))

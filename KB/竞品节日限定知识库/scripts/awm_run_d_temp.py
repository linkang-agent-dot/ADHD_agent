"""Run a plain D-cache AWM input with child-only TEMP/TMP on D; no global changes."""
import os,subprocess,sys
from pathlib import Path
argv=sys.argv[1:]
assert '--dir' in argv and '--no-git' in argv
source=Path(argv[argv.index('--dir')+1]).resolve()
owned_inputs=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\交付暂存\A主城_20261119\原AWM输入').resolve()
owned_e_inputs=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入').resolve()
assert source.is_relative_to(Path('D:/gamelab_cache').resolve()) or source.is_relative_to(owned_inputs) or source.is_relative_to(owned_e_inputs)
task_temp=Path('D:/gamelab_cache/_awm/_temp');task_temp.mkdir(parents=True,exist_ok=True)
task_env=dict(os.environ);task_env['TEMP']=str(task_temp);task_env['TMP']=str(task_temp)
awm=str(Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe')
result=subprocess.run([awm,'run',*argv],env=task_env)
raise SystemExit(result.returncode)

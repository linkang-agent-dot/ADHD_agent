"""Submit only own SS back-half inputs, using child-only D TEMP."""
import os,subprocess,sys
from pathlib import Path
argv=sys.argv[1:];assert '--dir' in argv and '--no-git' in argv
source=Path(argv[argv.index('--dir')+1]).resolve();assert source.is_relative_to(Path('E:/CompetitorRender/SSBack_01a1f32a_20261120').resolve())
task_temp=Path('D:/gamelab_cache/_awm/_temp');task_temp.mkdir(parents=True,exist_ok=True)
task_env=dict(os.environ,TEMP=str(task_temp),TMP=str(task_temp))
raise SystemExit(subprocess.run([str(Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe'),'run',*argv],env=task_env).returncode)

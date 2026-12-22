"""C-stage only: bounded owned LW input and child TEMP, never sync the whole delivery."""
import os,sys,subprocess
from pathlib import Path
argv=sys.argv[1:];assert '--dir' in argv and '--no-git' in argv
root=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316/原生输入'
source=Path(argv[argv.index('--dir')+1]).resolve()
e_root=Path('E:/CompetitorRender/LWHalf_01a1f316_20261120/原生输入')
front_root=Path('E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120/原生输入')
assert source.parent in (root.resolve(),e_root.resolve(),front_root.resolve()) and source.name.startswith('lw_half_01a1f316_')
assert (source/'batch.json').is_file() and (source/'input.json').is_file()
temp=source.parent/'_temp';temp.mkdir(exist_ok=True);env=dict(os.environ);env.update(TEMP=str(temp),TMP=str(temp))
awm=Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe'
raise SystemExit(subprocess.run([str(awm),'run',*argv],env=env).returncode)

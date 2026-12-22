import runpy,sys
from pathlib import Path
import runtime_session4
script=Path(__file__).parents[1]/'海域藏品入口修复_1345/wait_runtime.py'
sys.argv=[str(script),*sys.argv[1:]]
runpy.run_path(str(script),run_name='__main__')

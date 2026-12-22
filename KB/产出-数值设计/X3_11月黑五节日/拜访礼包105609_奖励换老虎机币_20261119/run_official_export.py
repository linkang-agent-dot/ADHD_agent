"""Run the worktree's full official exporter with all outputs isolated."""
from pathlib import Path
import os,sys
label=sys.argv[1]
assert label in {'df','dev'}
W=Path(fr'D:\X3Worktrees\visit105609-{label}-20261119')
D=Path(fr'D:\X3Export\visit105609-{label}-20261119')
D.mkdir(parents=True,exist_ok=True)
T=W/'gdconfig/Tools/table_exporter'
os.chdir(T)
os.environ['X3_CLIENT_ROOT']=str(W/'client')
sys.path.insert(0,str(T))
import ExportTable,Const
Const.OUTPUT_TABLE_CFG_I18N_PARTIAL=str(D/'CfgProtoTextEx.cs')
Const.OUTPUT_DEPEND_RES_FILE_PATH=str(D/'tableResInfo.txt')
ExportTable.export_tables(str(D/'official_export'),str(W/'gdconfig/tsv'),[])

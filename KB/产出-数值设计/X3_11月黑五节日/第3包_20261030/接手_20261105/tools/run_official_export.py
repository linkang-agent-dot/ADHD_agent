"""Call the untouched official full exporter in this task WT; outputs stay on D:."""
from pathlib import Path
import os,sys
W=Path(os.environ.get('X3_SLOT_REPLAY_WT','D:/X3Worktrees/bf-slot-df-20261105'))
D=Path('D:/X3Export/slot-df-20261105')/(sys.argv[1] if len(sys.argv)>1 else 'attempt1')
T=W/'gdconfig/Tools/table_exporter'
assert not D.exists(),'Use a new attempt path instead of overwriting previous evidence'
D.mkdir(parents=True)
os.chdir(T);os.environ['X3_CLIENT_ROOT']=str(W/'client');sys.path.insert(0,str(T))
import ExportTable,Const
Const.OUTPUT_TABLE_CFG_I18N_PARTIAL=str(D/'CfgProtoTextEx.cs')
Const.OUTPUT_DEPEND_RES_FILE_PATH=str(D/'tableResInfo.txt')
ExportTable.export_tables(str(D/'official_export'),str(W/'gdconfig/tsv'),[])
print('TASK_EXPORT_FINISHED '+str(D))

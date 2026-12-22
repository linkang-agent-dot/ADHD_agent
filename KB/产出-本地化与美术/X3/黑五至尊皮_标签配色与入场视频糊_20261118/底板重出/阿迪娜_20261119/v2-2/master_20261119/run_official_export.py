from pathlib import Path
import os,sys
W=Path(r'D:\X3Worktrees\adina-plate-master-20261119');D=Path(r'D:\X3Export\adina-plate-master-20261119');T=W/'gdconfig/Tools/table_exporter'
D.mkdir(parents=True,exist_ok=True);os.chdir(T);sys.path.insert(0,str(T));os.environ['X3_CLIENT_ROOT']=str(W/'client')
import ExportTable,Const
Const.OUTPUT_TABLE_CFG_I18N_PARTIAL=str(D/'CfgProtoTextEx.cs');Const.OUTPUT_DEPEND_RES_FILE_PATH=str(D/'tableResInfo.txt')
ExportTable.export_tables(str(D/'official_export'),str(W/'gdconfig/tsv'),[])

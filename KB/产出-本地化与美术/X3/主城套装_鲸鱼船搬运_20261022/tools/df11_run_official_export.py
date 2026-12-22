from pathlib import Path
import os, sys
W = Path(r"D:\X3Worktrees\whale-suit-df11-20261104")
D = Path(r"D:\X3Export\whale-suit-df11-20261104")
T = W / "gdconfig/Tools/table_exporter"
os.chdir(T)
os.environ['X3_CLIENT_ROOT'] = str(W / 'client')
sys.path.insert(0, str(T))
import ExportTable, Const
Const.OUTPUT_TABLE_CFG_I18N_PARTIAL = str(D / "CfgProtoTextEx.cs")
Const.OUTPUT_DEPEND_RES_FILE_PATH = str(D / "tableResInfo.txt")
ExportTable.export_tables(str(D / "official_export"), str(W / "gdconfig/tsv"), [])

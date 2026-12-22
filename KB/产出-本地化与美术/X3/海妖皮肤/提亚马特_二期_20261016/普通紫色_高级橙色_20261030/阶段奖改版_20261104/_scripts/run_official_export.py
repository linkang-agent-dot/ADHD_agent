from pathlib import Path
import os,sys
W=Path(r"C:\x3p-wt-siren-stage-v2-20261104")
D=Path(r"C:\x3p-export-siren-stage-v2")
T=W/"gdconfig/Tools/table_exporter"
os.chdir(T)
# 素材校验只读本WT的稀疏client（DisplayKey/会所视频/遮罩已检出，同df11）
os.environ['X3_CLIENT_ROOT']=str(W/"client")
sys.path.insert(0,str(T))
import ExportTable,Const
Const.OUTPUT_TABLE_CFG_I18N_PARTIAL=str(D/"CfgProtoTextEx.cs")
Const.OUTPUT_DEPEND_RES_FILE_PATH=str(D/"tableResInfo.txt")
ExportTable.export_tables(str(D/"official_export"),str(W/"gdconfig/tsv"),[])

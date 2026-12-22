"""dev目标最新基线的完整官方导表，不灌入共享客户端。"""
from pathlib import Path
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
worktree = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(r"C:\x3p-wt-daily-recharge-dev-20261111")
output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\X3Export\daily-recharge-dev-20261111")
exporter = worktree / "gdconfig/Tools/table_exporter"
output.mkdir(parents=True, exist_ok=True)
assert not (output / "official_export").exists(), "保留旧证据，新轮次请使用新目录"
os.environ["X3_CLIENT_ROOT"] = str(worktree / "client")
os.chdir(exporter)
sys.path.insert(0, str(exporter))
import Const
import ExportTable

Const.OUTPUT_TABLE_CFG_I18N_PARTIAL = str(output / "CfgProtoTextEx.cs")
Const.OUTPUT_DEPEND_RES_FILE_PATH = str(output / "tableResInfo.txt")
ExportTable.export_tables(str(output / "official_export"), str(worktree / "gdconfig/tsv"), [])

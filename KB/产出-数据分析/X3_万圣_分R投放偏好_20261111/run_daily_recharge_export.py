"""仅本人WT完整导表；所有生成产物写独立D盘目录，不灌共享Unity。"""
from pathlib import Path
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
worktree = Path(r"C:\x3p-wt-daily-recharge-20261111")
output = Path(r"D:\X3Export\daily-recharge-20261111")
exporter = worktree / "gdconfig/Tools/table_exporter"
output.mkdir(parents=True, exist_ok=True)
assert not (output / "official_export").exists(), "导出目录已存在；新一轮请使用新路径，不删除旧证据"
os.environ["X3_CLIENT_ROOT"] = str(worktree / "client")
os.chdir(exporter)
sys.path.insert(0, str(exporter))
import Const
import ExportTable

Const.OUTPUT_TABLE_CFG_I18N_PARTIAL = str(output / "CfgProtoTextEx.cs")
Const.OUTPUT_DEPEND_RES_FILE_PATH = str(output / "tableResInfo.txt")
ExportTable.export_tables(str(output / "official_export"), str(worktree / "gdconfig/tsv"), [])

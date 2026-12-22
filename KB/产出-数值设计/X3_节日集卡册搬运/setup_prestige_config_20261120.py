"""Append disabled Prestige schema in the isolated feature worktree, then export locally."""
import csv
import io
import os
from pathlib import Path
import sys
import subprocess

work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
target = work / 'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv'
rows = list(csv.reader(io.StringIO(target.read_text(encoding='utf-8')), delimiter='\t'))
columns = [
    ['cs', 'int', '', '续册开关：0关闭；1开启。待用户定，仅节日册建议开启', '续册开关', 'PrestigeOpen'],
    ['cs', 'int', '', '含首轮的最大轮数，0未定；建议2，待用户定', '续册轮数上限', 'PrestigeMaxRounds'],
    ['cs', 'int[]', '', '第2轮起整本奖励GID列表，索引0对应第2轮；递增幅度待用户定', '续轮整本奖', 'PrestigeBookRewards'],
]
base = subprocess.run(['git', '-C', str(work), 'show',
    'c9f29fb577bb39ccaa5570e15187ce86cdddbcb5:gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv'],
    check=True, capture_output=True).stdout.decode('utf-8')
original_rows = list(csv.reader(io.StringIO(base), delimiter='\t'))
assert [row[:16] for row in rows] == original_rows, 'Unexpected change in existing fields; do not overwrite.'
physical = base.splitlines()
reader = csv.reader(io.StringIO(base), delimiter='\t')
header_ends = []
for index in range(6):
    next(reader)
    header_ends.append(reader.line_num - 1)
for index, line_no in enumerate(header_ends):
    physical[line_no] += '\t' + '\t'.join(column[index] for column in columns)
for line_no in range(header_ends[-1] + 1, len(physical)):
    if physical[line_no].strip(): physical[line_no] += '\t0\t0\t[]'
target.write_bytes(('\n'.join(physical) + '\n').encode('utf-8'))
reread = list(csv.reader(io.StringIO(target.read_text(encoding='utf-8')), delimiter='\t'))
assert [row[:16] for row in reread] == original_rows
assert all(row[-3:] == ['0', '0', '[]'] for row in reread[6:] if row and row[0].strip())
print('Disabled schema appended; all original field values and raw JSON spelling preserved.')

output = Path(r'D:\X3Export\cardbook-prestige-20261120')
output.mkdir(parents=True, exist_ok=True)
export_root = output / ('official-' + (sys.argv[1] if len(sys.argv) > 1 else 'v1'))
assert not export_root.exists(), 'Exporter clears its output directories; choose a fresh output version.'
tool = work / 'gdconfig/Tools/table_exporter'
os.chdir(tool)
os.environ['X3_CLIENT_ROOT'] = str(work / 'client')
sys.path.insert(0, str(tool))
import ExportTable
import Const
Const.OUTPUT_TABLE_CFG_I18N_PARTIAL = str(output / 'CfgProtoTextEx.cs')
Const.OUTPUT_DEPEND_RES_FILE_PATH = str(output / 'tableResInfo.txt')
ExportTable.export_tables(str(export_root), str(work / 'gdconfig/tsv'), [])
print('Official ExportTable completed.')

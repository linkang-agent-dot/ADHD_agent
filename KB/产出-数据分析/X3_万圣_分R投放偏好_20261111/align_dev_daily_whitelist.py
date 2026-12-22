"""仅将两个新增每日档的白名单对齐当前目标节日累充，保留所有其他字节。"""
from pathlib import Path
import csv
import io
import json

root = Path(r'C:\x3p-wt-daily-recharge-dev-20261111')
path = root / 'gdconfig/tsv/ActvOnline__ActvOnline.tsv'
raw = path.read_bytes()
parsed = list(csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))
header = next(row for row in parsed if row and row[0] == 'ID')
column = header.index('RechargePointPackWhitelist')
records = {row[0]: row for row in parsed if row and row[0].isdigit()}
value = records['100652'][column]
assert len(value.split('|')) == 234
lines = raw.splitlines(keepends=True)
changed = []
for index, line in enumerate(lines):
    body = line.rstrip(b'\r\n')
    fields = body.split(b'\t')
    if fields[0] in (b'103911', b'103912'):
        assert len(fields[column].split(b'|')) == 225
        fields[column] = value.encode('utf-8')
        lines[index] = b'\t'.join(fields) + line[len(body):]
        changed.append(fields[0].decode())
assert set(changed) == {'103911', '103912'}
path.write_bytes(b''.join(lines))
print(json.dumps({'changed': changed, 'pack_count': 234}))

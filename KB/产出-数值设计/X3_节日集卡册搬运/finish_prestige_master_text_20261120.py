import csv
import io
from pathlib import Path
src=Path(r'D:\X3Worktrees\cardbook-prestige-20261120\gdconfig\tsv\i18n\Text__Text.tsv')
dst=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120\gdconfig\tsv\i18n\Text__Text.tsv')
def load(p): return list(csv.reader(io.StringIO(p.read_text(encoding='utf-8')),delimiter='\t'))
sr=load(src);dr=load(dst);assert sr[5]==dr[5]
lines=[line for line in src.read_text(encoding='utf-8').splitlines() if line.startswith('TXT_CardBook_Prestige_')]
assert len(lines)==4
keys={row[0] for row in dr[6:] if row}
assert all(line.split('\t')[0] not in keys for line in lines)
dst.write_bytes(dst.read_bytes().rstrip(b'\r\n')+b'\n'+'\n'.join(lines).encode()+b'\n')
print('Four localization rows appended preserving master bytes.')

"""Read-only verification of existing card-gallery error translation gaps."""
from pathlib import Path
import csv
import datetime
import io
import json
import os
import re
import subprocess

WT = r'C:\x3p-wt-bf-four-items-20261104'
OUT = Path(__file__).resolve().parent

def git(*args):
    env = {**os.environ, 'GIT_OPTIONAL_LOCKS': '0'}
    return subprocess.check_output(['git', '-C', WT, *args], env=env)

def text_table(ref):
    raw = git('show', ref + ':gdconfig/tsv/i18n/Text__Text.tsv')
    txt = raw.decode('utf-8-sig')
    return list(csv.reader(io.StringIO(txt), delimiter='\t'))

files = git('ls-tree', '-r', '--name-only', 'HEAD', 'server/GameServer.Hotfix/PlayerMeta/ShopCardGallery')
sources = []
for filename in files.decode().splitlines():
    if filename.endswith('.cs'):
        sources.append(git('show', 'HEAD:' + filename).decode('utf-8-sig'))
used = set(re.findall(r'ErrCode\.(ErrCode\w+)', '\n'.join(sources)))
rows = text_table('HEAD')
langs = rows[0][3:19]
index = {key: row for row in rows[4:] if row for key in row[0].split('|')}
missing = []
for name in sorted(used):
    key = 'Text_' + name
    if key not in index:
        continue
    values = dict(zip(langs, index[key][3:19]))
    if values.get('cn') and all(not value for lang, value in values.items() if lang != 'cn'):
        missing.append({'key': key, 'cn': values['cn'], 'missing_languages': [lang for lang, value in values.items() if not value]})
assert len(missing) == 13
assert all(len(row['missing_languages']) == 15 for row in missing)
base = text_table('2efc0c74e5e787cefe50a1cb2c8d350667b17376')
base_index = {key: row for row in base[4:] if row for key in row[0].split('|')}
assert all(base_index[row['key']] == index[row['key']] for row in missing)
report = {
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'candidate': 'eaa1a994b793a3147dde36168547253319dbb836',
    'used_errorcode_count': len(used), 'cn_only_key_count': len(missing),
    'total_languages': langs, 'missing_non_cn_languages_each': 15, 'keys': missing,
    'existing_in_base_unchanged': True,
    'scope': '既有共享集卡册错误提示翻译缺项，非本单新增别名缺翻译；只列不改，实机fallback未核',
}
(OUT/'既有错误码翻译缺项_复核.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps({key: report[key] for key in ['used_errorcode_count','cn_only_key_count','missing_non_cn_languages_each','existing_in_base_unchanged']}, ensure_ascii=False))

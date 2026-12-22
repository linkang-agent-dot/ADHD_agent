"""Export only this package's live pending keys, including fully populated old translations.
Uses the official build_worklist: the CLI export alone skips modified CN with full old languages.
"""
import csv,io,json,subprocess,sys
from pathlib import Path
WT=Path(r'D:/X3Worktrees/xmas-pkg1-reuse-20261124-b');OUT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(WT/'gdconfig/scripts'))
import i18n_translate as tr
csv.field_size_limit(10**9)
BASE='5f4eef993dfd765b7b783d717d6e4fec2622b26a'
old=subprocess.check_output(['git','-C',str(WT),'show',BASE+':gdconfig/tsv/i18n/Text__Text.tsv']).decode('utf-8-sig')
oldkeys={k for r in csv.reader(io.StringIO(old),delimiter='\t') if r for k in r[0].split('|')}
rows=tr.ic.read_tsv(str(WT/'gdconfig/tsv/i18n/Text__Text.tsv'))
assert not tr.check_text_header(rows)
newkeys={k for r in rows if r for k in r[0].split('|')}-oldkeys
data=tr.build_worklist(rows,sorted(newkeys))
(OUT/'i18n_本包新增待翻.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'new_keys':len(newkeys),'pending_rows':data['count'],'modified':[x['key'] for x in data['items'] if x['status']=='已修改']},ensure_ascii=False))

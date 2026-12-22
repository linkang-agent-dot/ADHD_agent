"""仅修3735自己的9行入口配置；五条协作白名单保持逐字节不动。"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--apply', action='store_true')
args = ap.parse_args()
root = Path(r'D:\X3Worktrees\bf-special-three-periods-20261103')
out = Path(__file__).resolve().parents[1]
assert subprocess.check_output(['git','-C',str(root),'branch','--show-current'],text=True).strip() == 'feature/bf-special-three-periods-20261103'
changes = {
    'ActvOnline__ActvOnline.tsv': {str(i): {'UIOverride': ('UIActvCardBookFestivalEntry', ''),
                                          'DailyPopup': ('1', '')} for i in range(106150,106153)},
    'Pack__ChainPack.tsv': {str(i): {'MainBtn': ('', '1')} for i in range(950,953)},
    'Pack__Pack.tsv': {str(i): {'PopUp': ('', '1')} for i in [3735001,3735004,3735007]},
}
plans = []
writes = []
for name, rows in changes.items():
    path = root/'gdconfig/tsv'/name
    raw = path.read_bytes()
    text = raw.decode('utf-8-sig')
    lines = text.splitlines(keepends=True)
    reader = csv.reader(io.StringIO(text),delimiter='\t')
    records = []
    start = 0
    for row in reader:
        records.append((start,reader.line_num,row))
        start = reader.line_num
    headers = records[5][2]
    found = set()
    result = []
    proof = []
    guarded = {}
    for a,b,row in records:
        if row and row[0] in [str(i) for i in range(100652,100657)]:
            guarded[row[0]] = ''.join(lines[a:b])
        if row and row[0] in rows:
            found.add(row[0])
            for field,(old,new) in rows[row[0]].items():
                col = headers.index(field)
                assert row[col] == old,(name,row[0],field,row[col],old)
                row[col] = new
                proof.append({'id':row[0],'field':field,'old':old,'new':new})
            buf = io.StringIO()
            csv.writer(buf,delimiter='\t',lineterminator='\n').writerow(row)
            result.append(buf.getvalue())
        else:
            result.append(''.join(lines[a:b]))
    assert found == set(rows)
    result = ''.join(result)
    for value in guarded.values():
        assert value in result
    newraw = (b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + result.encode('utf-8')
    plans.append({'file':str(path),'before_sha256':hashlib.sha256(raw).hexdigest(),
                  'after_sha256':hashlib.sha256(newraw).hexdigest(),'changes':proof,
                  'protected_whitelist_rows_sha256':{k:hashlib.sha256(v.encode()).hexdigest() for k,v in guarded.items()}})
    writes.append((path,newraw))
# 所有旧值断言通过后再统一写；失败不留半截修改。
if args.apply:
    for path,raw in writes:
        path.write_bytes(raw)
(out/('入口配置_已改.json' if args.apply else '入口配置_计划.json')).write_text(json.dumps(plans,ensure_ascii=False,indent=2),encoding='utf-8')
print('APPLIED' if args.apply else 'DRY_RUN',sum(len(p['changes']) for p in plans),'cells, protected white rows unchanged')

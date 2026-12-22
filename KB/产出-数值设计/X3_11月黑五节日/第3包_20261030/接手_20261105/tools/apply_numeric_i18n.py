"""Apply owned 16-language keys, splitting shared aliases without changing other text."""
from pathlib import Path
import csv,io,json,hashlib
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502'
p=Path('D:/X3Worktrees/bf-slot-df-b776-20261105/gdconfig/tsv/i18n/Text__Text.tsv')
raw=p.read_bytes();lines=raw.decode('utf-8-sig').splitlines(keepends=True);rs=[];records=[];start=0
reader=csv.reader(lines,delimiter='\t')
for row in reader:rs.append(row);records.append(''.join(lines[start:reader.line_num]));start=reader.line_num
langs=['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
assert rs[0][3:19]==langs
data=json.loads((E/'i18n_numeric_v1.json').read_text(encoding='utf-8-sig'));assert len(data)==28
def encode(r):
 b=io.StringIO();csv.writer(b,delimiter='\t',lineterminator='\n').writerow(r);return b.getvalue()
used=set();splits=[]
for i,r in enumerate(rs):
 if i<4 or not r:continue
 aliases=r[0].split('|');owned=[k for k in aliases if k in data]
 if not owned:continue
 assert not used.intersection(owned),owned
 if len(aliases)==1:
  k=aliases[0];new=r.copy();new[3:19]=[data[k][l] for l in langs];records[i]=encode(new);used.add(k)
 else:
  remaining=[k for k in aliases if k not in data]
  if remaining:
   new=r.copy();new[0]='|'.join(remaining);records[i]=encode(new)
  else:records[i]=''
  splits.append({'original_aliases':aliases,'preserved':remaining,'split_owned':owned})
for k,values in data.items():
 assert set(values)==set(langs) and all(values[l] for l in langs),k
 if k in used:continue
 row=[k,'AI','']+[values[l] for l in langs]+['']*9
 records.append(encode(row))
out=(b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+''.join(records).encode('utf-8')
backup=E/'Text_before_numeric_i18n.tsv';assert not backup.exists();backup.write_bytes(raw);p.write_bytes(out)
(E/'i18n_application.json').write_text(json.dumps({'keys':28,'languages':16,'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(out).hexdigest(),'shared_alias_splits':splits},ensure_ascii=False,indent=2),encoding='utf-8')
print('Applied 28 keys x 16 languages; shared alias groups split:',len(splits))

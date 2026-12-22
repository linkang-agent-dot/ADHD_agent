"""Use official import in staging, then write only scoped row spans to the owned WT.
Old alias values/status and every unrelated physical row are preserved byte-for-byte.
"""
import argparse,csv,io,json,subprocess,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'translation_1414'
WT=Path('D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
DATA=json.loads((P/'prepared.json').read_text(encoding='utf-8'))
PAYLOAD=json.loads((P/'translated.json').read_text(encoding='utf-8'))
SCOPE=set(DATA['scope']);TARGET={k for x in DATA['items'] for k in x['key'].split('|')}
assert len(TARGET)==90 and TARGET<=SCOPE
TEXT=WT/'gdconfig/tsv/i18n/Text__Text.tsv'
sys.path.insert(0,str(WT/'gdconfig/scripts'))
import i18n_translate as tr
def parse(raw):
    it=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t')
    rows=[];spans=[];prev=0
    for r in it:rows.append(r);spans.append((prev,it.line_num));prev=it.line_num
    return rows,spans
def maps(rows):
    result={};counts={}
    for i,r in enumerate(rows[3:],3):
        if not r or not r[0]:continue
        for k in r[0].split('|'):result[k]=(i,r);counts[k]=counts.get(k,0)+1
    return result,counts
def encode(row):
    s=io.StringIO(newline='');csv.writer(s,delimiter='\t',lineterminator='\n',quoting=csv.QUOTE_MINIMAL).writerow(row)
    return s.getvalue().encode('utf-8')
parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args()
branch=subprocess.check_output(['git','-C',str(WT),'branch','--show-current']).decode().strip();assert branch=='feature/xmas-pkg1-reuse-df-20261124-b'
head=subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD']).decode().strip();assert head==DATA['base_head']
raw=TEXT.read_bytes();rows,spans=parse(raw);before,counts=maps(rows)
assert all(counts[k]==1 for k in SCOPE)
staging=rows.copy();new_rows=[];old_rows_to_detach={}
for x in DATA['items']:
    i,r=before[x['key'].split('|')[0]]
    assert set(x['key'].split('|'))==set(x['newkeys'])
    if x['old_shared_keys']:
        original=r.copy();original[0]='|'.join(x['old_shared_keys']);staging[i]=original
        new=r.copy();new[0]='|'.join(x['newkeys']);new[2]=''
        new_rows.append(new);old_rows_to_detach[i]=original[0]
staging=staging+new_rows
stage=P/'official_staging/tsv/i18n/Text__Text.tsv';stage.parent.mkdir(parents=True,exist_ok=True)
stage.write_bytes(b''.join(encode(r)for r in staging))
tr.ic.REPO_ROOT=str(P/'official_staging')
from types import SimpleNamespace
result=tr.do_import(SimpleNamespace(inp=str(P/'translated.json'),apply=True,allow_cn=False,limit=3))
assert result==0,'Official importer rejected payload'
after_rows,_=parse(stage.read_bytes());after,_=maps(after_rows)
changed_foreign={l:0 for l in tr.FOREIGN};changed_aliases={l:0 for l in tr.FOREIGN}
for x in DATA['items']:
    a=before[x['key'].split('|')[0]][1];b=after[x['key'].split('|')[0]][1]
    assert a[3]==b[3] and b[1]=='AI'
    for lang in tr.FOREIGN:
        j=tr.LANG_COLS[lang]
        assert b[j].strip(),(x['key'],lang)
        if a[j]!=b[j]:changed_foreign[lang]+=1;changed_aliases[lang]+=len(x['newkeys'])
# Patch physical spans. Old rows only lose this task's aliases; all old cells stay exact.
lines=raw.splitlines(keepends=True);patch={};appends=[]
for x in DATA['items']:
    i,r=before[x['key'].split('|')[0]];a,b=spans[i];new=after[x['key'].split('|')[0]][1]
    if x['old_shared_keys']:
        oldraw=b''.join(lines[a:b]);prefix=r[0].encode('utf-8')+b'\t';assert oldraw.startswith(prefix)
        patch[a]=(b,'|'.join(x['old_shared_keys']).encode('utf-8')+oldraw[len(r[0].encode('utf-8')):])
        appends.append(encode(new))
    else:patch[a]=(b,encode(new))
out=[];i=0
while i<len(lines):
    if i in patch:
        end,content=patch[i];out.append(content);i=end
    else:out.append(lines[i]);i+=1
result_raw=b''.join(out);assert result_raw.endswith(b'\n');result_raw+=b''.join(appends)
final_rows,_=parse(result_raw);final,final_counts=maps(final_rows)
assert set(final)==set(before),'Unexpected key added/lost'
assert not result_raw.startswith(b'\xef\xbb\xbf'),'Text must have no BOM'
for k,(i,r)in before.items():
    f=final[k][1]
    if k not in TARGET:assert r[1:]==f[1:],('unrelated key definition/status changed',k)
    else:assert r[3]==f[3] and final_counts[k]==1 and all(f[tr.LANG_COLS[l]].strip()for l in tr.FOREIGN)
report={'base_head':head,'target_rows':len(DATA['items']),'target_aliases':len(TARGET),'all_new_scope':len(SCOPE),
 'isolated_shared_rows':len(new_rows),'old_aliases_protected':sum(len(x['old_shared_keys'])for x in DATA['items']),
 'new_aliases_isolated':sum(len(x['newkeys'])for x in DATA['items']if x['old_shared_keys']),
 'per_language_changed_groups':changed_foreign,'per_language_changed_aliases':changed_aliases,
 'old_unrelated_key_values_and_status_unchanged':True,'cn_unchanged_for_every_key':True,'no_keys_added_lost':True,
 'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(result_raw).hexdigest(),'applied':args.apply}
(P/'apply_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
if args.apply:
    TEXT.write_bytes(result_raw)
print(json.dumps(report,ensure_ascii=False,indent=2))

"""Verify live new-key scope, old-key preservation, placeholders/tags and exact outputs."""
import csv,io,json,re,subprocess,hashlib,sys
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'translation_1414'
# Actual owned worktree path is intentionally explicit, never inferred from cwd.
WT=Path('D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
D=json.loads((P/'prepared.json').read_text(encoding='utf-8'));SCOPE=set(D['scope'])
path='gdconfig/tsv/i18n/Text__Text.tsv'
raw=(WT/path).read_bytes();rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t'))
oldraw=subprocess.check_output(['git','-C',str(WT),'show',D['base_head']+':'+path]);old=list(csv.reader(io.StringIO(oldraw.decode('utf-8-sig'),newline=''),delimiter='\t'))
def mapping(rs):return {k:r for r in rs[3:] if r and r[0] for k in r[0].split('|')}
before=mapping(old);after=mapping(rows);assert set(before)==set(after)
counter={}
for r in rows[3:]:
    if r and r[0]:
        for k in r[0].split('|'):counter[k]=counter.get(k,0)+1
assert all(counter[k]==1 for k in SCOPE)
target={k for x in D['items']for k in x['key'].split('|')}
for k in before:
    assert before[k][3]==after[k][3],('cn changed',k)
    if k not in target:assert before[k][1:]==after[k][1:],('unrelated definition changed',k)
scope_rows=[];missing=[];mismatch=[]
for r in rows[3:]:
    keys=[k for k in r[0].split('|') if k in SCOPE] if r and r[0]else[]
    if not keys:continue
    n=r.copy();n[0]='|'.join(keys);scope_rows.append(n)
    for j,l in enumerate(rows[0][4:19],4):
        if not r[j].strip():missing.append([n[0],l])
        if sorted(re.findall(r'\{\d+\}',r[3]))!=sorted(re.findall(r'\{\d+\}',r[j])):mismatch.append([n[0],l,'parameters'])
        # Legacy ru/ua use <br> where CN uses literal \\n; both represent line breaks.
        # Keep those unchanged, compare actual formatting tags after normalizing this valid variant.
        def formatting(s):return sorted(re.findall(r'<[^>]+>',re.sub(r'<br\s*/?>','',s,flags=re.I)))
        if formatting(r[3])!=formatting(r[j]):mismatch.append([n[0],l,'rich-text tags'])
        assert '\n' not in r[j] and '\r'not in r[j],('unexpected literal line break',n[0],l)
with (P/'scope_312.tsv').open('w',encoding='utf-8',newline='')as f:
    csv.writer(f,delimiter='\t',lineterminator='\n').writerows(rows[:3]+scope_rows)
residue=re.compile(r'black.?friday|黑五|黑色星期五|ブラックフライデー|블랙\s*프라이데이|[Чч][её]рн[а-я]*\s+пятниц|[Чч]орн[а-яії]*\s+п[\'’ʼ]ятниц|Kara Cuma|แบล็[กค]ฟรายเดย์|Circus|Cirque|Zirkus|Cyrk|Circo|서커스|サーカス|馬戲|马戏|Цирк',re.I)
leaks=[]
for r in scope_rows:
    for j in range(3,19):
        if residue.search(r[j]):leaks.append([r[0],rows[0][j],r[j]])
report={'base_head':D['base_head'],'new_scope_keys':len(SCOPE),'target_key_count':len(target),'new_scope_rows':len(scope_rows),'missing':missing,'parameter_or_tag_mismatches':mismatch,'old_theme_residues':leaks,'all_cn_unchanged':True,'unrelated_key_values_and_status_unchanged':True,'key_set_unchanged':True,'new_key_duplicates':0,'text_sha256':hashlib.sha256(raw).hexdigest(),'scope_extracted_from_live_tsv':True}
(P/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
print(json.dumps({k:v for k,v in report.items()if k not in ['old_theme_residues','missing','parameter_or_tag_mismatches']},ensure_ascii=False))
for name,items in [('EMPTY',missing),('PARAM/TAG',mismatch),('RESIDUE',leaks)]:
    print(name,len(items))
    for it in items[:12]:print(it)
sys.exit(1 if missing or mismatch or leaks else 0)

"""将本案旧加冕剧情换成窗边私人剧情；只更新明确的 13 个配置行与 16 个文本行。"""
import argparse, csv, hashlib, io, json, subprocess
from pathlib import Path
from opencc import OpenCC

CASE = Path(__file__).resolve().parent
LANGS = ['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
IDS = list(range(1110101,1110107)) + list(range(1110201,1110207))
OLD_TITLES = ['唯一的见证人', '王冠的影子']
ap = argparse.ArgumentParser()
ap.add_argument('--repo', type=Path, required=True)
ap.add_argument('--apply', action='store_true')
args = ap.parse_args()
branch = subprocess.check_output(['git','-C',str(args.repo),'branch','--show-current'], text=True).strip()
assert branch == 'feature/siren-puzzle-df11-20261030', branch
tr = json.loads((CASE/'window_story_translations.json').read_text(encoding='utf-8'))
tr['zh'] = json.loads(OpenCC('s2t').convert(json.dumps(tr['cn'],ensure_ascii=False)).replace('提亞馬特','提亞瑪特').replace('發絲','髮絲'))
assert set(tr) == set(LANGS)
assert all(len(v['titles']) == 2 and len(v['story']) == 12 and v['desc'] for v in tr.values())
assert all(all(isinstance(t,str) and t.strip() and '\t' not in t and '\n' not in t for t in [*v['titles'], v['desc'], *v['story']]) for v in tr.values())

def sha(b): return hashlib.sha256(b).hexdigest()

def read_chunks(path):
    raw = path.read_bytes()
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    lines = raw[len(bom):].decode('utf-8').splitlines(keepends=True)
    reader = csv.reader(lines, delimiter='\t')
    chunks = []
    prev = 0
    for row in reader:
        chunks.append([row, ''.join(lines[prev:reader.line_num])])
        prev = reader.line_num
    assert bom + ''.join(c[1] for c in chunks).encode('utf-8') == raw
    return raw,bom,chunks

def encoded_row(row, previous):
    ending = '\r\n' if previous.endswith('\r\n') else '\n'
    stream = io.StringIO(newline='')
    csv.writer(stream,delimiter='\t',lineterminator=ending).writerow(row)
    return stream.getvalue()

outputs = []
report = {'branch': branch, 'scope':'private window story only; no numerical or unlock changes', 'files':[]}
old_story = {}

def update(path, func):
    old,bom,chunks = read_chunks(path)
    before_rows = [list(c[0]) for c in chunks]
    touched = func(chunks)
    for i in touched:
        chunks[i][1] = encoded_row(chunks[i][0], chunks[i][1])
    # Every untouched logical row remains byte-for-byte unchanged.
    new = bom + ''.join(c[1] for c in chunks).encode('utf-8')
    assert set(i for i,c in enumerate(chunks) if c[0] != before_rows[i]) == set(touched)
    outputs.append((path,old,new))
    report['files'].append({'path':str(path.relative_to(args.repo)), 'rows':len(touched),'before_sha256':sha(old),'after_sha256':sha(new)})
    return chunks

def dialogue(chunks):
    fields = chunks[5][0]
    ind = {k:fields.index(k) for k in ['ID','NextDialogue','Remark','DialogueTxt','RoleName','ImageBg'] if k in fields}
    # Remark is an unnamed comment column in this table, kept at index 3.
    assert fields[0] == 'ID' and fields[4] == 'DialogueTxt'
    touched = []
    found = set()
    for i,(r,_) in enumerate(chunks[6:],6):
        if not r or r[0] not in set(map(str,IDS)): continue
        ident = int(r[0]); pos = IDS.index(ident); story_idx = pos//6
        assert ident not in found; found.add(ident)
        assert OLD_TITLES[story_idx] in r[3], (ident,r[3])
        assert r[1] == (str(ident+1) if pos%6 < 5 else '0')
        assert r[10] == f'DK_img_memorial_card_111_memory{story_idx+1}'
        assert r[6] == ('提亚马特' if pos%2 else '')
        old_story[ident] = r[4]
        r[3] = f'纪念卡111-{tr["cn"]["titles"][story_idx]}-{pos%6+1}'
        r[4] = tr['cn']['story'][pos]
        touched.append(i)
    assert found == set(IDS)
    return touched

def card(chunks):
    fields = chunks[5][0]
    touched = []
    for i,(r,_) in enumerate(chunks[6:],6):
        if r and r[0] == '111':
            assert r[fields.index('Memory1Title')] == OLD_TITLES[0]
            assert r[fields.index('Memory2Title')] == OLD_TITLES[1]
            assert r[fields.index('Memory1Dialogue')] == '1110101'
            assert r[fields.index('Memory2Dialogue')] == '1110201'
            assert '天鹅绒跪垫' in r[fields.index('Desc')]
            r[fields.index('Desc')] = tr['cn']['desc']
            r[fields.index('Memory1Title')],r[fields.index('Memory2Title')] = tr['cn']['titles']
            touched.append(i)
    assert len(touched) == 1
    return touched

values = {'TXT_MemorialCard_Desc_111':[tr[l]['desc'] for l in LANGS]}
for j in range(2): values[f'TXT_MemorialCard_Memory{j+1}Title_111'] = [tr[l]['titles'][j] for l in LANGS]
for j,ident in enumerate(IDS): values[f'TXT_Dialogue_DialogueTxt_{ident}'] = [tr[l]['story'][j] for l in LANGS]

def text(chunks):
    touched = []; found = set()
    for i,(r,_) in enumerate(chunks[3:],3):
        if not r: continue
        keys = r[0].split('|'); match = set(keys)&values.keys()
        if not match: continue
        assert len(match) == 1 and len(keys) == 1, keys
        key = next(iter(match)); assert key not in found; found.add(key)
        if key.startswith('TXT_Dialogue_'): assert r[3] == old_story[int(key.rsplit('_',1)[1])]
        if 'Memory1Title' in key: assert r[3] == OLD_TITLES[0]
        if 'Memory2Title' in key: assert r[3] == OLD_TITLES[1]
        r[3:19] = values[key]
        touched.append(i)
    assert found == values.keys(), (found,values.keys())
    role_keys = {f'TXT_Dialogue_RoleName_{ident}' for j,ident in enumerate(IDS) if j%2}
    role_rows = [(i,c[0]) for i,c in enumerate(chunks) if c[0] and set(c[0][0].split('|')) == role_keys]
    assert len(role_rows) == 1
    i,r = role_rows[0]; assert r[18] == 'Tiamat'
    r[18] = 'เทียแมต'
    touched.append(i)
    return touched

tsv = args.repo/'gdconfig/tsv'
update(tsv/'Dialogue__Dialogue.tsv',dialogue)
update(tsv/'MemorialCard__MemorialCard.tsv',card)
text_chunks = update(tsv/'i18n/Text__Text.tsv',text)
assert sum(f['rows'] for f in report['files']) == 29
if args.apply:
    for path,old,new in outputs: assert path.read_bytes() == old
    for path,old,new in outputs: path.write_bytes(new)
    # Audit the exact 22 case rows, retaining the 3 Text header records.
    case_rows = [c[0] for c in text_chunks[:3]] + [c[0] for c in text_chunks[3:] if c[0] and any(k in c[0][0] for k in ['_101845','_1845','_111','_180111','_11101','_11102'])]
    # Avoid substring matches to unrelated IDs by comparing against original delta keys.
    original_delta = list(csv.reader((CASE/'本次新增多语言.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    wanted = {r[0] for r in original_delta[3:] if r}
    case_rows = [c[0] for c in text_chunks[:3]] + [c[0] for c in text_chunks[3:] if c[0] and c[0][0] in wanted]
    assert len(case_rows) == 25, len(case_rows)
    out = io.StringIO(newline=''); csv.writer(out,delimiter='\t',lineterminator='\n').writerows(case_rows)
    (CASE/'本次新增多语言.tsv').write_text(out.getvalue(),encoding='utf-8',newline='')
    (CASE/'窗边剧情_十六语终稿.json').write_text(json.dumps(tr,ensure_ascii=False,indent=2),encoding='utf-8')
report['status'] = 'APPLIED' if args.apply else 'DRY_RUN_OK'
(CASE/'窗边剧情更新校验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))

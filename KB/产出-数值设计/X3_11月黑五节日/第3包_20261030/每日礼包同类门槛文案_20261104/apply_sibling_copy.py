"""Exact seven-AO copy repair. Validate everything before writing either TSV."""
from pathlib import Path
import csv
import io
import json
import subprocess

WT = Path(r'D:\X3Worktrees\daily-sibling-price-copy-df11-20261104')
OUT = Path(__file__).parent
BASE = '627e772adbd48bdcec26bbbd0e5ad7b6f98eeb32'
IDS = [103902, 103903, 103904, 103905, 103906, 103907, 103909]
LANGS = ['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
PAIRS = [
    ('每日购买任意礼包','每日购买任意 $4.99 及以上价位的礼包'),
    ('any pack','any pack priced at $4.99 or above'),
    ('cualquier paquete','cualquier paquete de $4.99 o más'),
    ("n'importe quel pack","n'importe quel pack à $4.99 ou plus"),
    ('paket apa pun','paket apa pun seharga $4.99 atau lebih'),
    ('ein beliebiges Paket','ein beliebiges Paket ab $4.99'),
    ('아무 패키지나','$4.99 이상 가격의 패키지를'),
    ('每日購買任意禮包','每日購買任意 $4.99 及以上價位的禮包'),
    ('любой набор','любой набор стоимостью $4.99 или выше'),
    ('будь-який набір','будь-який набір вартістю $4.99 або більше'),
    ('いずれかのパック','$4.99以上の価格のパック'),
    ('un pacchetto qualsiasi','un pacchetto qualsiasi da $4.99 o più'),
    ('dowolny pakiet','dowolny pakiet za co najmniej $4.99'),
    ('qualquer pacote','qualquer pacote de $4.99 ou mais'),
    ('herhangi bir paket','$4.99 veya üzeri fiyatlı herhangi bir paket'),
    ('แพ็กใดก็ได้','แพ็กใดก็ได้ราคา $4.99 ขึ้นไป'),
]


def logical(raw):
    text = raw.decode('utf-8')
    lines = text.splitlines(keepends=True)
    reader = csv.reader(io.StringIO(text, newline=''), delimiter='\t')
    result, previous = [], 0
    for row in reader:
        end = reader.line_num
        result.append((row, ''.join(lines[previous:end])))
        previous = end
    return result


def main():
    assert subprocess.check_output(['git','-C',str(WT),'branch','--show-current']).decode().strip() == 'feature/daily-sibling-price-copy-df11-20261104'
    assert subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD']).decode().strip() == BASE
    paths = ['gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/i18n/Text__Text.tsv']
    task_path = WT / 'gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv'
    task_before = task_path.read_bytes()
    source = {p:(WT/p).read_bytes() for p in paths}
    ao_rows = logical(source[paths[0]])
    task_rows = logical(task_before)
    ah = next(r for r,_ in ao_rows if r and r[0]=='ID')
    th = next(r for r,_ in task_rows if r and r[0]=='ID')
    ao = {r[0]:dict(zip(ah,r)) for r,_ in ao_rows if r and r[0].isdigit()}
    tasks = [dict(zip(th,r)) for r,_ in task_rows if r and r[0].isdigit()]
    chain, changes = [], []
    for n in IDS:
        row = ao[str(n)]
        found = [t for t in tasks if t['Group']==row['ContentID']]
        assert len(found)==1 and found[0]['TaskType']=='901' and found[0]['Parameter1']=='105'
        chain.append({'AO':n,'ContentID':row['ContentID'],'task':found[0]})
    column = ah.index('ActvDesc')
    ao_out = []
    for row, raw in ao_rows:
        if row and row[0] in set(map(str,IDS)):
            old = row[column]
            assert old.count(PAIRS[0][0])==1 and raw.count(old)==1
            new = old.replace(*PAIRS[0],1)
            raw = raw.replace(old,new,1)
            changes.append({'AO':int(row[0]),'old':old,'new':new})
        ao_out.append(raw)
    wanted = {'TXT_ActvOnline_ActvDesc_'+str(n) for n in IDS}
    text_out, translations = [], []
    for row, raw in logical(source[paths[1]]):
        keys = set(row[0].split('|')) if row else set()
        chosen = keys & wanted
        if not chosen:
            text_out.append(raw)
            continue
        assert len(chosen)==1
        key = next(iter(chosen))
        remain = [k for k in row[0].split('|') if k!=key]
        newrow = row.copy()
        for index,(lang,pair) in enumerate(zip(LANGS,PAIRS),3):
            old,new = pair
            if key.endswith('_103906') and lang=='kr':
                old,new = '아무 팩이나','$4.99 이상 가격의 팩을'
            assert newrow[index].count(old)==1,(key,lang,newrow[index])
            newrow[index] = newrow[index].replace(old,new,1)
            translations.append({'key':key,'language':lang,'old':row[index],'new':newrow[index]})
        if remain:
            assert raw.startswith(row[0]+'\t')
            text_out.append('|'.join(remain)+raw[len(row[0]):])
            newrow[0] = key
            # Only serialize the isolated target clone; preserve all other raw rows.
            buffer = io.StringIO(newline='')
            csv.writer(buffer,delimiter='\t',lineterminator='\n').writerow(newrow)
            text_out.append(buffer.getvalue())
        else:
            changed = raw
            for index in range(3,19):
                needle = '\t'+row[index]+'\t'
                assert changed.count(needle)==1,(key,LANGS[index-3])
                changed = changed.replace(needle,'\t'+newrow[index]+'\t',1)
            text_out.append(changed)
    assert len(changes)==7 and len(translations)==112
    result = {paths[0]:''.join(ao_out).encode('utf-8'),paths[1]:''.join(text_out).encode('utf-8')}
    snapshot = OUT / 'source_snapshot'
    snapshot.mkdir(exist_ok=True)
    for name,raw in source.items():
        assert not result[name].startswith(b'\xef\xbb\xbf')
        (snapshot/Path(name).name).write_bytes(raw)
    for name,raw in result.items():
        (WT/name).write_bytes(raw)
    assert task_path.read_bytes()==task_before
    (OUT/'before_chain_and_copy_changes.json').write_text(json.dumps({'base':BASE,'chain':chain,'source_changes':changes,'translations':translations,'shared_key_split':'103904 isolated; 103908 unchanged'},ensure_ascii=False,indent=2),encoding='utf-8')
    print('Seven ActvDesc cells and 112 translations updated; task/threshold unchanged.')


if __name__=='__main__':
    main()

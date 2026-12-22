"""将本案新增行叠到共享工作区当前TSV快照，运行验收保留其他会话WIP行。"""
from pathlib import Path
import csv,io,json,shutil,hashlib
main=Path(r'C:\x3-project')
feature=Path(r'C:\x3p-wt-siren-puzzle-20261030')
dest=feature/'.runtime_config'
assert not dest.exists(), 'Snapshot already exists: never overwrite a prior test snapshot'
src=main/'gdconfig'
assert (src/'tsv').is_dir() and (src/'Tools').is_dir() and (src/'data/custom_types.json').exists()
dest.mkdir()
shutil.copytree(src/'tsv',dest/'tsv')
shutil.copytree(src/'Tools',dest/'Tools')
(dest/'data').mkdir();shutil.copy2(src/'data/custom_types.json',dest/'data/custom_types.json')
ids={
 'ActvOnline__ActvOnline.tsv':{'101845'},
 'ActvOnline__ActvGroupSchedule.tsv':{'10806'},
 'ActvPuzzle__ActvPuzzle.tsv':{'1845'},
 'ActvPuzzle__ActvPuzzleTask.tsv':{str(i) for i in range(11600,11625)},
 'ActvPuzzle__ActvPuzzleReward.tsv':{str(i) for i in range(1102143,1102154)},
 'Reward__Reward.tsv':{str(i) for i in range(82190101,82190107)},
 'MemorialCard__MemorialCard.tsv':{'111'},
 'MemorialCard__MemorialCardLevel.tsv':{str(i) for i in range(1041001,1041007)},
 'Item__Item.tsv':{'180111'},
 'Dialogue__Dialogue.tsv':{str(i) for i in list(range(1110101,1110107))+list(range(1110201,1110207))},
}
manifest={}
for name,wanted in ids.items():
 own=list(csv.reader((feature/'gdconfig/tsv'/name).open(encoding='utf-8-sig'),delimiter='\t'))
 target=dest/'tsv'/name;raw=target.read_bytes();rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
 assert not wanted.intersection(r[0] for r in rows[6:] if r),(name,'runtime ID collision')
 new=[r for r in own[6:] if r and r[0] in wanted];assert len(new)==len(wanted),(name,len(new),len(wanted))
 if own[5]!=rows[5]:new=[[dict(zip(own[5],r)).get(k,'') for k in rows[5]] for r in new]
 output=io.StringIO(newline='');csv.writer(output,delimiter='\t',lineterminator='\n').writerows(new)
 target.write_bytes(raw+(b'' if raw.endswith(b'\n') else b'\n')+output.getvalue().encode('utf-8'))
 assert target.read_bytes().startswith(raw)
 manifest[name]={'main_sha256':hashlib.sha256(raw).hexdigest(),'added_ids':sorted(wanted)}

name='i18n/Text__Text.tsv';own=list(csv.reader((feature/'gdconfig/tsv'/name).open(encoding='utf-8-sig'),delimiter='\t'))
target=dest/'tsv'/name;raw=target.read_bytes();rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
existing={k for r in rows if r for k in r[0].split('|')};new=own[-22:]
assert all(r[0].startswith('TXT_') for r in new)
assert not existing.intersection(k for r in new for k in r[0].split('|'))
output=io.StringIO(newline='');csv.writer(output,delimiter='\t',lineterminator='\n').writerows(new)
target.write_bytes(raw+(b'' if raw.endswith(b'\n') else b'\n')+output.getvalue().encode('utf-8'))
manifest[name]={'main_sha256':hashlib.sha256(raw).hexdigest(),'added_keys':[k for r in new for k in r[0].split('|')]}
(dest/'runtime_overlay_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('Runtime snapshot prepared:',dest)
print('Preserved all pre-existing main TSV bytes, appended only this task rows across',len(manifest),'files')

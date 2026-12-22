import difflib,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookDailyPack_单文件同步';HERE.mkdir(exist_ok=True)
repo=r'C:\x3-project';file='client/Assets/Scripts/UI/CardBook/UICardBookDailyPack.cs'
prefab='client/Assets/Res/UI/Prefab/CardBook/UICardBookDailyPack.prefab';black='client/Assets/Scripts/UI/Package/UIBlackGoldSkinPack.cs'
def git(*args):return subprocess.check_output(['git','-C',repo,*args])
refs={t:git('rev-parse','origin/'+t).decode().strip() for t in ['dev','master','dev_festival']}
objects={t:{p:git('rev-parse',r+':'+p).decode().strip() for p in [file,prefab,black]} for t,r in refs.items()}
source=git('show',refs['dev_festival']+':'+file);assert objects['dev_festival'][file].startswith('579e86d81fa')
(HERE/'source_UICardBookDailyPack.cs').write_bytes(source);(HERE/'source_UICardBookDailyPack.prefab').write_bytes(git('show',refs['dev_festival']+':'+prefab))
diffs={}
for t in ['dev','master']:
    before=git('show',refs[t]+':'+file);assert objects[t][file].startswith('44b62b8efcb')
    assert objects[t][prefab]==objects['dev_festival'][prefab] and objects[t][black]==objects['dev_festival'][black]
    b=before.decode().splitlines(keepends=True);s=source.decode().splitlines(keepends=True)
    sm=difflib.SequenceMatcher(a=b,b=s);ops=[(tag,i,j,k,l) for tag,i,j,k,l in sm.get_opcodes() if tag!='equal']
    assert len(ops)==1 and ops[0][0]=='delete' and ops[0][2]-ops[0][1]==3,ops
    _,i,j,_,_=ops[0];removed=''.join(b[i:j]);assert 'PackViewTracer.Seen' in removed
    assert before.replace(removed.encode(),b'',1)==source
    diff=git('diff',refs[t],refs['dev_festival'],'--',file).decode();(HERE/f'{t}_source.diff').write_text(diff,encoding='utf-8')
    diffs[t]={'added_lines':0,'deleted_lines':3,'only_deleted_block':removed,'new_dependency_delta':[],'all_retained_source_bytes_identical':True}
result={'refs':refs,'objects':objects,'file':file,'prefab':prefab,'blackgold_file':black,'source_sha256':hashlib.sha256(source).hexdigest(),'diffs':diffs,'goal':'Two small MRs copying approved df file byte-for-byte; leave bundle MRs5490/5483 untouched; no visual/runtime completion claimed'}
(HERE/'inventory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False),flush=True)

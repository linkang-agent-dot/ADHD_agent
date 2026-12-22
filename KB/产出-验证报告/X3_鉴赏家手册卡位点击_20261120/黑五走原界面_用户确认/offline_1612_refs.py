import hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).parent;S=R/'离线核查_1612';S.mkdir(exist_ok=True)
symbols=['GetSelectCardBookID','LocalSaveSelectCardBook','_X2_SelectCardBookId','GetCardBookIdAuto']
results={}
for tag,sha in [('master','c24fd61b3bbd3f6b9362662112458d5763386f68'),('df','86482982f7dbfb9934203508e90cc29006ef80c9')]:
    wt=Path(f'D:/X3Worktrees/cardbook-sea-entry-{tag}-20261120');cmd=['git','-C',str(wt),'grep','-n','-F']
    for symbol in symbols:cmd+=['-e',symbol]
    cmd+=[sha,'--',':(glob)client/Assets/Scripts/**/*.cs']
    found=subprocess.run(cmd,capture_output=True,check=False);assert found.returncode in [0,1],found.stderr.decode('utf-8',errors='replace')
    lines=found.stdout.decode('utf-8-sig').splitlines();rows=[]
    for line in lines:
        commit,path,num,code=line.split(':',3);rows.append({'path':path,'line':int(num),'code':code.strip(),'symbols':[s for s in symbols if s in code]})
    bypath={}
    for row in rows:bypath.setdefault(row['path'],[]).append(row['line'])
    files=set(bypath)|{'client/Assets/Scripts/UI/CardBook/UICardMakeWish.cs','client/Assets/Scripts/UI/CardBook/FestivalAlbumNavigation.cs','client/Assets/Scripts/UI/Actv/UIActvCardBookFestivalEntry.cs','client/Assets/Scripts/UI/Common/UIBubbleTip/UIBubbleTip.cs','client/Assets/Scripts/UI/CardBook/UICardBookSwitch.cs','client/Assets/Scripts/RedPoint/Config/RedPointEventConfig.CardBook.cs'}
    manifest={}
    for rel in sorted(files):
        raw=subprocess.check_output(['git','-C',str(wt),'show',sha+':'+rel]);dest=S/tag/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);manifest[rel]=hashlib.sha256(dest.read_bytes()).hexdigest()
    festival_cmd=['git','-C',str(wt),'grep','-n','-F','-e','UICardBookFestival>','-e','typeof(UICardBookFestival)','-e','"UICardBookFestival"',sha,'--',':(glob)client/Assets/Scripts/**/*.cs']
    festival_text=subprocess.check_output(festival_cmd).decode('utf-8-sig');festival_rows=[]
    for line in festival_text.splitlines():
        commit,path,num,code=line.split(':',3);festival_rows.append({'path':path,'line':int(num),'code':code.strip()})
    opens=[row for row in festival_rows if 'WndMgr.Show<UICardBookFestival>' in row['code']]
    assert len(opens)==3 and all('new UICardBookFestivalData { BookId =' in row['code'] for row in opens),opens
    results[tag]={'sha':sha,'query':cmd,'references':rows,'snapshot_sha256':manifest,'festival_query':festival_cmd,'festival_references':festival_rows,'festival_explicit_open_calls':opens}
    print(json.dumps({'branch':tag,'sha':sha,'matches':len(rows),'files':bypath},ensure_ascii=False))
(S/'symbol-references.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')

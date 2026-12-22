import hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).parent
REPO='C:/x3-project'
paths=['UI/Player/UIPlayerInfo.cs','CardBook/CardMgr.cs','UI/CardBook/UICardBookEntrance.cs','UI/CardBook/UICardBookFestival.cs','UI/CardBook/UICardBookHandbook.cs','UI/CardBook/CardGroupItem.cs','UI/CardBook/FestivalAlbumNavigation.cs','UI/CardBook/UICardBookDailyPack.cs','UI/Actv/UIActvCardBookFestivalEntry.cs','UI/CardBook/UICardBookSwitch.cs','UI/Tools/UIHelper.Activity.cs','UI/Gen/Auto_UIPlayerInfo.cs','UI/Gen/Auto_UICardBookEntrance.cs','UI/Gen/Auto_UICardBook.cs','UI/Gen/Auto_UICardBookHandbook.cs','UI/Gen/Auto_UICardBookFestival.cs']
def git(*a):return subprocess.check_output(['git','-C',REPO,*a]).decode('utf-8-sig')
manifest={}
for branch in ['master','dev_festival']:
    ref='origin/'+branch;sha=git('rev-parse',ref).strip();out=ROOT/branch;out.mkdir(exist_ok=True)
    manifest[branch]={'sha':sha,'sources':{}}
    for rel in paths:
        path='client/Assets/Scripts/'+rel
        t=git('show',ref+':'+path)
        (out/(rel.replace('/','__'))).write_text(t,encoding='utf-8')
        manifest[branch]['sources'][path]=hashlib.sha256(t.encode()).hexdigest()
    entry=git('show',ref+':client/Assets/Scripts/UI/Player/UIPlayerInfo.cs').splitlines()
    print(branch,sha)
    for i,l in enumerate(entry):
        if 'private void OnBtnCardBookTrigger' in l:
            print('\n'.join(f'{j+1}: {entry[j]}' for j in range(i,min(i+30,len(entry)))))
    e=git('show',ref+':client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs')
    print('has_51ee_selector=', 'ResolveAutoBookId' in e, 'has_festival_redirect=', 'TryRedirectToFestival' in e)
    lang=git('show',ref+':gdconfig/tsv/i18n/Text__Text.tsv')
    hits=[]
    for n,line in enumerate(lang.splitlines(),1):
        if '海域藏品' in line:
            cells=line.split('\t');hits.append({'line':n,'key':cells[0],'matching_cells':[(i,x) for i,x in enumerate(cells) if '海域藏品' in x]})
    (out/'海域藏品文本命中.json').write_text(json.dumps(hits,ensure_ascii=False,indent=2),encoding='utf-8')
    print('sea_text_hits=',json.dumps(hits[:15],ensure_ascii=False))
    book=git('show',ref+':gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv')
    (out/'CardGallaryBook.tsv').write_text(book,encoding='utf-8')
    print('BOOK=',book[:5500])
(ROOT/'sources.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')

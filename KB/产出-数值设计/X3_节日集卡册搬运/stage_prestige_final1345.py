import csv,io,json,subprocess,hashlib
from pathlib import Path
root=Path(__file__).parent;out=root/'续册开发_20261120/定案_1345'
receipt={}
for label,name in [('df','cardbook-prestige-20261120'),('master','cardbook-prestige-master-20261120')]:
    w=Path(r'D:\X3Worktrees')/name
    def git(*args):return subprocess.check_output(['git','-C',str(w),*args])
    assert git('branch','--show-current').decode().strip()=='feature/'+name
    assert not git('diff','--cached','--name-only')
    checks={}
    for filename,keycol,allow in [
        ('CardGallaryBook__CardGallaryBook.tsv','Id',{'1081002':{'PrestigeBookRewards'}}),
        ('CardGallaryGroup__CardGallaryGroup.tsv','Id',{str(i):{'RewardsFollow','RewardsFollowExtra'} for i in range(11071017,11071023)})]:
        rel='gdconfig/tsv/'+filename
        old=list(csv.reader(io.StringIO(git('show','HEAD:'+rel).decode('utf-8')),delimiter='\t'))
        new=list(csv.reader(io.StringIO((w/rel).read_text(encoding='utf-8')),delimiter='\t'))
        assert old[:6]==new[:6] and len(old)==len(new)
        h=old[5];ki=h.index(keycol);n=0
        for a,b in zip(old[6:],new[6:]):
            assert len(a)==len(b)
            for i,(av,bv) in enumerate(zip(a,b)):
                if av!=bv:assert h[i] in allow.get(a[ki],set()),(filename,a[ki],h[i]);n+=1
        checks[filename]={'only_authorized_cells_changed':True,'cells':n}
    rel='gdconfig/tsv/Reward__Reward.tsv';old=git('show','HEAD:'+rel);new=(w/rel).read_bytes()
    assert new.startswith(old) and len(new[len(old):].splitlines())==11
    checks['Reward__Reward.tsv']={'original_bytes_preserved':True,'appended_rows':11}
    rel='gdconfig/tsv/i18n/Text__Text.tsv'
    old=git('show','HEAD:'+rel).splitlines();new=(w/rel).read_bytes().splitlines()
    assert len(old)==len(new)
    differences=[(a,b) for a,b in zip(old,new) if a!=b]
    assert len(differences)==1 and differences[0][0].startswith(b'TXT_CardBook_Prestige_Confirm\t')
    checks['i18n']={'only_existing_confirm_key_changed':True,'languages':16}
    cfg=w/'client/Assets/Res/Config/ProtoGen'
    keys=['CardGallaryBook.bytes','CardGallaryGroup.bytes','Reward.bytes']+['i18n/'+p.name for p in (cfg/'i18n').glob('*.bytes')]
    manifest=cfg/'AllTableDataMd5.txt';old=git('show','HEAD:client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt')
    def key(line):return line.split(b':',1)[0].strip().decode().replace('\\','/')
    replacements={key(line):line for line in manifest.read_bytes().splitlines() if key(line) in keys}
    assert len(replacements)==len(keys)
    ending=b'\r\n' if b'\r\n' in old else b'\n'
    manifest.write_bytes(ending.join(replacements.get(key(line),line) for line in old.splitlines())+ending)
    sourcepaths=[
      'client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs',
      'server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.Prestige.cs',
      'server/Tests/GameServer/CardBookPrestigeTest.cs',
      'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv','gdconfig/tsv/CardGallaryGroup__CardGallaryGroup.tsv',
      'gdconfig/tsv/Reward__Reward.tsv','gdconfig/tsv/i18n/Text__Text.tsv',
      'client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt']
    paths=sourcepaths+['client/Assets/Res/Config/ProtoGen/'+k for k in keys]
    for p in paths:assert (w/p).is_file(),p
    # Confirm staged bytes are the exact official outputs, not handwritten cache patches.
    official=Path(r'D:\X3Export')/name/'official-final1345/ProtoGen'
    for k in keys:assert (cfg/k).read_bytes()==(official/k).read_bytes(),k
    subprocess.run(['git','-C',str(w),'add','--sparse','--',*paths],check=True)
    checks['staged_files']=git('diff','--cached','--name-only').decode().splitlines()
    receipt[label]=checks
(out/'配置增量核查.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False,indent=2))

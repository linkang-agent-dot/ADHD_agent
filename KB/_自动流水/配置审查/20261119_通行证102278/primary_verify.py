"""Read-only fixed-commit excerpts for root verification of review findings."""
from pathlib import Path
import csv, io, json, subprocess, re
ROOT=Path(__file__).parent
REPO=r'C:\x3-project'
REF='acd9aac0c2671d4fea4998b340fba76728b35741'
def git(*a):
    p=subprocess.run(['git','-C',REPO,*a],capture_output=True,encoding='utf-8',errors='replace',timeout=120)
    if p.returncode: raise RuntimeError(p.stderr)
    return p.stdout
def show(path): return git('show',f'{REF}:{path}')
def snippet(path,lo,hi):
    ls=show(path).splitlines()
    return '\n'.join(f'{i+1}: {ls[i]}' for i in range(max(0,lo-1),min(hi,len(ls))))
def table(path,ids):
    rows=list(csv.reader(io.StringIO(show('gdconfig/tsv/'+path)),delimiter='\t'))
    header=next(r for r in rows if r and r[0].casefold()=='id')
    return [dict(zip(header,r)) for r in rows if r and r[0] in ids]

if __name__=='__main__':
    rows=[]
    for f in sorted(ROOT.glob('ledger_part*.csv')):
        for r in csv.DictReader(f.open(encoding='utf-8-sig',newline='')):
            if r['结论']=='不通过': rows.append(dict(file=f.name,**r))
    (ROOT/'all_failures.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    for r in rows:
        if r['条目ID'] in ['PC-061','must-check-125','must-check-137','must-check-039','bug-lib-005','precheck-list-022']:
            print(r['条目ID'],r['证据'])
    names=git('ls-tree','-r','--name-only',REF,'--','server/GameServer.Hotfix','client/Assets/Scripts','gdconfig/Tools').splitlines()
    selected=[p for p in names if p.rsplit('/',1)[-1] in ['CfgProtoTextEx.cs','CfgHelper.cs','ActivityMeta.cs','ActivityMeta.BattlePassScore.cs','ActivityUtils.cs','ErrCode.cs','UIActvBattlePassPop.cs','ErrCode.Activity.cs','ErrCode.Gift.cs','LanguageUtils.cs','LangUtil.cs']]
    print('FILES',json.dumps(selected,ensure_ascii=False))
    save={}
    for path in selected:
        text=show(path)
        wanted=[]
        needles=['TXT_Pack_Tag_','ApplyItemRecycleToEndow','ActivityAlreadyGetReward','ActivityCfgNotFound','ActivityIsNotOpened','ErrorCodeGiftNotBuy','GetText(', 'GetLC(', 'CheckAndConvertCfgTxtToEmpty','packCfg.Tag','CoderTID','Text.I(', 'GetString(']
        if path.endswith('/ActivityMeta.cs'): needles=['ApplyItemRecycleToEndow','ItemRecycle','SendEndowItem']
        if path.endswith('/ActivityUtils.cs'): needles=['CheckNeedDouble','ApplyItemRecycleToEndowItems']
        if path.endswith('/CfgProtoTextEx.cs'): needles=['TXT_Pack_Tag_']
        lines=text.splitlines()
        indices=set()
        for i,line in enumerate(lines):
            if any(n in line for n in needles): indices.update(range(max(0,i-3),min(len(lines),i+6)))
        result='\n'.join(f'{i+1}: {lines[i]}' for i in sorted(indices))
        save[path]=result
    (ROOT/'primary_code_excerpts.json').write_text(json.dumps(save,ensure_ascii=False,indent=2),encoding='utf-8')
    print('AO',json.dumps(table('ActvOnline__ActvOnline.tsv',{'102278','108502','102270'}),ensure_ascii=False))
    print('PACK',json.dumps(table('Pack__Pack.tsv',{'208561','208562'}),ensure_ascii=False))
    print('RECYCLE_REWARD',json.dumps(table('Reward__Reward.tsv',{'16007099'}),ensure_ascii=False))

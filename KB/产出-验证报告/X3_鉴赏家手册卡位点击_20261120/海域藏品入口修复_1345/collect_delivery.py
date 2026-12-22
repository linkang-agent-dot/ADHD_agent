import hashlib,json,re,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).parent
versions=json.loads((ROOT/'versions.json').read_text(encoding='utf-8'))
def git(wt,*args):return subprocess.check_output(['git','-C',str(wt),*args]).decode('utf-8-sig').strip()
def body(text,needle):
    start=text.index('{',text.index(needle));depth=1;i=start+1
    while depth:
        if text[i]=='{':depth+=1
        elif text[i]=='}':depth-=1
        i+=1
    return text[start+1:i-1]
receipts=[];logs=[];targets={}
for tag,v in versions.items():
    wt=Path(v['worktree']);sha=git(wt,'rev-parse','HEAD');branch=git(wt,'branch','--show-current');base=v['base']
    assert git(wt,'rev-parse','HEAD^')==base
    assert not git(wt,'status','--porcelain')
    assert not git(wt,'log',f'origin/{branch}..HEAD','--oneline')
    remote=git(wt,'ls-remote','origin','refs/heads/'+branch).split()[0];assert remote==sha
    paths=git(wt,'diff','--name-only',base,sha).splitlines()
    expected=['client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs','client/Assets/Scripts/UI/Player/UIPlayerInfo.cs']
    if tag=='master':expected.insert(1,'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs')
    assert paths==expected,(tag,paths)
    entry=wt/expected[0]
    before=(ROOT/'before'/tag/expected[0]).read_text(encoding='utf-8-sig')
    after=entry.read_text(encoding='utf-8-sig')
    old=body(before,'private int ResolveAutoBookId()');old=old[old.index('            if (!IsFestivalBook(auto))'):]
    extracted=body(after,'public static int ResolveOrdinaryEntryBookId(int autoBookId)')
    assert re.sub(r'\bauto\b','autoBookId',old).strip()==extracted.strip()
    assert 'm_ResolvingAutoBook = true;' in body(after,'private int ResolveAutoBookId()')
    assert 'm_ResolvingAutoBook = false;' in body(after,'private int ResolveAutoBookId()')
    build=Path(f'D:/SeaEntry_20261120/{tag}');r=json.loads((build/'result.json').read_text(encoding='utf-8'))
    assert r['compiled'] and r['exit_code']==0 and not r['errors'] and r['tree']==git(wt,'rev-parse','HEAD^{tree}')
    log=(build/'compile.log').read_text(encoding='utf-8');warnings=len(re.findall(r'\bwarning [A-Z]+\d+',log));shutil.copy2(build/'compile.log',ROOT/f'compile-{tag}.log');logs.append(f'[{tag}] commit={sha} exit=0 errors=0 warnings={warnings}\n'+log)
    for p in paths:
        local=wt/p;frozen=build/'src'/p
        assert frozen.read_text(encoding='utf-8-sig')==local.read_text(encoding='utf-8-sig')
        targets[str(local)]=hashlib.sha256(local.read_bytes()).hexdigest()
    diff=git(wt,'diff',base,sha);(ROOT/f'diff-{tag}.patch').write_text(diff+'\n',encoding='utf-8')
    mr=json.loads((ROOT/f'mr-{tag}.json').read_text(encoding='utf-8'));assert mr['sha']==sha and mr['draft']
    receipts.append({'target':v['target'],'base':base,'sha':sha,'branch':branch,'remote_sha':remote,'unpublished_commits':0,'worktree_clean':True,'mr':mr['web_url'],'draft':True,'source_count':r['source_count'],'compile_errors':0,'compile_warnings':warnings,'extracted_filter_matches_previous_body':True,'runtime':'未实机：B占用共享Unity，等待leader交接','effect':'客户端热更代码；手册资源修复另随关联MR AB同批发布'})
(ROOT/'delivery.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'build-combined.log').write_text('\n\n'.join(logs),encoding='utf-8')
m=json.loads((ROOT/'gui-evidence.json').read_text(encoding='utf-8'));m['targets']=targets;m['build']={'status':'pass','exit_code':0,'path':str(ROOT/'build-combined.log')};m['runtime_status']='未实机：已申请B之后交接，未获共享Unity使用/临时C#叠加授权';m['runtime']=[];(ROOT/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipts,ensure_ascii=False))

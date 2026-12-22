"""受控临时分支：全量在途+目标差异+运行目录原像，精确回退，未知后改即停。

本工具不授权任何操作。主仓switch/restore须先由leader批准并停Editor/三服。
snapshot/verify只读主仓；测试使用独立fixture。不会git clean或删除备份。
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

os.environ['GIT_OPTIONAL_LOCKS']='0'
def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args])
def digest(path):
    if not path.is_file(): return None
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
def current(repo):
    return git(repo,'status','--porcelain=v1','-z','-uall')
def dirty_paths(raw):
    parts=raw.split(b'\0');result=[];i=0
    while i<len(parts):
        e=parts[i]
        if len(e)>3:
            result.append(e[3:].decode('utf-8'))
            if e[:1] in (b'R',b'C'):
                i+=1;result.append(parts[i].decode('utf-8'))
        i+=1
    return result
def safe(repo,rel):
    p=(repo/rel).resolve()
    assert p.is_relative_to(repo.resolve()),rel
    return p
def index_path(repo):
    p=Path(git(repo,'rev-parse','--git-path','index').decode().strip())
    return p if p.is_absolute() else repo/p
def top_runtime_files(repo,roots):
    return {p.relative_to(repo).as_posix() for rel in roots for p in safe(repo,rel).iterdir()
            if p.is_file() and p.suffix.lower() in {'.dll','.pdb','.exe','.json','.config','.mdb'}}
def snapshot(a):
    repo,out=Path(a.repo),Path(a.out)
    assert not out.exists(),'新snapshot必须用新目录'
    out.mkdir(parents=True)
    raw=current(repo)
    paths=set(git(repo,'diff','--name-only','--no-renames','-z','HEAD',a.candidate).decode().strip('\0').split('\0'))|set(dirty_paths(raw))
    paths.update(top_runtime_files(repo,a.runtime_top or []))
    for rel in a.runtime or []:
        folder=safe(repo,rel)
        assert folder.is_dir(),folder
        paths.update(p.relative_to(repo).as_posix() for p in folder.rglob('*') if p.is_file())
    paths.discard('')
    files={}
    for rel in sorted(paths):
        path=safe(repo,rel);h=digest(path);files[rel]=h
        if h is not None:
            target=out/'original'/rel;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(path,target)
            assert digest(target)==h,rel
    (out/'status.nul').write_bytes(raw)
    shutil.copy2(index_path(repo),out/'index.original')
    info={'repo':str(repo),'branch':git(repo,'branch','--show-current').decode().strip(),
          'head':git(repo,'rev-parse','HEAD').decode().strip(),
          'candidate':git(repo,'rev-parse',a.candidate).decode().strip(),'files':files,
          'runtime_roots':a.runtime or [],'runtime_top':a.runtime_top or [],'status_sha256':hashlib.sha256(raw).hexdigest()}
    save(out/'snapshot.json',info)
    print(json.dumps({'snapshot_files':len(files),'existing':sum(h is not None for h in files.values()),'status_sha256':info['status_sha256']}))
def verify(a):
    repo,out=Path(a.repo),Path(a.out);info=read(out/'snapshot.json')
    assert git(repo,'branch','--show-current').decode().strip()==info['branch']
    assert git(repo,'rev-parse','HEAD').decode().strip()==info['head']
    bad=[p for p,h in info['files'].items() if digest(safe(repo,p))!=h]
    assert not bad,('byte mismatches',bad[:20])
    assert current(repo)==(out/'status.nul').read_bytes(),'porcelain bytes differ'
    print(json.dumps({'verified_files':len(info['files']),'byte_mismatches':0,'status_equal':True,'head':info['head']}))
def refresh(a):
    """切换前补入额外运行原像/更新候选；既有备份不覆盖。"""
    repo,out=Path(a.repo),Path(a.out)
    assert not (out/'trial.json').exists(),'trial已开始，禁止改基线'
    verify(a)
    info=read(out/'snapshot.json')
    previous=dict(info,files=dict(info['files']))
    candidate=git(repo,'rev-parse',a.candidate or info['candidate']).decode().strip()
    paths=set(git(repo,'diff','--name-only','--no-renames','-z','HEAD',candidate).decode().strip('\0').split('\0'))
    roots=list(dict.fromkeys(info['runtime_roots']+(a.runtime or [])))
    tops=list(dict.fromkeys(info.get('runtime_top',[])+(a.runtime_top or [])))
    paths.update(top_runtime_files(repo,tops))
    for rel in roots:
        folder=safe(repo,rel)
        assert folder.is_dir(),folder
        paths.update(p.relative_to(repo).as_posix() for p in folder.rglob('*') if p.is_file())
    paths.discard('')
    for rel in sorted(paths-set(info['files'])):
        path=safe(repo,rel);h=digest(path);info['files'][rel]=h
        if h is not None:
            target=out/'original'/rel;assert not target.exists(),rel
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
            assert digest(target)==h,rel
    history=out/'snapshot-history';history.mkdir(exist_ok=True)
    save(history/('%03d.json'%len(list(history.glob('*.json')))),previous)
    info.update(candidate=candidate,runtime_roots=roots,runtime_top=tops)
    save(out/'snapshot.json',info)
    verify(a)
    print(json.dumps({'candidate':candidate,'added_paths':len(info['files'])-len(previous['files'])}))

def switch(a):
    assert a.approved,'必须先取得leader对本次方案的明确批准'
    verify(a)
    repo,out=Path(a.repo),Path(a.out);info=read(out/'snapshot.json')
    assert a.branch and a.branch.startswith('local/fishing-')
    save(out/'trial.json',{'branch':a.branch,'candidate':info['candidate'],'state':'switching'})
    git(repo,'switch','--force','-c',a.branch,info['candidate'])
    info2={'branch':a.branch,'candidate':info['candidate'],'state':'switched','index_sha256':digest(index_path(repo))}
    save(out/'trial.json',info2)
    record(a)
def record(a):
    repo,out=Path(a.repo),Path(a.out);info=read(out/'snapshot.json');trial=read(out/'trial.json')
    assert git(repo,'branch','--show-current').decode().strip()==trial['branch']
    assert git(repo,'rev-parse','HEAD').decode().strip()==trial['candidate']
    dirty=set(dirty_paths(current(repo)))
    allowed=set(read(Path(a.allow_new_list))) if a.allow_new_list else set()
    unexpected=dirty-set(info['files'])-allowed
    assert not unexpected,('新增源码路径需owner逐项核实后提供--allow-new-list',sorted(unexpected))
    paths=set(info['files'])|dirty
    paths.update(top_runtime_files(repo,info.get('runtime_top',[])))
    for rel in info['runtime_roots']:
        paths.update(p.relative_to(repo).as_posix() for p in safe(repo,rel).rglob('*') if p.is_file())
    save(out/'after.json',{p:digest(safe(repo,p)) for p in sorted(paths)})
    print('已登记受控运行改动；回退前的再次登记由owner逐项核对新增路径。')
def restore(a):
    assert a.approved,'必须先取得leader对本次方案的明确批准'
    repo,out=Path(a.repo),Path(a.out);info=read(out/'snapshot.json');trial=read(out/'trial.json');after=read(out/'after.json')
    assert git(repo,'branch','--show-current').decode().strip()==trial['branch']
    assert git(repo,'rev-parse','HEAD').decode().strip()==trial['candidate']
    assert digest(index_path(repo))==trial['index_sha256'],'主仓index被其他操作改过，停'
    unknown=set(dirty_paths(current(repo)))-set(after)
    assert not unknown,('未登记的新路径，先核归属',sorted(unknown))
    changed=[p for p,h in after.items() if digest(safe(repo,p))!=h]
    assert not changed,('登记后又有修改，停',changed[:20])
    # 先逐字节保留本轮所有现场，未知变更绝不依靠git clean抹掉。
    for rel,h in after.items():
        if h is not None:
            target=out/'trial-preserved'/rel;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(safe(repo,rel),target)
    git(repo,'switch','--force',info['branch'])
    assert git(repo,'rev-parse','HEAD').decode().strip()==info['head']
    for rel in sorted(after):
        path=safe(repo,rel)
        h=info['files'].get(rel)
        if h is not None:
            path.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(out/'original'/rel,path)
        elif path.is_file():
            # 仅移动本轮新增；保留到隔离目录，不删除。
            target=out/'quarantine'/rel;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.move(str(path),str(target))
    shutil.copy2(out/'index.original',index_path(repo))
    verify(a)
    trial['state']='source_and_runtime_restored'
    save(out/'trial.json',trial)
    print('源码、在途、运行目录已还原；三服启动、Unity重编及原号登录须另验。')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['snapshot','verify','refresh','switch','record','restore'])
    p.add_argument('--repo',required=True);p.add_argument('--out',required=True)
    p.add_argument('--candidate');p.add_argument('--branch');p.add_argument('--runtime',action='append');p.add_argument('--runtime-top',action='append');p.add_argument('--allow-new-list');p.add_argument('--approved',action='store_true')
    a=p.parse_args()
    assert not Path(a.out).resolve().is_relative_to(Path(a.repo).resolve())
    globals()[a.action](a)
if __name__=='__main__':main()

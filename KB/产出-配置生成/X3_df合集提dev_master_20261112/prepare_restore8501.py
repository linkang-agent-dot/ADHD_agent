import hashlib,json,os,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent/'restore8501';HERE.mkdir(exist_ok=True)
REPO=r'C:\x3-project';WT=Path(r'D:\x3p-wt-bf-digkeys-shop8501-df-20261112');branch='fix/bf-digkeys-shop8501-df-20261112'
env={**os.environ,'GIT_LFS_SKIP_SMUDGE':'1','PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def git(*args,data=None,envx=env):return subprocess.check_output(['git','-C',REPO,*args],input=data,env=envx)
dstbase=git('rev-parse','origin/dev_festival').decode().strip();source=git('rev-parse','origin/master').decode().strip();path='gdconfig/tsv/ActvExchange__ActvExchange.tsv'
assert git('config','--get','merge.tsv3way.driver').strip()
assert not WT.exists(),'reuse existing worktree only after inspecting its state'
subprocess.run(['git','-C',REPO,'worktree','add','--no-checkout','-b',branch,str(WT),'origin/dev_festival'],check=True,env=env)
subprocess.run(['git','-C',str(WT),'config','--worktree','core.sparseCheckout','true'],check=True)
patterns=['/.gitattributes','/.gitmodules','/AGENTS.md','/.githooks/','/.agents/skills/displaykey/','/scripts/','/gdconfig/tsv/','/gdconfig/Tools/','/gdconfig/data/','/gdconfig/scripts/','/gdconfig/.gitattributes','/client/Assets/Scripts/CSShared/Common/Cfg/','/client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs','/client/Assets/Editor/Config/','/client/Assets/Res/Config/DisplayKey/']
subprocess.run(['git','-C',str(WT),'sparse-checkout','set','--no-cone','--stdin'],input=('\n'.join(patterns)+'\n').encode(),check=True,env=env)
subprocess.run(['git','-C',str(WT),'checkout',branch],check=True,env=env)
assert subprocess.check_output(['git','-C',str(WT),'branch','--show-current']).decode().strip()==branch
assert not subprocess.check_output(['git','-C',str(WT),'status','--porcelain']).strip()
old=git('show',dstbase+':'+path);rawsource=git('show',source+':'+path)
ids=[b'850101',b'850102',b'850103'];rows={}
for key in ids:
    rr=[r for r in rawsource.splitlines(keepends=True) if r.split(b'\t',1)[0]==key];assert len(rr)==1 and rr[0].endswith(b'\n');rows[key]=rr[0]
    assert rr[0].split(b'\t')[1]==b'8501'
    assert not any(r.split(b'\t',1)[0]==key for r in old.splitlines())
assert old.endswith(b'\n')
new=old+b''.join(rows[k] for k in ids)
# Build a local source-view commit with only the exact three origin/master byte rows.
temp=Path(r'D:\X3Export\restore8501-source-index');assert not temp.exists()
e={**env,'GIT_INDEX_FILE':str(temp)}
git('read-tree',dstbase,envx=e)
blob=git('hash-object','-w','--stdin',data=new).decode().strip()
git('update-index','--add','--cacheinfo','100644',blob,path,envx=e)
tree=git('write-tree',envx=e).decode().strip()
head=git('commit-tree',tree,'-p',dstbase,data=b'X3NEW-row-source-view restore exact master 850101-850103\n').decode().strip()
changed=git('diff','--name-only',dstbase,head).decode().splitlines();assert changed==[path],changed
num=git('diff','--numstat',dstbase,head).decode().strip();assert num.startswith('3\t0\t'),num
report={'source_master':source,'df_base':dstbase,'source_view_head':head,'source_view_description':'local Git object only, not pushed; df baseline plus exact master three byte rows','branch':branch,'wt':str(WT),'file':path,'row_sha256':{k.decode():hashlib.sha256(v).hexdigest() for k,v in rows.items()},'numstat':num}
(HERE/'source_view.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'master_three_rows.tsv').write_bytes(b''.join(rows[k] for k in ids))
print(json.dumps(report,ensure_ascii=False),flush=True)

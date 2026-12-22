"""Project an audited full merge tree into disjoint, reviewable topic commits.

No cherry-pick, checkout, working-tree/index mutation, or source-side selection.
The complete true 3-way merge remains the audit anchor. Topic commits have the
frozen destination parent and contain only their declared canonical-result paths.
This is content projection for review; it does NOT claim whole-source ancestry.
"""
import argparse, hashlib, json, os, subprocess
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(__doc__)
    ap.add_argument('--repo',required=True);ap.add_argument('--plan',required=True);ap.add_argument('--out',required=True)
    ap.add_argument('--branch-suffix',default='')
    a=ap.parse_args();repo=Path(a.repo).resolve();out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
    plan=json.loads(Path(a.plan).read_text(encoding='utf-8-sig'));base=plan['dev'];full=plan['full_tree']
    def git(*args,data=None,env=None):
        return subprocess.check_output(['git','-C',str(repo),*args],input=data,env=env)
    def entries(ref):
        result={}
        for row in git('ls-tree','-rz',ref).split(b'\0'):
            if not row:continue
            left,path=row.split(b'\t',1);mode,kind,oid=left.split()
            result[path.decode('utf-8')]=(mode,kind,oid)
        return result
    b,f=entries(base),entries(full)
    delta={p for p in b.keys()|f.keys() if b.get(p)!=f.get(p)}
    declared=[p for part in plan['parts'] for p in part['paths']]
    assert len(declared)==len(set(declared)) and set(declared)==delta
    assert len(delta)==plan['total_files']
    before_head=git('rev-parse','HEAD');before_tree=git('write-tree')
    def tree_for(index,paths):
        assert not index.exists(),index
        env=os.environ.copy();env['GIT_INDEX_FILE']=str(index)
        git('read-tree',base,env=env)
        records=[]
        for p in paths:
            if p in f:
                mode,kind,oid=f[p];assert kind==b'blob' and mode in (b'100644',b'100755')
                records.append(mode+b' '+oid+b'\t'+p.encode()+b'\0')
            else:records.append(b'0 '+b'0'*40+b'\t'+p.encode()+b'\0')
        git('update-index','-z','--index-info',data=b''.join(records),env=env)
        return git('write-tree',env=env).decode().strip()
    results=[];total=len(plan['parts'])
    for part in plan['parts']:
        n=part['number'];assert part['file_count']==len(part['paths'])<=80
        tree=tree_for(out/f'part{n:02}.index',part['paths'])
        msg=f"X3NEW-df11→dev拆分第{n}/{total}份：{part['title']}\n\nCanonical 3-way result {full}; frozen dev {base}; no cherry-pick.\n"
        commit=git('commit-tree',tree,'-p',base,data=msg.encode()).decode().strip()
        branch=f"review/df11-dev-p{n:02}-{part['key']}{a.branch_suffix}-20261105"
        git('update-ref','refs/heads/'+branch,commit,'0'*40)
        actual=git('diff','--name-only',base,commit).decode().splitlines()
        assert set(actual)==set(part['paths']) and len(actual)<=80
        item={**part,'branch':branch,'commit':commit,'tree':tree,'parent':base}
        results.append(item)
        (out/f'part{n:02}_paths.md').write_text('\n'.join(['# '+part['title'],'',f'{len(actual)} files','']+['- `'+p+'`' for p in actual])+'\n',encoding='utf-8')
    combined=tree_for(out/'combined.index',declared)
    assert combined==full,(combined,full)
    assert git('rev-parse','HEAD')==before_head and git('write-tree')==before_tree
    receipt={**plan,'parts':results,'combined_tree':combined,'missing':[],'duplicates':[],'exact_full_tree_match':True,
             'ancestry_note':'Review topic commits project canonical content from full 3-way anchor; they do not individually merge the entire df11 ancestry.'}
    path=out/'projection_receipt.json';assert not path.exists()
    path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps([{k:v for k,v in part.items() if k!='paths'} for part in results],ensure_ascii=False,indent=2))
if __name__=='__main__':main()

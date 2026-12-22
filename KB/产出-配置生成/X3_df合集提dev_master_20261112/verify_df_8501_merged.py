import hashlib,json,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent/'restore8501'
def git(*args):return subprocess.check_output(['git','-C',r'C:\x3-project',*args])
tip=git('rev-parse','origin/dev_festival').decode().strip();merge='bcd7c9cb1d9c00ca288e2d0fa47e2ce92fe47faf'
subprocess.run(['git','-C',r'C:\x3-project','merge-base','--is-ancestor',merge,tip],check=True)
table=git('show',tip+':gdconfig/tsv/ActvExchange__ActvExchange.tsv');source=json.loads((here/'source_view.json').read_text(encoding='utf-8'));actual={}
for k,sha in source['row_sha256'].items():
    rows=[r for r in table.splitlines(keepends=True) if r.split(b'\t',1)[0].decode()==k];assert len(rows)==1 and hashlib.sha256(rows[0]).hexdigest()==sha;actual[k]=sha
result={'origin_dev_festival':tip,'merge_commit':merge,'ancestor_check_exit':0,'row_sha256_matches_master':actual}
(here/'df_merged_branch_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
v=json.loads((here/'final_verification.json').read_text(encoding='utf-8'))
for t,d in v.items():print(t,'AI comments for new tip',len(d['new_source_ai_comments']),[{'id':n['id'],'author':n['author'],'first_line':n['body'].splitlines()[0]} for n in d['new_source_ai_comments']])

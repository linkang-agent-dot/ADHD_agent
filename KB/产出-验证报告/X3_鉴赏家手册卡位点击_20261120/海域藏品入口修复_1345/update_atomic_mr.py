import hashlib,json,re,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent))
from mr_ops import request
WT=Path('D:/X3Worktrees/cardbook-sea-entry-master-20261120')
def git(*a):return subprocess.check_output(['git','-C',str(WT),*a]).decode('utf-8-sig').strip()
def save(name,obj):(ROOT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
sha=git('rev-parse','HEAD');base=json.loads((ROOT/'versions.json').read_text(encoding='utf-8'))['master']['base']
assert not git('diff',base,sha,'--','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs')
expected={'client/Assets/Scripts/UI/Player/UIPlayerInfo.cs','client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs'}
assert set(git('diff','--name-only',base,sha).splitlines())==expected
assert git('ls-remote','origin','refs/heads/fix/cardbook-sea-entry-master-20261120').split()[0]==sha
assert not git('log','origin/fix/cardbook-sea-entry-master-20261120..HEAD','--oneline')
build=Path('D:/SeaEntry_20261120/master-v2');r=json.loads((build/'result.json').read_text(encoding='utf-8'))
assert r['compiled'] and r['exit_code']==0 and not r['errors'] and r['tree']==git('rev-parse','HEAD^{tree}')
m=request('GET','/projects/2859/merge_requests/5953');assert m['sha']==sha and m['state']=='opened' and m['draft']
diffs=request('GET','/projects/2859/merge_requests/5953/diffs?per_page=100')
assert isinstance(diffs,list) and {d['new_path'] for d in diffs}==expected
save('mr-master-v2-diffs.json',diffs)
desc=re.sub(r'^- 按leader13:45指令删除.*\n','- 本MR仅修改UIPlayerInfo与UICardBookEntrance两个入口文件，不改UICardBookHandbook；旧3行删除只在!5944与17行prefab预绑定原子提交，入口MR可独立合入。\n',m['description'],flags=re.M)
desc=desc.replace('D:/SeaEntry_20261120/master/compile.log','D:/SeaEntry_20261120/master-v2/compile.log')
m=request('PUT','/projects/2859/merge_requests/5953',{'description':desc})
assert m['sha']==sha and m['draft'];save('mr-master-v2.json',m);(ROOT/'mr-master-v2.md').write_text(desc,encoding='utf-8')
marker=f'已在 {sha[:11]} 修正范围串入问题'
notes=request('GET','/projects/2859/merge_requests/5953/notes?per_page=100')
found=[n for n in notes if marker in n.get('body','')]
assert len(found)<=1
if found:note=found[0]
else:
    body=f'{marker}：已恢复UICardBookHandbook.cs原有3行，!5953净diff现在只有UIPlayerInfo和UICardBookEntrance两个文件（11增4删），与df !5954一致。删除旧3行仅保留在!5944，与17行prefab绑定原子生效，不再依赖另一MR的合入顺序。本次commit全量离线重编0错误；入口仍未实机，MR保持Draft，等待B交回Unity后验证。'
    note=request('POST','/projects/2859/merge_requests/5953/notes',{'body':body})
save('mr-master-v2-reply.json',note)
old=json.loads((ROOT/'delivery.json').read_text(encoding='utf-8'));old[0].update(sha=sha,remote_sha=sha,handbook_changed_from_base=False,net_files=sorted(expected),compile_errors=0,source_count=r['source_count'],compile_log=str(build/'compile.log'),review_reply_id=note['id'])
save('delivery-v2.json',old)
shutil.copy2(build/'compile.log',ROOT/'compile-master-v2.log')
combined=(ROOT/'compile-master-v2.log').read_text(encoding='utf-8')+'\n\n[df unchanged]\n'+(ROOT/'compile-df.log').read_text(encoding='utf-8')
(ROOT/'build-combined-v2.log').write_text(combined,encoding='utf-8')
manifest=json.loads((ROOT/'gui-evidence.json').read_text(encoding='utf-8'))
manifest['targets']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in manifest['targets'] if not p.endswith('UICardBookHandbook.cs')}
manifest['build']={'status':'pass','exit_code':0,'path':str(ROOT/'build-combined-v2.log')}
(ROOT/'gui-evidence.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'sha':sha,'draft':m['draft'],'net_files':sorted(expected),'compile_errors':0,'comment_id':note['id'],'url':m['web_url']},ensure_ascii=False))

import argparse,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['dev','master']);a=ap.parse_args()
WT=Path(fr'D:\x3p-wt-bf-df-sync-{a.target}-20261112')
inv=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
base=inv['tips']['dev'] if a.target=='dev' else 'fc3f9aa1f5390641bba64041739cefe6532a0353'
def git(*args):return subprocess.check_output(['git','-C',str(WT),*args]).decode().strip()
assert git('branch','--show-current')==f'feature/bf-df-sync-{a.target}-20261112'
assert not git('status','--porcelain'),'do not merge over in-flight edits'
target=git('rev-parse','origin/'+a.target)
incoming=git('diff','--name-only',base,target).splitlines()
protected=['gdconfig/tsv/','gdconfig/Tools/','client/Assets/TFWConfig/Protobuf/']
assert not [f for f in incoming if any(f.startswith(p) for p in protected)],'new target changes validation inputs; re-audit before merge commit'
msg=HERE/f'{a.target}_target_sync_message.txt'
msg.write_text(f'X3NEW-黑五合集保留{a.target}最新目标修复\n\n以真3-way合入目标{target}。保留目标新增修复及TABLE_DATA_VERSION；合集网络MESSAGE字段来自官方协议生成，配置/导表输入未变。\n',encoding='utf-8')
log=HERE/f'{a.target}_target_sync.log'
with log.open('wb') as f:
    p=subprocess.run(['git','-C',str(WT),'merge','--no-ff','--no-commit',target],stdout=f,stderr=subprocess.STDOUT)
    assert p.returncode==0,'merge needs inspection; see '+str(log)
    merge_head=subprocess.run(['git','-C',str(WT),'rev-parse','--verify','MERGE_HEAD'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    if merge_head.returncode==0:
        p=subprocess.run(['git','-C',str(WT),'commit','-q','-F',str(msg)],stdout=f,stderr=subprocess.STDOUT)
        assert p.returncode==0,'target sync commit failed; see '+str(log)
tip=git('rev-parse','HEAD')
receipt={'target':target,'original_target':base,'incoming_files':incoming,'tip':tip,'merge_commit':git('log','--merges','-1','--format=%H'),'parents':git('show','-s','--format=%P','HEAD').split(),'tsv_export_inputs_unchanged':True,'log':str(log)}
(HERE/f'{a.target}_target_sync.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False),flush=True)

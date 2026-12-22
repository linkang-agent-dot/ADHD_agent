"""Run standalone export input variants in one isolated non-Unity worktree."""
import datetime, hashlib, json, os, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WT=Path(r'D:\X3Worktrees\df11-split-export-20261105')
plan=json.loads((ROOT/'parts/projection_receipt.json').read_text(encoding='utf-8'))
def git(*args):return subprocess.check_output(['git','-C',str(WT),*args])
env=os.environ.copy();env.update(PYTHONIOENCODING='utf-8',GIT_LFS_SKIP_SMUDGE='1',GIT_HOOK_NO_MSGBOX='1',X3_CLIENT_ROOT=str(WT/'client'))
variants=[('baseline',plan['dev'])]+[(f'part{p["number"]:02}',p['commit']) for p in plan['parts'] if p['number'] in (6,7,8)]
receipts={}
for name,ref in variants:
    assert not git('status','--porcelain','-uall').strip(), 'Unexpected worktree changes before '+name
    subprocess.run(['git','-C',str(WT),'checkout','--detach',ref],check=True,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    out=ROOT/'standalone_exports'/name;out.mkdir(parents=True,exist_ok=True)
    start=datetime.datetime.now().astimezone().isoformat()
    q=subprocess.run(['python','-X','utf8','ExportTable.py'],cwd=WT/'gdconfig/Tools/table_exporter',env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (out/'ExportTable.log').write_bytes(q.stdout)
    receipt={'ref':ref,'tree':git('rev-parse',ref+'^{tree}').decode().strip(),'command':['python','-X','utf8','ExportTable.py'],'cwd':str(WT/'gdconfig/Tools/table_exporter'),'start':start,'end':datetime.datetime.now().astimezone().isoformat(),'exit_code':q.returncode,'signatures':{x:x.encode() in q.stdout for x in ('protoc 编译成功','generate localization bytes success.','MD5 values generated')},'Traceback':b'Traceback' in q.stdout,'Exception':b'Exception' in q.stdout,'log_sha256':hashlib.sha256(q.stdout).hexdigest()}
    (out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');receipts[name]=receipt
    (ROOT/'standalone_export_progress.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding='utf-8')
    print(name, 'exit',q.returncode,flush=True)
    if q.returncode:print('This variant requires its declared same-batch dependencies; no source edits made.',flush=True)
# The first five topics contain assets only; all exporter source inputs are identical.
inputs=['gdconfig','client/Assets/TFWConfig/GameConfig.cs','client/Assets/TFWConfig/ProtobufConfig.cs']
equivalence={}
for part in plan['parts'][:5]:
    comparisons={path:git('rev-parse',part['commit']+':'+path)==git('rev-parse',plan['dev']+':'+path) for path in inputs}
    assert all(comparisons.values())
    equivalence[str(part['number'])]={'input_subtrees_equal_to_baseline':comparisons,'basis':'only resource assets differ; baseline export reused explicitly, not claimed as a repeated command','baseline_exit_code':receipts['baseline']['exit_code']}
report={'variants':receipts,'asset_topics_equivalence':equivalence,'all_executed_exports_exit0':all(r['exit_code']==0 for r in receipts.values())}
(ROOT/'standalone_export_receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'done':True,'all_exit0':report['all_executed_exports_exit0']}),flush=True)

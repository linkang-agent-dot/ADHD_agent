"""Freeze current own-WT C# into a temporary index; compile without Unity/main writes."""
from pathlib import Path
import subprocess,os,json,hashlib
R=Path(__file__).resolve().parents[1];D=R/'界面接手实现_20261106'/'整合后代码编译';D.mkdir(exist_ok=True);W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
def git(*a,env=None):return subprocess.check_output(['git','-C',str(W),*a],env=env).decode().strip()
assert git('branch','--show-current')=='feature/bf-slot-v1-df-20261105'
idx=D/'compile.index';assert not idx.exists();env={**os.environ,'GIT_INDEX_FILE':str(idx)};git('read-tree','HEAD',env=env)
paths=git('diff','HEAD','--name-only').splitlines()+git('ls-files','--others','--exclude-standard').splitlines();changed=list(dict.fromkeys(p for p in paths if p.endswith(('.cs','.asmdef'))))
for p in changed:
 if not (W/p).is_file():git('update-index','--remove',p,env=env);continue
 b=git('hash-object','-w',str(W/p));git('update-index','--add','--cacheinfo','100644,'+b+','+p,env=env)
tree=git('write-tree',env=env);old=R/'数值配置_v1_1502/client_offline/final_3632';inv=json.loads((old/'invocation.json').read_text(encoding='utf-8'));manifest=json.loads((old/'input_manifest.json').read_text(encoding='utf-8'))
out=Path('D:/X3Export/slot-v5-20261106/attempt3');assert not out.exists()
for dep in manifest['dependency_source_comparison'][1:]:
 delta=git('diff','--name-only',manifest['frozen_tree'],tree,'--',dep['path']).splitlines();assert not [p for p in delta if p.endswith(('.cs','.asmdef'))],('changed lower assembly',dep['path'])
commands=[]
for cmd in inv['commands']:
 c=cmd.copy();c[c.index('--ref')+1]=tree;c[c.index('--out')+1]=str(out);commands.append(c)
receipt={'frozen_tree':tree,'changed_cs':changed,'source_hashes':{p:hashlib.sha256((W/p).read_bytes()).hexdigest() for p in changed if (W/p).is_file()},'commands':commands,'exit_codes':[],'shared_main_written':False,'Unity_used':False}
(D/'compile_invocation.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
for i,c in enumerate(commands):
 p=subprocess.run(c,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(D/f'compile_phase{i}.log').write_bytes(p.stdout);receipt['exit_codes'].append(p.returncode);(D/'compile_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('phase',i,'exit',p.returncode,flush=True)
 if p.returncode:print(p.stdout.decode('utf-8',errors='replace')[-6000:]);raise SystemExit(p.returncode)
receipt['result']=json.loads((out/'result.json').read_text(encoding='utf-8'));(D/'compile_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('V5_OFFLINE_COMPILE_PASS')

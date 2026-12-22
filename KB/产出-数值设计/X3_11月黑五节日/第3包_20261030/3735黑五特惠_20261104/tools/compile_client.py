"""重跑既有同源离线编译基线与3735源码，明确记录完整退出码及新增错误。"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import shutil

root = Path(__file__).resolve().parents[1]
old = root.parent/'非老虎机静态核验_20261103/WIP配置起草_20261103/A_三档切换'
compiler = Path(r'C:\Program Files\dotnet\sdk\6.0.428\Roslyn\bincore\csc.dll')
assert compiler.is_file()
scripts = Path(r'D:\X3Worktrees\bf-special-three-periods-20261103/client/Assets/Scripts')
listed = {Path(line.strip('"')) for line in (old/'client-patched.rsp').read_text(encoding='utf-8-sig').splitlines()
          if line.startswith('"') and line.endswith('.cs"')}
child_assemblies = [p.parent for p in scripts.rglob('*.asmdef') if p.parent != scripts]
actual = {p for p in scripts.rglob('*.cs')
          if not any('~' in part or part.startswith('.') for part in p.relative_to(scripts).parts)
          and not any(p.is_relative_to(a) for a in child_assemblies)}
missing = sorted(actual - listed)
assert all('ActvUnionRechargeBargain' in str(p) for p in missing), missing
previous = root/'client_first_attempt'
previous.mkdir(exist_ok=True)
for filename in ['baseline.log','patched.log','client-compile-result.json']:
    if (root/filename).exists() and not (previous/filename).exists():
        shutil.copy2(root/filename, previous/filename)
results = {}
for label, source in [('baseline','client-baseline.rsp'), ('patched','client-patched.rsp')]:
    text = (old/source).read_text(encoding='utf-8-sig')
    text = re.sub(r'-out:"[^"]+"', lambda _: f'-out:"{root / (label + ".dll")}"', text, count=1)
    text += '\n' + '\n'.join('"'+str(path)+'"' for path in missing) + '\n'
    rsp = root/(label+'.rsp')
    rsp.write_text(text,encoding='utf-8-sig')
    run = subprocess.run(['dotnet',str(compiler),'@'+str(rsp)],capture_output=True)
    log = run.stdout + run.stderr
    (root/(label+'.log')).write_bytes(log)
    errors = set(re.findall(r'error (CS\d+):[^\r\n]+',log.decode('utf-8','replace')))
    # 保留完整错误文本，消去源码行号和路径才能对比同一种诊断。
    messages = sorted(set(re.findall(r'error CS\d+:[^\r\n]+',log.decode('utf-8','replace'))))
    results[label] = {'exit_code':run.returncode,'unique_error_messages':messages,
                       'rsp_sha256':hashlib.sha256(rsp.read_bytes()).hexdigest(),
                       'log':str(root/(label+'.log'))}
results['new_errors'] = sorted(set(results['patched']['unique_error_messages']) - set(results['baseline']['unique_error_messages']))
results['removed_errors'] = sorted(set(results['baseline']['unique_error_messages']) - set(results['patched']['unique_error_messages']))
results['full_client_compile_pass'] = results['patched']['exit_code'] == 0
results['missing_business_sources_added_to_both'] = [str(p) for p in missing]
results['scope'] = '既有同源离线Rsp差分；新错误为0不等于客户端全编通过。未启动Unity。'
(root/'client-compile-result.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'baseline_exit':results['baseline']['exit_code'],'patched_exit':results['patched']['exit_code'],
                  'baseline_unique':len(results['baseline']['unique_error_messages']),
                  'patched_unique':len(results['patched']['unique_error_messages']),
                  'new_errors':results['new_errors'],'full_pass':results['full_client_compile_pass']},ensure_ascii=False))

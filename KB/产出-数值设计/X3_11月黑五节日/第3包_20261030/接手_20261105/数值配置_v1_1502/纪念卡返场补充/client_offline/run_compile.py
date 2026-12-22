"""Compile the frozen slot WT snapshot using proven, readonly dependency snapshots."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

EVIDENCE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else EVIDENCE
assert ROOT.is_relative_to(EVIDENCE)
manifest = json.loads((ROOT / 'input_manifest.json').read_text(encoding='utf-8'))
assert all(d['compilation_inputs_equal'] for d in manifest['dependency_source_comparison'][1:]), 'Lower assembly source changed; rebuild dependency chain first'
tool = Path(r'C:\ADHD_agent\KB\方法论\tools\x3_frozen_rsp_compile.py')
template = Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\df11单独合入dev_20261104\GameMainLogic.final.template.rsp')
out = ROOT / 'GameMainLogic'
repo = r'D:\X3Worktrees\bf-slot-df-b776-20261105'
compiler = r'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data\DotNetSdkRoslyn\csc.dll'
roots = set()
for line in template.read_text(encoding='utf-8-sig').splitlines():
    m = re.fullmatch(r'([-/](?:r|reference|analyzer|additionalfile):)"(.*)"', line)
    if m:
        p = Path(m[2])
        assert p.exists(), p
        assert p.drive == 'D:', p
        roots.add(str(Path(p.anchor) / p.parts[1]))
common = [sys.executable, '-X', 'utf8', str(tool), '--repo', repo,
          '--ref', manifest['frozen_tree'], '--template-rsp', str(template), '--out', str(out)]
commands = [common + ['--prepare-only'], common + ['--reuse-prepared', '--compiler', compiler]]
for dep in sorted(roots):
    commands[1] += ['--allow-reference-root', dep]
receipt = {'cwd': str(ROOT), 'input_manifest': str(ROOT / 'input_manifest.json'),
           'compiler': compiler, 'compiler_sha256': hashlib.sha256(Path(compiler).read_bytes()).hexdigest(),
           'template': str(template), 'template_sha256': hashlib.sha256(template.read_bytes()).hexdigest(),
           'commands': commands, 'Unity_connected': False, 'shared_workspace_written': False,
           'dependency_reuse': 'FrameworkConfig/Framework/LoopScrollRect.Runtime/Protobuf all lower C#/asmdef/dll/rsp inputs identical to prior success; protocol-only diff explicitly recorded in input_manifest.json'}
(ROOT / 'invocation.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
for idx, command in enumerate(commands):
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (ROOT / f'runner_{idx}.log').write_bytes(result.stdout)
    print(result.stdout.decode('utf-8', errors='replace'), flush=True)
    print(f'phase={idx} exit={result.returncode}', flush=True)
    if result.returncode:
        raise SystemExit(result.returncode)

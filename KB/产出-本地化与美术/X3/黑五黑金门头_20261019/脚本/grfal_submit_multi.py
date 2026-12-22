"""提交 GRFal gpt 多参考图生图（异步），打印 task_id。用法: python grfal_submit_multi.py <prompt.txt> <aspect> <n> <ref1> [ref2 ...]"""
import json, subprocess, os, sys
os.environ.pop('GRFAL_COOKIE', None)
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
pf, ar, n = sys.argv[1:4]; refs = sys.argv[4:]
params = {'prompt': open(pf, encoding='utf-8').read(), 'model': 'gpt', 'aspect_ratio': ar, 'num_images': int(n)}
args = ['python', CALL, '--tool', 'generate_image', '--params', json.dumps(params, ensure_ascii=False), '--timeout', '900']
for r in refs: args += ['--file', f'reference_images={r}']
out = subprocess.run(args, capture_output=True, timeout=950).stdout.decode('utf-8', 'replace')
j = json.loads(out[out.find('{'):out.rfind('}') + 1]); print(j.get('task_id') or ('ERR ' + out[:300]))

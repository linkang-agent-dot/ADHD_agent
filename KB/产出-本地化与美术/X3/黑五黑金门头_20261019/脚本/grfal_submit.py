"""提交一个 GRFal gpt 图生图任务（异步），打印 task_id。用法: python grfal_submit.py <ref.png> <prompt.txt> [n=2] [aspect=1:1]"""
import json, subprocess, os, sys
os.environ.pop('GRFAL_COOKIE', None)
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
ref, pf = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 2; ar = sys.argv[4] if len(sys.argv) > 4 else '1:1'
params = {'prompt': open(pf, encoding='utf-8').read(), 'model': 'gpt', 'aspect_ratio': ar, 'num_images': n}
args = ['python', CALL, '--tool', 'generate_image', '--params', json.dumps(params, ensure_ascii=False), '--timeout', '900']
if ref != '-': args += ['--file', f'reference_images={ref}']
r = subprocess.run(args, capture_output=True, timeout=950)
out = r.stdout.decode('utf-8', 'replace'); j = json.loads(out[out.find('{'):out.rfind('}') + 1])
print(j.get('task_id') or ('ERR ' + out[:300]))

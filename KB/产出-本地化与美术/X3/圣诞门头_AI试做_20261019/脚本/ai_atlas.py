"""GRFal gpt 整张重画贴图图集（保持 UV 区块位置）。用法: python ai_atlas.py <src.png> <out_prefix> <prompt文件>"""
import json, subprocess, os, sys, urllib.request, ssl
os.environ.pop('GRFAL_COOKIE', None)
TOKEN = json.load(open(os.path.expanduser('~/.config/grfal-api/token_store.json')))['access_token']
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
src, outp, pf = sys.argv[1:4]
prompt = open(pf, encoding='utf-8').read()
params = {'prompt': prompt, 'model': 'gpt', 'aspect_ratio': '1:1', 'num_images': 2}
r = subprocess.run(['python', CALL, '--tool', 'generate_image', '--params', json.dumps(params, ensure_ascii=False),
                    '--file', f'reference_images={src}', '--timeout', '900'], capture_output=True, timeout=950)
out = r.stdout.decode('utf-8', 'replace'); print(out[-600:]); print(r.stderr.decode('utf-8', 'replace')[-400:])
j = json.loads(out[out.find('{'):out.rfind('}') + 1])
for i, p in enumerate(j.get('result', [])):
    req = urllib.request.Request('https://grfal.tap4fun.com' + p, headers={'Authorization': f'Bearer {TOKEN}'})
    with urllib.request.urlopen(req, context=ssl._create_unverified_context(), timeout=60) as resp:
        open(f'{outp}_{i}.png', 'wb').write(resp.read())
    print('saved', i)

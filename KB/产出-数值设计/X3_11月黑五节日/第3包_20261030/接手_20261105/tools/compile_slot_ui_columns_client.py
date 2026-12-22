"""Fresh frozen full GameMainLogic compile using proven unchanged lower inputs."""
from pathlib import Path
import json,subprocess,hashlib
R=Path(__file__).resolve().parents[1];O=R/'UI配置列_2105';f=json.loads((O/'冻结输入.json').read_text(encoding='utf-8'))
assert all(x['compiled_cs_asmdef_source_equal'] for x in f['dependencies'])
old=R/'数值配置_v1_1502/client_offline/final_3632';inv=json.loads((old/'invocation.json').read_text(encoding='utf-8'));manifest=json.loads((old/'input_manifest.json').read_text(encoding='utf-8'))
out=Path('D:/X3Export/slot-ui-columns-20261106/client_compile_attempt1');assert not out.exists()
commands=[]
for command in inv['commands']:
 commands.append([str(out) if x==str(old/'GameMainLogic') else f['tree'] if x==manifest['frozen_tree'] else x for x in command])
receipt={'tree':f['tree'],'commands':commands,'dependency_evidence':f['dependencies'],'source_only_from_frozen_git':True,'shared_workspace_written':False,'Unity_connected':False,'exit_codes':[]}
(O/'client_compile_invocation.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
for i,command in enumerate(commands):
 p=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(O/f'client_compile_phase{i}.log').write_bytes(p.stdout);receipt['exit_codes'].append(p.returncode);print('client_phase',i,'exit',p.returncode,flush=True)
 if p.returncode:print(p.stdout.decode('utf-8',errors='replace')[-5000:]);raise SystemExit(p.returncode)
result=json.loads((out/'result.json').read_text(encoding='utf-8'));receipt['result']=result;receipt['result_file']=str(out/'result.json');receipt['result_sha256']=hashlib.sha256((out/'result.json').read_bytes()).hexdigest()
(O/'client_compile_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('CLIENT_FROZEN_COMPILE_COMPLETED',json.dumps(result,ensure_ascii=False)[:700])

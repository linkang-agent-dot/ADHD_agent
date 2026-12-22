from pathlib import Path
import argparse,datetime,hashlib,json,subprocess,sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description='AI45301 frozen GM payload adapter; default is offline validation only.')
p.add_argument('--kind',choices=['debt','query'],required=True);p.add_argument('--send',action='store_true');a=p.parse_args()
plan=json.loads((ROOT/'plan.json').read_text(encoding='utf-8'));name='gm_debt_payload.json' if a.kind=='debt' else 'gm_querydebt_payload.json';f=ROOT/name;assert hashlib.sha256(f.read_bytes()).hexdigest()==plan['files'][name]
payload=json.loads(f.read_text(encoding='utf-8'));commands=[json.loads(x) for x in payload['gmCommand']];assert payload['operateType']==3
assert all(c['serverIds']=='2880' and c['playerIds']=='2803199' for c in commands)
if a.kind=='debt':assert [(c['cmd'],c['args']) for c in commands]==[('adddebt',[str(i),str(n),'0']) for i,n in [(52003,22),(1002,10000),(1008,28000),(2022,100)]]
else:assert commands==[{'serverIds':'2880','cmd':'querydebt','playerIds':'2803199','args':[]}]
print(json.dumps({'mode':'SEND' if a.send else 'DRY-RUN-OFFLINE','environment':'prod','gameid':1090,'regionid':201,'endpoint':'/ark/gm-operate/add','commands':commands},ensure_ascii=False,indent=2))
if not a.send:sys.exit(0)
state=json.loads((ROOT/'execution_state.json').read_text(encoding='utf-8'));assert state['leader_execution_authorized'] is True,'派单明确要求leader回执行，当前尚未放行'
assert state['approved_plan_sha256']==hashlib.sha256((ROOT/'plan.json').read_bytes()).hexdigest(),'v2审批SHA不匹配'
if a.kind=='debt':
 assert state.get('querydebt_baseline_verified') is True,'先读原有债务基线'
 assert state.get('debt_submit_attempted') is False,'加债非幂等；已尝试过时先查原op/日志，禁止重提'
 state['debt_submit_attempted']=True;state['debt_submit_attempt_at']=datetime.datetime.now().astimezone().isoformat();(ROOT/'execution_state.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
auth=json.loads((Path.home()/'.igame-auth.json').read_text(encoding='utf-8-sig'));assert str(auth.get('gameId','1090'))=='1090' and str(auth.get('regionId','201'))=='201'
# Use the installed official iGame production route; no shell interpolation or credential output.
r=subprocess.run(['node',r'C:\Users\linkang\.agents\skills\igame-skill\scripts\igame-query.js','write','toolbox/gm/addGmOperate',json.dumps(payload,ensure_ascii=False)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
stamp=datetime.datetime.now().astimezone().strftime('%Y%m%d_%H%M%S');receipt={'at':datetime.datetime.now().astimezone().isoformat(),'kind':a.kind,'exit_code':r.returncode,'stdout':r.stdout.decode('utf-8',errors='replace'),'stderr':r.stderr.decode('utf-8',errors='replace')};(ROOT/('gm_submission_'+a.kind+'_'+stamp+'.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(receipt['stdout']);sys.exit(r.returncode)

"""Register a precise filtered encode group against a passed original job, without renting a phone."""
import argparse,json,hashlib
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--from-group',required=True);ap.add_argument('--group',required=True);ap.add_argument('--ids',required=True);a=ap.parse_args()
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));f=A/'批量原生作业.json';j=read(f);assert a.group not in j['jobs'];r=j['jobs'][a.from_group];ids=a.ids.split(',')
from ss_scope_guard_01a1f316_20261120 import validate_ids
validate_ids(ids);own=read(A/'本窗当前_范围与进度.json');assert set(ids)<=set(own['ids'])-set(own['self_verified_ids']);assert set(ids)<=set(x['id'] for x in read(E/'原生输入'/r['native_input']/'batch.json')['runs'])
N=E/'原生作业'/r['native_job'];assert read(N/'job_status.json')['state']=='passed' and read(N/'source_verify.json')['matches']
if r.get('encode_job'):
 assert read(E/'导出输入'/r['encode_input']/'source_job.json')['job']==r['native_job']
 receipt=E/'导出作业'/r['encode_job']/'out/device_receipt.json'
else:
 assert r.get('observation_job') and r.get('observation_input')
 o=E/'导出作业'/r['observation_job'];assert read(o/'job_status.json')['state']=='passed' and read(o/'source_verify.json')['matches']
 assert read(E/'导出输入'/r['observation_input']/'source_job.json')['job']==r['native_job']
 receipt=o/'out/device_receipt.json'
rr=read(receipt);assert rr['uninstall']=='Success' and not rr['viewer_present_after'] and not rr['game_client_installed'];assert set(ids)<=set(x['id'] for x in rr['runs'] if x['captured'])
row={k:r[k] for k in ['native_job','native_input','serial','submitted_at','fresh_idle_verified']};row.update(reused_from_group=a.from_group,reuse_scope_ids=ids,native_job_reused_not_new_device_job=True,released=True,receipt=str(receipt),receipt_sha256=hashlib.sha256(receipt.read_bytes()).hexdigest());j['jobs'][a.group]=row;f.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(row,ensure_ascii=False))

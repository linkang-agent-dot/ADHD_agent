import datetime,json,subprocess,urllib.request,winreg
from pathlib import Path
here=Path(__file__).resolve().parent
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path,method='GET',data=None):
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data is not None else None)
    with urllib.request.urlopen(req,timeout=60) as r:return json.load(r)
def compact(m):return {k:m.get(k) for k in ['iid','state','sha','draft','web_url','updated_at','merge_status','detailed_merge_status','has_conflicts']}
receipts=[]
for target,iid in [('dev',5490),('master',5483)]:
    expected=json.loads((here/f'{target}_final_verification.json').read_text(encoding='utf-8'))['tip']
    wt=fr'D:\x3p-wt-bf-df-sync-{target}-20261112';branch=f'feature/bf-df-sync-{target}-20261112'
    remote=subprocess.check_output(['git','-C',wt,'ls-remote','origin','refs/heads/'+branch]).decode().split()[0]
    assert remote==expected,'Remote source changed; do not cycle stale review'
    before=api(f'merge_requests/{iid}')
    assert before['sha']==expected
    receipt={'target':target,'tip':expected,'remote_tip':remote,'before':compact(before),'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    if before['state']=='merged':
        receipt['action']='skipped_already_merged'
    else:
        assert before['state']=='opened','MR not opened; inspect external state before reopening'
        closed=api(f'merge_requests/{iid}','PUT',{'state_event':'close'})
        receipt['closed']=compact(closed)
        assert closed['state']=='closed' and closed['sha']==expected
        # Persist the intermediate state before requesting reopen, so a failed call can be resumed safely.
        (here/f'MR{iid}_review_retrigger_inflight.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
        reopened=api(f'merge_requests/{iid}','PUT',{'state_event':'reopen'})
        final=api(f'merge_requests/{iid}?with_merge_status_recheck=true')
        assert reopened['state']=='opened' and final['state']=='opened' and final['sha']==expected and not final.get('draft')
        receipt.update(action='closed_then_reopened',reopened=compact(reopened),final=compact(final),ai_result='pending; state transition requests review but does not prove job execution')
    receipts.append(receipt)
    (here/'review_retrigger_receipts.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False),flush=True)
    msg=f"{target} MR!{iid} tip{expected}：远端ls-remote一致；"+('已close→reopen并GET核实opened/非Draft，已请求重触发AI，实际新审查结果待回。' if receipt['action']=='closed_then_reopened' else '远端已merged，未执行close/reopen。')+' 本轮未重复导表/30表审计或push；协议与最终编译引用现有增量证据；兼容报告已回帖，业务风险未放行。证据review_retrigger_receipts.json。'
    subprocess.run(['python',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1ca6d-19d3-7783-97f3-bc8895e25ca7','--status','已提交','--msg',msg],check=True)

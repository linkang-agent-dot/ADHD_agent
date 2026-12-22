import argparse,json,os,subprocess,time,urllib.parse,urllib.request,winreg
from pathlib import Path
HERE=Path(__file__).resolve().parent/'restore8501';ROOT=HERE.parent
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['df','dev','master']);t=ap.parse_args().target
proof=json.loads((HERE/f'{t}_commit_receipt.json').read_text(encoding='utf-8'));exp=json.loads((HERE/f'{t}_export_receipt.json').read_text(encoding='utf-8'));wt=proof['wt'];branch=proof['branch'];tip=proof['tip'];target='dev_festival' if t=='df' else t
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path,method='GET',data=None):
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data is not None else None)
    with urllib.request.urlopen(req,timeout=90) as r:return json.load(r)
def git(*args):return subprocess.check_output(['git','-C',wt,*args]).decode().strip()
assert api('')['path_with_namespace']=='x3/x3-project'
assert git('branch','--show-current')==branch and git('rev-parse','HEAD')==tip and not git('status','--porcelain')
assert exp['exit']==0 and all(exp['success_signatures'].values())
prior_remote=git('ls-remote','origin','refs/heads/'+branch).split()
assert not prior_remote or prior_remote[0] in [proof['parent'],tip],prior_remote
query='merge_requests?state=all&source_branch='+urllib.parse.quote(branch,safe='')
matches=api(query)
if t!='df':assert len(matches)==1 and matches[0]['iid']==(5490 if t=='dev' else 5483) and matches[0]['state']=='opened'
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
log=HERE/f'{t}_push.log'
with log.open('wb') as f:p=subprocess.run(['git','-C',wt,'push','-u','origin',branch],stdout=f,stderr=subprocess.STDOUT,env=env)
assert p.returncode==0,'push hook failure: '+str(log)
remote=git('ls-remote','origin','refs/heads/'+branch).split()[0];assert remote==tip
common=f'''### 8501误删修正（本轮最终状态）

已逐字节恢复850101/850102/850103，来源origin/master `12f1c9e8d25`；原ID、兑换价格和限购不改。8501为挖孔108501/108502无人机补给站货架，不是钓鱼8502。由官方x3_row_sync_branch搬行；本轮净增3行、0删、0改已有行，去掉新增3行后整表字节与本轮改前完全相同。

按用户/leader本次定稿，采纳[ad兼容复核 note892465](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5483#note_892465)：仅8501必须补；8502换号、鱼竿/Catch按可接受取舍放行，Reward删组与ResourceMgr缺签名为误报。旧兼容评论中的8501缺失问题已由本tip修复，其余待定状态由这次定稿取代。未自行合并。

本轮tip：`{tip}`。本人WT完整ExportTable exit0，日志`{exp['log']}`，三成功签名齐；有效cwd `{exp['cwd']}`。单表双向审计通过，原有行/其他字节全部保留，3行SHA与master原行一致；AO→Content8501→Item两层引用通过。

导表命令：`{' '.join(exp['command'])}`。

MESSAGE_VERSION=2671保持，未重复升号；dev/master合集已有的官方协议补丁随最终MR保留。本轮未动CS/资源，沿用前轮同字节源码的离线编译0错和协议全生成证据；不重跑30表全量审计。最终配置导表本轮已分别重跑。QTE真包/进包、边框和实机待验项继续保留。

证据：`C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/restore8501/`。
'''
if t=='df':
    assert len(matches)<=1
    body='挖孔补给站读取ContentID=8501，但钓鱼改版3388bff854c误删其全部3条货架；恢复后挖孔商店可再次取得原商品配置。\n\n'+common+'\n## 唯一文件与逐字节源行\n\n`gdconfig/tsv/ActvExchange__ActvExchange.tsv`\n\n```tsv\n'+(HERE/'master_three_rows.tsv').read_text(encoding='utf-8')+'```\n'
    payload={'title':'X3NEW-补回挖孔8501无人机补给站3行（修复钓鱼改版误删）','description':body,'source_branch':branch,'target_branch':target,'remove_source_branch':False}
    m=api(f"merge_requests/{matches[0]['iid']}",'PUT',{'description':body}) if matches else api('merge_requests','POST',payload)
else:
    m=api(f"merge_requests/{matches[0]['iid']}");oldbody=m['description']
    (HERE/f'{t}_mr_description_before_restore.md').write_text(oldbody,encoding='utf-8')
    oldbody=oldbody.replace('当前tip `'+proof['parent']+'`','当前tip `'+tip+'`')
    lines=[]
    for line in oldbody.splitlines():
        if line.startswith('| 本人') and '完整本地ExportTable' in line:line=f"| 本人{t} WT完整本地ExportTable（补回3行后） | exit0；日志`{exp['log']}` |"
        elif line.startswith('| 独立双向TSV审计 |'):line='| 双向TSV审计 | 原30表搬运审计保留；本轮ActvExchange仅补3旧行，单表双向字节审计0丢行/0改原行；其余29表未变 |'
        elif line.startswith('| 最新目标输入复核 |'):line='| 本轮输入复核 | 仅ActvExchange补3行；其余TSV、导表器、CS和资源均未变 |'
        elif line.startswith('| 最终离线客户端编译 |'):line=line.replace('| 最终离线客户端编译 |','| 客户端编译（代码同字节，沿用前轮） |')
        elif line.startswith('Export命令：'):line=f"Export命令：`{' '.join(exp['command'])}`；有效cwd `{exp['cwd']}`。未触发Jenkins/jolt。"
        lines.append(line)
    body=common+'\n---\n\n'+'\n'.join(lines)+'\n'
    m=api(f"merge_requests/{m['iid']}",'PUT',{'description':body})
assert m['description'].rstrip('\n')==body.rstrip('\n')
(HERE/f'{t}_mr_description.md').write_text(body,encoding='utf-8')
for attempt in range(10):
    before=api(f"merge_requests/{m['iid']}")
    if before['sha']==tip:break
    time.sleep(1)
assert before['sha']==tip and before['state']=='opened' and not before.get('draft')
closed=api(f"merge_requests/{m['iid']}",'PUT',{'state_event':'close'});assert closed['state']=='closed'
(HERE/f'{t}_mr_reopen_inflight.json').write_text(json.dumps({'iid':m['iid'],'tip':tip,'closed':True},indent=2),encoding='utf-8')
opened=api(f"merge_requests/{m['iid']}",'PUT',{'state_event':'reopen'});assert opened['state']=='opened'
final=api(f"merge_requests/{m['iid']}?with_merge_status_recheck=true");assert final['sha']==tip and final['state']=='opened' and not final.get('draft')
summary={k:final.get(k) for k in ['iid','web_url','sha','state','draft','has_conflicts','merge_status','detailed_merge_status']}
summary.update(target=t,source_branch=branch,remote_sha=remote,closed_then_reopened=True,new_ai_result='pending',push_exit=p.returncode,push_log=str(log),body_readback_matches=True)
(HERE/f'{t}_mr_remote.json').write_text(json.dumps(final,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/f'{t}_publish_receipt.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False),flush=True)
msg=f"8501补回已提交：{target} MR!{final['iid']} {final['web_url']} tip{tip}，ls-remote一致，已close→reopen/GET opened非Draft。本人WT Export0+该表双向字节审计通过（3增0删0改已有），MESSAGE2671保留、无CS/资源变化；新AI待回，未合。证据restore8501/{t}_publish_receipt.json。"
subprocess.run(['python',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1ca6d-19d3-7783-97f3-bc8895e25ca7','--status','已提交','--msg',msg],check=True)

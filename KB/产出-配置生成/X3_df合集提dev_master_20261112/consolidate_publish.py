import hashlib,json,os,subprocess,sys,urllib.request,winreg
from pathlib import Path
ROOT=Path(__file__).resolve().parent;HERE=ROOT/'补丁合并5501_5490';target=sys.argv[1];assert target in ['dev','master'];case=HERE/target
r=json.loads((case/'setup.json').read_text(encoding='utf-8'));c=json.loads((case/'compile_receipt.json').read_text(encoding='utf-8'));wt=Path(r['wt']);FILE='client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs'
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def git(*a):return subprocess.check_output(['git','-C',str(wt),*a],env=env).decode().strip()
def save(name,obj):(case/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path='',method='GET',data=None):
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data is not None else None)
    with urllib.request.urlopen(req,timeout=60) as response:return json.load(response)
assert api()['path_with_namespace']=='x3/x3-project'
before=api('merge_requests/'+str(r['iid']));assert before['state']=='opened' and before['sha']==r['old_tip']
assert git('ls-remote','origin','refs/heads/'+r['remote_branch']).split()[0]==r['old_tip']
assert git('branch','--show-current')==r['local_branch'] and c['process_exit']==0 and c['errors']==0
assert hashlib.sha256((wt/FILE).read_bytes()).hexdigest()==c['source_sha256']
if target=='master':
    assert git('diff','--name-only').splitlines()==[FILE] and git('diff','--numstat').split('\t')[:2]==['6','0']
    subprocess.run(['git','-C',str(wt),'add','--',FILE],check=True,env=env)
else:
    exp=json.loads((case/'export_receipt.json').read_text(encoding='utf-8'));assert exp['exit']==0
    audit=json.loads((case/'merge_audit.json').read_text(encoding='utf-8'));assert audit['exit']==0
    assert git('rev-parse','MERGE_HEAD')==audit['p2']
    assert not git('diff','--name-only','--diff-filter=U')
    subprocess.run(['git','-C',str(wt),'add','--',FILE,'gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/ItemObtain__ItemObtain.tsv'],check=True,env=env)
msg=case/'commit_message.txt';msg.write_text('X3NEW-黑五补丁合集：集卡册跳转防护与私密皮图标死链\n\n按用户合并待审内容到原合集；直达分支仅增加自动恢复防护，手动路径保持。保留原图标修复；dev同步最新目标三方合并并补两格图标，三方审计和本地导表通过。客户端编译0错，实机未验。\n',encoding='utf-8')
with (case/'commit.log').open('wb') as log:p=subprocess.run(['git','-C',str(wt),'commit','-q','-F',str(msg)],env=env,stdout=log,stderr=subprocess.STDOUT)
assert p.returncode==0,'commit failed; see log'
tip=git('rev-parse','HEAD');assert not git('status','--porcelain')
if target=='dev':assert len(git('rev-list','--parents','-n','1','HEAD').split())==3
save('commit_receipt.json',{'tip':tip,'old_tip':r['old_tip'],'local_branch':r['local_branch'],'remote_branch':r['remote_branch'],'compile_source_sha256':c['source_sha256'],'parents':git('rev-list','--parents','-n','1','HEAD')})
subprocess.run(['git','-C',str(wt),'fetch','origin',target],check=True,env=env)
preview=subprocess.run(['git','-C',str(wt),'merge-tree','--write-tree','HEAD','origin/'+target],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert preview.returncode==0,preview.stdout.decode('utf-8','replace')[:2000]
with (case/'push.log').open('wb') as log:p=subprocess.run(['git','-C',str(wt),'push','origin','HEAD:refs/heads/'+r['remote_branch']],env=env,stdout=log,stderr=subprocess.STDOUT)
assert p.returncode==0,'push failed; see log'
remote=git('ls-remote','origin','refs/heads/'+r['remote_branch']).split()[0];assert remote==tip
title='黑五 master 补丁合集：集卡册跳转防护 + 私密皮图标死链' if target=='master' else '黑五 dev 合集：df功能同步 + 集卡册跳转防护 + 私密皮图标死链'
body=f'''本MR集中待合补丁，用户仅需审合master !5501与dev !5490。本轮源tip`{tip}`。

- 集卡册跳转：UIActvMainPanel.OnClickActivityTab的IsDirectWindowTab入口增加mAutoSwitchingTab时return及注释，6行新增、0删除；无整文件同步，保留本分支手动集卡册/钓鱼直达及既有改动。
- 私密皮图标：ActvOnline 100657.ActvIcon、ItemObtain 101920.ObtainIcon由DK_img_Activity_bf_icon_3改DK_img_Activity_bf_icon_1。master保持ad原2格修复不变；dev补同样2格，仅字段级修改，不覆盖整行其它值。
- **不含鉴赏证预览修复**：dev/master仍是CertPreview四项原型常量，按指令未动。df !5505已合入，merge eceb5af40c54d525e39d7f24aa11fb78568f0341，包含df跳转与配置预览。

验证：本轮离线编译exit0/0错，{c['sources']}源/{c['refs']}引用，日志`{c['log']}`，命令`{' '.join(c['command'])}`，cwd`{c['cwd']}`。guard编译SHA`{c['source_sha256']}`与提交一致。原代码去掉guard新增块等于本轮修改前源文件。只读merge-tree对最新origin/{target} exit0，正常钩子提交推送，未绕过检查。
'''
if target=='dev':body+=f"\n已真3-way合入最新dev，merge parents `{git('rev-parse','HEAD^1')}` / `{git('rev-parse','HEAD^2')}`；全TSV三方双向审计0丢行/0单边值损失。原30表固定源迁移证据保留，本轮另存两格字节审计。本人WT完整ExportTable exit0，命令`{' '.join(exp['command'])}`，cwd`{exp['cwd']}`，日志`{exp['log']}`。未触发Jenkins/jolt。\n"
else:body+='\n本轮TSV/资源与ad原tip逐字节一致，仅追加CS防护；保留其原本图标导表证据，本轮按要求新跑客户端编译，不重复导表。\n'
body+='\n代码与编译已验，**实机未验、未自行合并/部署**；未取得共享Unity交接，不改主仓/换DLL。CS须随客户端DLC发布，配置部署与DLC配套。待实际走集卡册退出重开活动中心、手动两类直达及仅直达页签边界；不宣称GUI完成。重复跳转MR '+('!5508' if target=='master' else '!5507')+'在内容纳入本MR后关闭。\n\n证据：C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/补丁合并5501_5490/。\n\n---\n\n以下保留原功能范围/固定基线证据；当前tip和本轮门禁以以上汇报为准。\n\n'+before['description']
(case/'mr_description.md').write_text(body,encoding='utf-8')
m=api('merge_requests/'+str(r['iid']),'PUT',{'title':title,'description':body});assert m['state']=='opened' and m['sha']==tip
assert api('merge_requests/'+str(r['iid']),'PUT',{'state_event':'close'})['state']=='closed'
assert api('merge_requests/'+str(r['iid']),'PUT',{'state_event':'reopen'})['state']=='opened'
dup=5508 if target=='master' else 5507
old=api('merge_requests/'+str(dup));assert old['state'] in ['opened','closed'],'duplicate was merged; reassess'
if old['state']=='opened':
    old=api('merge_requests/'+str(dup),'PUT',{'description':f"已按用户21:00指令并入!{r['iid']}，本单关闭，请审合集。\n\n"+old['description'],'state_event':'close'})
assert old['state']=='closed'
m=api('merge_requests/'+str(r['iid']));assert m['sha']==remote and m['state']=='opened' and not m.get('draft')
save('mr_remote.json',m);result={k:m.get(k) for k in ['iid','web_url','sha','state','draft','has_conflicts','merge_status','detailed_merge_status']};result.update(remote_sha=remote,closed_duplicate=dup,close_then_reopen=True,target=target,compile_errors=0,runtime='未核',new_ai_result='pending');save('publish_receipt.json',result)
print(json.dumps(result,ensure_ascii=False),flush=True)
subprocess.run([sys.executable,r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1ca6d-19d3-7783-97f3-bc8895e25ca7','--status','已提交','--msg',f"{target}已并原合集!{r['iid']} tip{tip}，ls-remote/API一致，标题描述已更新，close/reopen触发重审；重复!{dup}已关闭。仅guard+两格图标（master原配置未变），新编译0错，实机未验不自合；df !5505已合。"],env=env,check=True)

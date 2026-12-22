import hashlib,json,os,subprocess,sys,urllib.parse,urllib.request,winreg
from pathlib import Path
ROOT=Path(__file__).resolve().parent
HERE=ROOT/'CardBookJump_dev_master_最小防护'
target=sys.argv[1];assert target in ['dev','master'];case=HERE/target
r=json.loads((case/'inventory.json').read_text(encoding='utf-8'));c=json.loads((case/'compile_receipt.json').read_text(encoding='utf-8'))
wt=Path(r['wt']);branch=r['branch'];file=r['file']
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def git(*args):return subprocess.check_output(['git','-C',str(wt),*args],env=env).decode().strip()
def save(name,data):(case/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
assert c['errors']==0 and c['process_exit']==0 and git('branch','--show-current')==branch
assert hashlib.sha256((wt/file).read_bytes()).hexdigest()==r['sha256']==c['sha256']
assert git('rev-parse','HEAD')==r['base'] and git('diff','--name-only').splitlines()==[file]
assert git('diff','--numstat').split('\t')[:2]==['6','0']
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path='',method='GET',data=None):
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data is not None else None)
    with urllib.request.urlopen(req,timeout=60) as response:return json.load(response)
assert api()['path_with_namespace']=='x3/x3-project'
subprocess.run(['git','-C',str(wt),'add','--',file],check=True,env=env)
msg=case/'commit_message.txt';msg.write_text('X3NEW-修复活动中心自动恢复误触集卡册直达\n\n仅在本分支IsDirectWindowTab入口加mAutoSwitchingTab防护，保留手动点击及现有钓鱼直达。未同步df整文件，未改鉴赏证预览。离线编译0错，实机待验。\n',encoding='utf-8')
with (case/'commit.log').open('wb') as log:p=subprocess.run(['git','-C',str(wt),'commit','-q','-F',str(msg)],stdout=log,stderr=subprocess.STDOUT,env=env)
assert p.returncode==0,'see commit.log'
tip=git('rev-parse','HEAD');assert not git('status','--porcelain')
assert git('diff','--name-only',r['base'],tip).splitlines()==[file]
save('commit_receipt.json',{'tip':tip,'base':r['base'],'branch':branch,'file':file,'source_sha256':r['sha256'],'exit':p.returncode})
subprocess.run(['git','-C',str(wt),'fetch','origin',target],check=True,env=env)
latest=git('rev-parse','origin/'+target);incoming=git('diff','--name-only',r['base'],latest).splitlines();assert file not in incoming,'scoped target changed; review before push'
preview=subprocess.run(['git','-C',str(wt),'merge-tree','--write-tree','HEAD','origin/'+target],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert preview.returncode==0,preview.stdout.decode('utf-8','replace')[:2000]
with (case/'push.log').open('wb') as log:p=subprocess.run(['git','-C',str(wt),'push','-u','origin',branch],env=env,stdout=log,stderr=subprocess.STDOUT)
assert p.returncode==0,'see push.log'
remote=git('ls-remote','origin','refs/heads/'+branch).split()[0];assert remote==tip
body=f'''活动中心恢复上次页签时，RefreshChildCount/SwitchTempTab会同步回调OnClickActivityTab。直达分支原来不检查mAutoSwitchingTab，会误打开集卡册并关闭活动中心。

本MR从最新origin/{target}基线`{r['base']}`独立修改，只在`{file}`的IsDirectWindowTab分支开头增加mAutoSwitchingTab时return的防护和原因注释：**1文件、6行新增、0删除**。玩家手动点击仍执行原路径；目标分支当前已有的ActvDirectWindowTab钓鱼图鉴/排行直达、BI及其它改动全部原字节保留，没有把df整文件覆盖过来，没有cherry-pick。

范围：不改UICardBookHandbook、任何礼包曝光/购买逻辑、prefab、配置、资源、协议。df对应修复见!5505；本MR无需等df合入。

验证：新离线客户端编译exit0/0错误，{c['sources']}源/{c['refs']}引用；命令`{' '.join(c['command'])}`，cwd`{c['cwd']}`，日志`{c['log']}`。去掉本次插入块与本目标基线逐字节相等；仅1文件6增0删。源SHA256`{r['sha256']}`与编译一致；推送前最新目标`{latest}`没有改本文件，只读merge-tree无冲突。

实机未验（未取得共享Unity交接，未改主仓）：待验证“点集卡册→退出→再开活动中心”、普通页签落点、玩家手动集卡册/钓鱼直达及仅直达页签场景。编译与静态检查不表示GUI运行验收通过；C#须随客户端DLC交付，不自行合并/部署。

只读核查：本基线UICardBookHandbook.CertPreview仍写死11004×32、19003×13、7001×11、4302×4，OpenCert直接使用；按leader指令只回报，本MR不改。

tip`{tip}`；证据`C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/CardBookJump_dev_master_最小防护/{target}/`。
'''
(case/'mr_description.md').write_text(body,encoding='utf-8')
matches=api('merge_requests?state=all&source_branch='+urllib.parse.quote(branch,safe=''));assert not matches,'existing MR: do not duplicate'
m=api('merge_requests','POST',{'source_branch':branch,'target_branch':target,'title':'X3NEW-修复活动中心自动恢复误触集卡册直达（'+target+'最小防护）','description':body,'remove_source_branch':False})
assert m['sha']==tip and m['state']=='opened' and not m.get('draft')
save('mr_created.json',m)
closed=api(f"merge_requests/{m['iid']}",'PUT',{'state_event':'close'});assert closed['state']=='closed'
save('reopen_inflight.json',{'iid':m['iid'],'tip':tip,'state':'closed'})
opened=api(f"merge_requests/{m['iid']}",'PUT',{'state_event':'reopen'});assert opened['state']=='opened'
m=api(f"merge_requests/{m['iid']}?with_merge_status_recheck=true");assert m['sha']==remote==tip and m['state']=='opened' and not m.get('draft')
save('mr_remote.json',m)
result={k:m.get(k) for k in ['iid','web_url','sha','state','draft','has_conflicts','merge_status','detailed_merge_status']};result.update(branch=branch,target=target,remote_sha=remote,close_then_reopen=True,source_sha256=r['sha256'],latest_target=latest,incoming_files=incoming,merge_preview_exit=preview.returncode,compile_errors=0,runtime='未核',new_ai_result='pending')
save('publish_receipt.json',result);print(json.dumps(result,ensure_ascii=False),flush=True)
subprocess.run([sys.executable,r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1ca6d-19d3-7783-97f3-bc8895e25ca7','--status','已提交','--msg',f"集卡跳转{target}小MR!{m['iid']} {m['web_url']} tip{tip}已推，ls-remote/API核实一致，非Draft已close/reopen触发审查。最新本目标独立插入防护6行0删，仅UIActvMainPanel，未整文件同步、保留目标钓鱼/埋点。新离线编译0错，实机未验未合。鉴赏证本目标仍写死四项，按指令只读未改。"],check=True,env=env)

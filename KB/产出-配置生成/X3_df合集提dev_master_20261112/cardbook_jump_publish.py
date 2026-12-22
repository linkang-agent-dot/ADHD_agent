import hashlib,json,os,subprocess,time,urllib.parse,urllib.request,winreg
from pathlib import Path
ROOT=Path(__file__).resolve().parent;HERE=ROOT/'CardBookJump_CertPreview_重做5416'
def load(n):return json.loads((HERE/n).read_text(encoding='utf-8'))
inv=load('inventory.json');setup=load('worktree.json');c=load('compile_receipt.json');wt=Path(setup['wt']);branch=setup['branch']
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def git(*args):return subprocess.check_output(['git','-C',str(wt),*args],env=env).decode().strip()
assert c['errors']==0 and c['process_exit']==0 and git('branch','--show-current')==branch and git('rev-parse','HEAD')==inv['base']
assert git('diff','HEAD','--name-only').splitlines()==sorted(inv['files'])
for f,sha in c['source_sha256'].items():assert hashlib.sha256((wt/f).read_bytes()).hexdigest()==sha
subprocess.run(['git','-C',str(wt),'add','--',*inv['files']],check=True,env=env)
message=HERE/'commit_message.txt';message.write_text('X3NEW-修复集卡册自动直达与鉴赏证配置预览\n\n在最新df重做5416两处根因修复，保留新钓鱼直达分支；自动页签恢复不打开直达窗口。鉴赏证按当前册黑金首得奖励汇总展示，并适配禁用横排布局/缩放模板。只2CS，离线客户端编译0错；未实机、未改配置或购买发奖。\n',encoding='utf-8')
with (HERE/'commit.log').open('wb') as f:p=subprocess.run(['git','-C',str(wt),'commit','-q','-F',str(message)],stdout=f,stderr=subprocess.STDOUT,env=env)
assert p.returncode==0,'normal commit hook failure; see commit.log'
tip=git('rev-parse','HEAD');assert not git('status','--porcelain') and git('diff','--name-only',inv['base'],tip).splitlines()==sorted(inv['files'])
(HERE/'commit_receipt.json').write_text(json.dumps({'tip':tip,'base':inv['base'],'branch':branch,'files':inv['files'],'compile_source_sha256':c['source_sha256'],'normal_commit_exit':p.returncode},ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run(['git','-C',str(wt),'fetch','origin','dev_festival'],check=True,env=env)
target=git('rev-parse','origin/dev_festival');incoming=git('diff','--name-only',inv['base'],target).splitlines();overlap=set(incoming)&set(inv['files']);assert not overlap,'new target changed scoped files; reassess: '+str(overlap)
preview=subprocess.run(['git','-C',str(wt),'merge-tree','--write-tree','HEAD','origin/dev_festival'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env);assert preview.returncode==0,preview.stdout.decode('utf-8','replace')[:2000]
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path,method='GET',data=None):
    request=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data is not None else None)
    with urllib.request.urlopen(request,timeout=60) as r:return json.load(r)
assert api('')['path_with_namespace']=='x3/x3-project'
with (HERE/'push.log').open('wb') as f:p=subprocess.run(['git','-C',str(wt),'push','-u','origin',branch],stdout=f,stderr=subprocess.STDOUT,env=env)
assert p.returncode==0,'normal push hook failed; see push.log'
remote=git('ls-remote','origin','refs/heads/'+branch).split()[0];assert remote==tip
body=f'''玩家点过集卡册后退出，再点“黑五狂欢”，活动中心会按旧页签索引自动回调，直接重开集卡册；鉴赏证购买预览仍显示原型写死奖励。这两个修复未随旧Draft !5416进df，本MR在最新df基线重新实现。

### 1. 自动页签恢复不触发直达

UIActvMainPanel的RefreshChildCount→SwitchTempTab会同步回调OnClickActivityTab。IsDirectWindowTab分支先检查mAutoSwitchingTab并return，后续正常SwitchTab负责落到普通页签。玩家手动点集卡册仍可打开；保留最新df的钓鱼图鉴/排行直达分支及“只有直达页签”的现有兜底。SelectActivityTab三个调用方保持原状。

### 2. 鉴赏证预览读当前册实际黑金奖励

移除4项写死数量，汇总当前m_Groups所有藏品的CardGallary.BpFirstGotRewards，用现役EndowHelper.GetPreviewEndowItems展开子包，只读其共享缓存；同道具用long合并、按指定展示顺序排序，未列道具保首次配置顺序。54张卡静态配置反查为：万能传奇信物52003×1、感恩鉴赏宝箱红230017×1、藏品礼盒橙230020×31、紫230019×32、英雄美酒7001×3、1小时加速11004×2。显示完整6种，先克隆齐格子再统一绑定，未使用格隐藏。

最新prefab的Rewards宽800/pivot0.5、4个200宽且缩放0.62的嵌套Slot，HorizontalLayoutGroup被禁用。新CS启用现有布局并按childScaleWidth计算真实宽度，先收间距，超宽才整体等比缩小；激活证书面板后强制重排，避免照搬旧代码后克隆格重叠。未改prefab/美术/文案表。

### 范围与验证

- 仅`{inv['files'][0]}`、`{inv['files'][1]}`；没有cherry-pick旧分支，没有覆盖旧版整文件，没有改购买/权益/发奖/配置/协议/服务端。
- 基线`{inv['base']}`；当前tip`{tip}`。推送前最新df`{target}`，本次两文件无交集、只读merge-tree无冲突。
- 静态核验自动/手动分支顺序、钓鱼分支保留、54卡→Reward子包→6种道具链、共享缓存只读、克隆先于绑定、激活后重排及0/1/4/6/12格宽度边界。
- 新离线GameMainLogic全量编译exit0/0错误，{c['sources']}源/{c['refs']}引用；共{c['warnings_total']}警告，未逐条证明既有。日志`{c['log']}`；命令`{' '.join(c['command'])}`。
- **未在Unity/真包内验证**：待实机走“点集卡册→退出→重开黑五狂欢”、手动直达、钓鱼直达，以及鉴赏证6格/数量/tips/多次开关。静态与编译不等运行验收完成；未操作共享Unity。

只改客户端CS，须随DLC发布，master线上不会因本MR自动生效。不自行合并；旧!5416由leader关闭。新MR合df后，再按安排用两个文件小MR同步dev/master，本轮先不做下游同步。

证据入口：C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/CardBookJump_CertPreview_重做5416/README.md。
'''
matches=api('merge_requests?state=all&source_branch='+urllib.parse.quote(branch,safe=''));assert len(matches)<=1
payload={'title':'X3NEW-修复集卡册自动直达与鉴赏证配置预览（重做5416）','description':body}
m=api(f"merge_requests/{matches[0]['iid']}",'PUT',payload) if matches else api('merge_requests','POST',{**payload,'source_branch':branch,'target_branch':'dev_festival','remove_source_branch':False})
for attempt in range(10):
    m=api(f"merge_requests/{m['iid']}")
    if m['sha']==tip:break
    time.sleep(1)
assert m['sha']==tip and m['state']=='opened' and not m.get('draft') and m['description'].rstrip('\n')==body.rstrip('\n')
(HERE/'mr_description.md').write_text(body,encoding='utf-8')
closed=api(f"merge_requests/{m['iid']}",'PUT',{'state_event':'close'});assert closed['state']=='closed'
(HERE/'reopen_inflight.json').write_text(json.dumps({'iid':m['iid'],'tip':tip,'state':'closed'}),encoding='utf-8')
opened=api(f"merge_requests/{m['iid']}",'PUT',{'state_event':'reopen'});assert opened['state']=='opened'
m=api(f"merge_requests/{m['iid']}?with_merge_status_recheck=true");assert m['state']=='opened' and m['sha']==tip and not m.get('draft')
(HERE/'mr_remote.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
r={k:m.get(k) for k in ['iid','web_url','sha','state','draft','has_conflicts','merge_status','detailed_merge_status']};r.update(remote_sha=remote,branch=branch,closed_then_reopened=True,base=inv['base'],latest_target=target,incoming_files=incoming,read_only_merge_preview_tree=preview.stdout.decode().strip(),normal_push_exit=p.returncode,new_ai_result='pending')
(HERE/'publish_receipt.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(r,ensure_ascii=False),flush=True)
subprocess.run(['python',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1ca6d-19d3-7783-97f3-bc8895e25ca7','--status','已提交','--msg',f"重做5416新df MR!{m['iid']} {m['web_url']} tip{tip}已推，ls-remote/API一致，非Draft并close→reopen。仅2CS、无cherry-pick，新离线编译0错；跳转guard保留新钓鱼分支，鉴赏证读54卡配置6项并修disabled布局/真实缩放。未实机未合，旧5416留leader关；dev/master两文件同步待df合后安排。"],check=True)

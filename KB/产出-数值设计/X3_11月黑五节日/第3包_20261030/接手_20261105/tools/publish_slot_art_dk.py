"""Commit only five cells, publish the authorized WIP branch, annotate dependency."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,subprocess,sys,urllib.request,winreg,re
R=Path(__file__).resolve().parents[1];O=R/'图标背景DK_2120';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
f=json.loads((O/'冻结输入.json').read_text(encoding='utf-8'));c=json.loads((O/'五单元格修改与引用证据.json').read_text(encoding='utf-8'))
branch=c['branch'];ap=argparse.ArgumentParser();ap.add_argument('action',choices=['commit','push','mr']);a=ap.parse_args()
def git(*args):return subprocess.check_output(['git','-C',str(W),*args]).decode('utf-8').strip()
assert git('branch','--show-current')==branch
for p,h in f['source_sha256'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==h
if a.action=='commit':
 export=json.loads((O/'导表回执.json').read_text(encoding='utf-8'));assert export['export_exit']==0 and len(export['decoded_bytes'])==5
 assert git('rev-parse','HEAD')==f['parent'] and not git('diff','--cached','--name-only')
 assert set(git('diff','--name-only').splitlines())==set(f['files'])
 subprocess.run(['git','-C',str(W),'add','--',*f['files']],check=True)
 assert git('write-tree')==f['tree']
 msg=O/'commit_message.txt';msg.write_text('X3NEW-3791 星璃老虎机四道具图标与活动背景引用定稿DK\n\n仅修改Item3791001~4.DK_Icon及ActvOnline103791.ActvImg五个单元格；数值、品质底板和schema不变。\n依赖Claude linkang-ed界面MR注册对应Display/Path/资源，必须配套合入并同批导表/交付，不能单独发布。\n本地官方导表exit0，实际Item/ActvOnline bytes反查五键一致；图片加载及连续录屏仍待配套资源与共享窗口。\n',encoding='utf-8')
 p=subprocess.run(['git','-C',str(W),'-c','i18n.commitencoding=utf-8','commit','-F',str(msg)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (O/'commit.log').write_bytes(p.stdout);print(p.stdout.decode('utf-8',errors='replace')[-1500:]);assert p.returncode==0
 head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==f['parent'] and git('rev-parse','HEAD^{tree}')==f['tree'] and not git('status','--porcelain')
 result={**f,'branch':branch,'commit':head,'clean':True,'push_executed':False,'merged':False,'deployed':False,'runtime_accepted':False,'resource_dependency_owner':'Claude linkang-ed','resource_dependency_mr':'待leader转交编号，描述以owner和五个精确DK键建立依赖'}
 (O/'本地追加提交.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('LOCAL_COMMIT_VERIFIED',head)
else:
 rec=json.loads((O/'本地追加提交.json').read_text(encoding='utf-8'));head=rec['commit']
 assert git('rev-parse','HEAD')==head and not git('status','--porcelain')
 env=os.environ.copy()
 if not env.get('GITLAB_TAP4FUN_TOKEN'):
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as key:env['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(key,'GITLAB_TAP4FUN_TOKEN')[0]
 def api(path,method='GET',payload=None):
  headers={'PRIVATE-TOKEN':env['GITLAB_TAP4FUN_TOKEN']};data=None
  if payload is not None:data=json.dumps(payload,ensure_ascii=False).encode('utf-8');headers['Content-Type']='application/json; charset=utf-8'
  req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,headers=headers,data=data,method=method)
  with urllib.request.urlopen(req,timeout=60) as response:return json.load(response)
 assert api('')['path_with_namespace']=='x3/x3-project'
 m=api('merge_requests/5230');assert m['source_branch']==branch and m['target_branch']=='dev_festival' and m['state']=='opened' and (m.get('work_in_progress') or m.get('draft'))
 if a.action=='push':
  # No force and no skipped hooks; a concurrent remote update will be rejected.
  with (O/'push.log').open('wb') as log:p=subprocess.run(['git','-C',str(W),'push','origin',branch],env=env,stdout=log,stderr=subprocess.STDOUT)
  remote=git('ls-remote','origin','refs/heads/'+branch)
  assert remote==head+'\trefs/heads/'+branch,('Remote does not match; see push.log',p.returncode,remote)
  assert not git('log','origin/'+branch+'..'+branch,'--oneline')
  result={'verified_at':datetime.datetime.now().astimezone().isoformat(),'branch':branch,'local_sha':head,'remote_readback':remote,'push_process_exit':p.returncode,'no_unpushed_commits':True,'merged':False,'deployed':False}
  (O/'推送逐SHA核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('PUSH_VERIFIED_BY_LS_REMOTE',remote)
 else:
  assert git('ls-remote','origin','refs/heads/'+branch)==head+'\trefs/heads/'+branch
  assert m['sha']==head
  before=m.get('description') or '';(O/'MR描述_写前最新.md').write_text(before,encoding='utf-8')
  marker='<!-- slot-art-dk-2120 -->';end='<!-- /slot-art-dk-2120 -->'
  clean=re.sub(re.escape(marker)+r'.*?'+re.escape(end)+r'\s*','',before,flags=re.S)
  table='\n'.join('|'+x['id']+'|'+x['field']+'|'+x['new']+'|' for x in c['changes'])
  block=f'''{marker}
## 21:20 追加：星璃定稿图标/背景，强依赖ed界面资源MR

**本MR与Claude linkang-ed的v5界面/美术MR必须配套合入。五个DK的Display/Path/图片资源由ed注册，不在本配置增量内。不能只合配置或只发配置，必须两边齐全后在集成版本统一导表、生成资源依赖清单、打包与实载验收。** 配套MR编号/注册SHA待leader转交；此依赖未解除前保持WIP且不发布。

最新配置追加提交：`{head}`，父`{f['parent']}`；同源分支也包含此前四列schema提交`f005f073`。本次只改2张TSV、5个单元格，不改数值、限购、奖池概率、字段schema、界面代码或资源注册。

|行ID|真实TSV字段|新DK|
|---|---|---|
{table}

Item图标字段是`DK_Icon`（0基20/第21列；生成属性`DKIcon`）；另有`DK_MiniIcon`、`DK_Prefab`、`DK_Background`，本次均未改，四行品质底板仍为`DK_Bg_CM_Item4`，没有名为IconBg的列。活动背景是`ActvImg`（0基22/第23列），不是`ActvIcon`；AO103792/103793未换图。

本轮本人WT官方全量ExportTable exit0，真实Item/ActvOnline bytes已反查五键一致，tableResInfo生成输出已包含五键。仅数据变更，不重生成协议/CfgProtos；没有把导表exit0当图片加载通过。基座尚无五个新DK注册，图片实载及连续录屏仍待ed资源与共享窗口。父提交代码编译/44单测证据只证明代码，不能替代这些GUI验收。

标准独审按同一冻结tree`{f['tree']}`进行，最新台账/verify及原基座遗留冲突以KB `接手_20261105/图标背景DK_2120/`为准；不因本次五处引用正确就放行原504/505及协议tag81整合冲突。
{end}'''
  desc=clean.rstrip()+'\n\n'+block+'\n';(O/'MR描述_含配套依赖.md').write_text(desc,encoding='utf-8')
  api('merge_requests/5230','PUT',{'description':desc})
  after=api('merge_requests/5230');assert after['sha']==head and (after.get('work_in_progress') or after.get('draft')) and after['description'].rstrip()==desc.rstrip()
  (O/'MR描述更新回读.json').write_text(json.dumps(after,ensure_ascii=False,indent=2),encoding='utf-8');print('MR_DEPENDENCY_READBACK',after['web_url'],head)

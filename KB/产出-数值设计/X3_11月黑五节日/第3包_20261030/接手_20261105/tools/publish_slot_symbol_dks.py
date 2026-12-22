"""Publish the checked SymbolDKs TSV/schema pair to the existing WIP base MR."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,subprocess,sys,urllib.request,winreg,re
R=Path(__file__).resolve().parents[1];O=R/'转轮图案SymbolDKs_2128';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
f=json.loads((O/'冻结输入.json').read_text(encoding='utf-8'));a=json.loads((O/'加列逐格核对.json').read_text(encoding='utf-8'));branch=f['branch']
ap=argparse.ArgumentParser();ap.add_argument('action',choices=['commit','push','mr']);args=ap.parse_args()
def git(*cmd):return subprocess.check_output(['git','-C',str(W),*cmd]).decode('utf-8').strip()
assert git('branch','--show-current')==branch
for p,h in f['source_sha256'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==h
if args.action=='commit':
 gen=json.loads((O/'导表隔离生成与bytes反查.json').read_text(encoding='utf-8'));client=json.loads((O/'client_compile_receipt.json').read_text(encoding='utf-8'));server=json.loads((O/'服务端编译与单测回执.json').read_text(encoding='utf-8'))
 assert gen['ExportTable_exit']==gen['GenCSharp_exit']==0 and gen['decoded_bytes']['field_numbers']['SymbolDKs']==16
 assert client['result']['tree']==server['tree']==f['tree'] and client['result']['exit_code']==0 and not client['result']['errors']
 assert server['server_errors']==server['unit_tests_failed']==0 and server['unit_tests_passed']==44
 assert git('rev-parse','HEAD')==f['parent'] and not git('diff','--cached','--name-only')
 assert set(git('diff','--name-only').splitlines())==set(f['files'])
 subprocess.run(['git','-C',str(W),'add','--',*f['files']],check=True);assert git('write-tree')==f['tree']
 message=O/'commit_message.txt';message.write_text('X3NEW-3791 为星璃老虎机追加六项转轮图案SymbolDKs配置及生成类\n\n客户端string[]追加表尾tag16，六DK与SymbolItems逐项一致，旧字段1~15及SReward均保留。\n本人WT官方导表/隔离GenCSharp exit0，真实bytes反查通过；双端编译0错，44单测通过。\n六新DK由linkang-ed界面资源MR注册，与基座配置必须配套合入并同批集成验证；不改UI业务代码或网络协议。\n',encoding='utf-8')
 p=subprocess.run(['git','-C',str(W),'-c','i18n.commitencoding=utf-8','commit','-F',str(message)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(O/'commit.log').write_bytes(p.stdout)
 print(p.stdout.decode('utf-8',errors='replace')[-1800:]);assert p.returncode==0
 head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==f['parent'] and git('rev-parse','HEAD^{tree}')==f['tree'] and not git('status','--porcelain')
 receipt={**f,'commit':head,'clean':True,'push_executed':False,'merged':False,'deployed':False,'resource_runtime_accepted':False,'verification':{'ExportTable_exit':0,'GenCSharp_exit':0,'server_errors':0,'client_errors':0,'unit_tests_passed':44,'unit_tests_failed':0}}
 (O/'本地追加提交.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('LOCAL_COMMIT_VERIFIED',head)
else:
 rec=json.loads((O/'本地追加提交.json').read_text(encoding='utf-8'));head=rec['commit'];assert git('rev-parse','HEAD')==head and not git('status','--porcelain')
 env=os.environ.copy()
 if not env.get('GITLAB_TAP4FUN_TOKEN'):
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as key:env['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(key,'GITLAB_TAP4FUN_TOKEN')[0]
 def api(path,method='GET',payload=None):
  headers={'PRIVATE-TOKEN':env['GITLAB_TAP4FUN_TOKEN']};data=None
  if payload is not None:data=json.dumps(payload,ensure_ascii=False).encode('utf-8');headers['Content-Type']='application/json; charset=utf-8'
  req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,headers=headers,data=data,method=method)
  with urllib.request.urlopen(req,timeout=60) as response:return json.load(response)
 assert api('')['path_with_namespace']=='x3/x3-project'
 mr=api('merge_requests/5230');assert mr['source_branch']==branch and mr['target_branch']=='dev_festival' and mr['state']=='opened' and (mr.get('work_in_progress') or mr.get('draft'))
 if args.action=='push':
  with (O/'push.log').open('wb') as stream:p=subprocess.run(['git','-C',str(W),'push','origin',branch],env=env,stdout=stream,stderr=subprocess.STDOUT)
  remote=git('ls-remote','origin','refs/heads/'+branch);assert remote==head+'\trefs/heads/'+branch,('Remote mismatch',p.returncode,remote)
  assert not git('log','origin/'+branch+'..'+branch,'--oneline')
  (O/'推送逐SHA核对.json').write_text(json.dumps({'verified_at':datetime.datetime.now().astimezone().isoformat(),'branch':branch,'local_sha':head,'remote_readback':remote,'push_process_exit':p.returncode,'no_unpushed_commits':True,'merged':False,'deployed':False},ensure_ascii=False,indent=2),encoding='utf-8');print('PUSH_VERIFIED_BY_LS_REMOTE',remote)
 else:
  assert git('ls-remote','origin','refs/heads/'+branch)==head+'\trefs/heads/'+branch and mr['sha']==head
  before=mr.get('description') or '';(O/'MR描述_写前最新.md').write_text(before,encoding='utf-8')
  start='<!-- slot-symbol-dks-2128 -->';end='<!-- /slot-symbol-dks-2128 -->';clean=re.sub(re.escape(start)+r'.*?'+re.escape(end)+r'\s*','',before,flags=re.S)
  clean=clean.replace('最新配置追加提交：`b774acaed823c813b74f1c8769de4ba2e05b662e`','21:20配置追加提交：`b774acaed823c813b74f1c8769de4ba2e05b662e`')
  table='\n'.join('|'+str(x['symbol_index_one_based'])+'|'+x['item_name']+'（'+str(x['item_id'])+'）|'+x['DK']+'|' for x in a['symbol_mapping'])
  block=f'''{start}
## 21:28 追加：六项转轮图案SymbolDKs与官方配置生成类

最新基座提交`{head}`（父`{f['parent']}`），同一分支已包含此前SupremeSkinID/DKLegendVideo/DKSupremeVideo/SReward加列及必要CfgProtos。此次只改ActvSlotMachine TSV与官方生成的ActvSlotMachine.cs两个文件；ConstCfg和其余563个CfgProtos逐字节相同，无需制造空改动。

`ActvSlotMachine103791.SymbolDKs`为客户端`string[]`，追加表尾（0基15/第16列），实际配置proto字段号16；旧1～15号位不挪。严格与`SymbolItems`顺序一致，数组下标0对应符号1，不按独立的`RuleSymbolOrder=4,6,1,2,3,5`重排：

|符号序号|对应实际道具|SymbolDKs|
|---|---|---|
{table}

**本节六DK由Claude linkang-ed的界面资源MR注册，连同21:20的五个图标/背景，共11个DK依赖，必须与本基座MR配套合入；两边齐全后按集成版本统一导表、资源依赖生成、打包与实载，不能只发配置。** 配套MR编号/注册SHA仍待leader转交，未擅自写ed拥有的Display/Path/图片/prefab/UI业务代码。

本人WT全量ExportTable exit0、隔离GenCSharp exit0；实际bytes核六项顺序和tag16，Supreme104404/普通视频空/至尊视频及SReward四真212假保留。本轮按冻结tree`{f['tree']}`服务端/客户端编译0错、44单测通过；配置proto证据存KB，必要官方CfgProtos与TSV同批提交，忽略的bytes/proto不强制入库。没有在共享主仓跑GenCSharp，没有使用共享Unity或测试服。

资源注册/真实转轮显示及连续录屏未验；旧界面尚未消费新图案列，需ed在v5中接入并逐六种图案核对。标准独审438条及既有基座整合阻断以KB `接手_20261105/转轮图案SymbolDKs_2128/` 为准，仍WIP，不合并、不部署。
{end}'''
  desc=clean.rstrip()+'\n\n'+block+'\n';(O/'MR描述_含六图案依赖.md').write_text(desc,encoding='utf-8');api('merge_requests/5230','PUT',{'description':desc})
  after=api('merge_requests/5230');assert after['sha']==head and (after.get('work_in_progress') or after.get('draft')) and after['description'].rstrip()==desc.rstrip()
  (O/'MR描述更新回读.json').write_text(json.dumps(after,ensure_ascii=False,indent=2),encoding='utf-8');print('WIP_MR_SYMBOL_DKS_READBACK',after['web_url'],head)

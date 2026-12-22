"""Publish the one-cell correction and replace the obsolete six-art MR contract."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,re,subprocess,urllib.request,winreg
R=Path(__file__).resolve().parents[1];O=R/'SymbolDKs_三图回落更正_2128';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
f=json.loads((O/'冻结输入.json').read_text(encoding='utf-8'));a=json.loads((O/'单格更正逐格核对.json').read_text(encoding='utf-8'));branch=f['branch']
ap=argparse.ArgumentParser();ap.add_argument('action',choices=['commit','push','mr']);args=ap.parse_args()
def git(*cmd):return subprocess.check_output(['git','-C',str(W),*cmd]).decode('utf-8').strip()
assert git('branch','--show-current')==branch
for p,h in f['source_sha256'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==h
if args.action=='commit':
 e=json.loads((O/'官方导表与真实bytes空位反查.json').read_text(encoding='utf-8'));assert e['ExportTable_exit']==0 and e['count']==6 and e['empty_positions_one_based']==[2,3,5]
 assert git('rev-parse','HEAD')==f['parent'] and not git('diff','--cached','--name-only') and set(git('diff','--name-only').splitlines())==set(f['files'])
 for folder,h in f['code_and_resource_trees_identical_to_parent'].items():assert git('rev-parse','HEAD:'+folder)==h
 subprocess.run(['git','-C',str(W),'add','--',*f['files']],check=True);assert git('write-tree')==f['tree']
 msg=O/'commit_message.txt';msg.write_text('X3NEW-3791 转轮仅三种新道具用专属图并保留系统道具空位\n\n按用户更正，仅将SymbolDKs第2/3/5项设空串，保留6位置；第1/4/6项仍用宝箱/勋章/老虎机币专属图。\n只改一个TSV数据单元格；既有系统道具图标、schema和生成类不变。本人WT官方导表exit0，实际bytes长度6、三空位正确。\n客户端须按原下标读取，空串回落对应Item.DKIcon，不过滤或压缩数组；与ed界面资源MR配套验证，未声称GUI已验。\n',encoding='utf-8')
 p=subprocess.run(['git','-C',str(W),'-c','i18n.commitencoding=utf-8','commit','-F',str(msg)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(O/'commit.log').write_bytes(p.stdout);print(p.stdout.decode('utf-8',errors='replace')[-1600:]);assert p.returncode==0
 head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==f['parent'] and git('rev-parse','HEAD^{tree}')==f['tree'] and not git('status','--porcelain')
 r={**f,'commit':head,'clean':True,'push_executed':False,'merged':False,'deployed':False,'resource_runtime_accepted':False,'UI_fallback_accepted':False,'verification':{'ExportTable_exit':0,'actual_array_count':6,'empty_positions_one_based':[2,3,5],'schema_or_code_changed':False,'new_compile_required':False,'parent_compile_receipt':str(R/'转轮图案SymbolDKs_2128/最终交付核对回执.json')}}
 (O/'本地追加提交.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print('LOCAL_COMMIT_VERIFIED',head)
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
 m=api('merge_requests/5230');assert m['source_branch']==branch and m['target_branch']=='dev_festival' and m['state']=='opened' and (m.get('work_in_progress') or m.get('draft'))
 if args.action=='push':
  with (O/'push.log').open('wb') as stream:p=subprocess.run(['git','-C',str(W),'push','origin',branch],env=env,stdout=stream,stderr=subprocess.STDOUT)
  remote=git('ls-remote','origin','refs/heads/'+branch);assert remote==head+'\trefs/heads/'+branch,('Remote mismatch',p.returncode,remote)
  assert not git('log','origin/'+branch+'..'+branch,'--oneline')
  (O/'推送逐SHA核对.json').write_text(json.dumps({'verified_at':datetime.datetime.now().astimezone().isoformat(),'branch':branch,'local_sha':head,'remote_readback':remote,'push_process_exit':p.returncode,'no_unpushed_commits':True,'merged':False,'deployed':False},ensure_ascii=False,indent=2),encoding='utf-8');print('PUSH_VERIFIED_BY_LS_REMOTE',remote)
 else:
  assert git('ls-remote','origin','refs/heads/'+branch)==head+'\trefs/heads/'+branch and m['sha']==head
  before=m.get('description') or '';(O/'MR描述_更正前最新.md').write_text(before,encoding='utf-8')
  start='<!-- slot-symbol-dks-2128 -->';end='<!-- /slot-symbol-dks-2128 -->';assert before.count(start)==before.count(end)==1
  clean=re.sub(re.escape(start)+r'.*?'+re.escape(end)+r'\s*','',before,flags=re.S)
  fallback={int(x['ID']):x for x in a['fallback_items']};ids=[3791003,19003,11004,3791002,52003,3791001];names=['星璃兑换币宝箱','传奇技能书','1小时通用加速','星璃纪念勋章','万能传奇信物','星璃老虎机币']
  table='\n'.join('|'+str(i+1)+' / '+str(i)+'|'+name+'（'+str(ident)+'）|'+(a['after_array'][i] or '空串 → '+fallback[ident]['DK_Icon'])+'|' for i,(ident,name) in enumerate(zip(ids,names)))
  block=f'''{start}
## 21:28 用户更正：仅三种新道具用专属转轮图，系统道具空则回落

**此节替代此前“六张全专属图、11DK依赖”的方案。** 用户定：“系统内已有的道具不用改”。最新提交`{head}`（父`{f['parent']}`）仅改103791.SymbolDKs一个数据单元格；第2/3/5位设为空串，第1/4/6位保留专属图。六个位置仍与SymbolItems逐项一致，schema/tag16/CfgProtos及原有系统道具图标均不变。

|符号序号 / 数组下标|对应实际道具|SymbolDKs或空值回落|
|---|---|---|
{table}

TSV原值为（连续逗号保留空项，不填减号或字面双引号）：
```text
{a['after_value']}
```

官方FieldTypes.List(Str)实测保留空元素，register_depend_res跳过空项；本轮本人WT全量ExportTable exit0，**真实bytes反查Count=6且第2/3/5位仍为空串**。旧生成类case130逐个ReadString无条件Add，不过滤空项；schema/代码无差量，本次未重新编译，父提交双端0错/44单测证据对应相同代码，不能冒称新跑。

**给ed的读取契约：按SymbolItems原下标读SymbolDKs；null/empty时回落该位置Item.DKIcon；禁止Where/RemoveAll等过滤空元素，防止第4/6图错位。** 主转轮、结果、规则页都要核对。此约定已通过dispatch报leader转ed，ed接入/实机回落仍未验。

资源需求由11降为**8个DK**：21:20的四道具图标＋活动背景5个，以及本节宝箱/勋章/老虎机币转轮图3个。系统道具19003/11004/52003不用专属转轮资源；此前五图标/背景、既有系统道具和品质底板不回退。**仍须与Claude linkang-ed界面资源MR配套合入，齐全后集成导表/打包/实载，不允许单发配置。** 配套MR号/注册SHA待leader转交。

标准独审现439条，新增“空位保序与回落”清单项；最终证据/台账见KB `接手_20261105/SymbolDKs_三图回落更正_2128/`。原基座整合冲突与GUI缺证仍未放行；本MR保持WIP，不合并、不部署。
{end}'''
  desc=clean.rstrip()+'\n\n'+block+'\n'
  for key in [a['before_array'][i] for i in [1,2,4]]:assert key not in desc
  (O/'MR描述_三图空位回落.md').write_text(desc,encoding='utf-8');api('merge_requests/5230','PUT',{'description':desc})
  after=api('merge_requests/5230');assert after['sha']==head and (after.get('work_in_progress') or after.get('draft')) and after['description'].rstrip()==desc.rstrip()
  (O/'MR描述更新回读.json').write_text(json.dumps(after,ensure_ascii=False,indent=2),encoding='utf-8');print('WIP_MR_EMPTY_SLOT_READBACK',after['web_url'],head)

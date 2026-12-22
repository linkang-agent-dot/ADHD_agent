"""Archive the reviewed SymbolDKs schema increment with explicit resource/UI limits."""
from pathlib import Path
import csv,collections,datetime,hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[1];O=R/'转轮图案SymbolDKs_2128';V=O/'配置审查';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
c=json.loads((O/'本地追加提交.json').read_text(encoding='utf-8'));push=json.loads((O/'推送逐SHA核对.json').read_text(encoding='utf-8'));mr=json.loads((O/'MR描述更新回读.json').read_text(encoding='utf-8'));a=json.loads((O/'加列逐格核对.json').read_text(encoding='utf-8'));g=json.loads((O/'导表隔离生成与bytes反查.json').read_text(encoding='utf-8'));client=json.loads((O/'client_compile_receipt.json').read_text(encoding='utf-8'));server=json.loads((O/'服务端编译与单测回执.json').read_text(encoding='utf-8'))
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
assert git('rev-parse','HEAD').decode().strip()==c['commit'] and not git('status','--porcelain').strip()
assert git('rev-parse','HEAD^{tree}').decode().strip()==c['tree']==client['result']['tree']==server['tree']
remote=git('ls-remote','origin','refs/heads/'+c['branch']).decode().strip();assert remote==push['remote_readback']==c['commit']+'\trefs/heads/'+c['branch']
assert mr['sha']==c['commit'] and mr['state']=='opened' and (mr.get('draft') or mr.get('work_in_progress')) and '共11个DK依赖' in mr['description']
assert all(x['DK'] in mr['description'] for x in a['symbol_mapping'])
assert g['ExportTable_exit']==g['GenCSharp_exit']==0 and client['result']['exit_code']==server['server_errors']==server['unit_tests_failed']==0 and not client['result']['errors']
assert server['unit_tests_passed']==44
for path,h in c['source_sha256'].items():assert hashlib.sha256(git('show',c['commit']+':'+path)).hexdigest()==h

verify=subprocess.run([sys.executable,'-X','utf8',r'C:/Users/linkang/.claude/skills/x3-config-review/scripts/verify_ledger.py',str(V)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
output=verify.stdout.decode('utf-8',errors='replace');(V/'verify_ledger_最终.log').write_text(output,encoding='utf-8');assert verify.returncode==0 and '✅ 台账完整' in output,output[:1000]
rows=[];parts={}
for p in sorted(V.glob('ledger_part*.csv')):
 rr=list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')));parts[p.stem]=dict(collections.Counter(x['结论'] for x in rr));rows+=rr
assert len(rows)==438 and len({x['条目ID'] for x in rows})==438
counts=dict(collections.Counter(x['结论'] for x in rows));failed=[x for x in rows if x['结论']=='不通过']

# Reconfirm all unchanged premises instead of pretending a prior screenshot proves UI.
old=json.loads((R/'UI配置列_2105'/'主会话复核证据.json').read_text(encoding='utf-8'));same_code={};same_tables={}
for path,data in old['source_slices'].items():
 raw=git('show',c['commit']+':'+path);assert hashlib.sha256(raw).hexdigest()==data['sha256'];same_code[path]=data['sha256']
for name,data in old['tables'].items():
 if name in ['Item','ActvOnline','ActvSlotMachine']:continue
 raw=git('show',c['commit']+':'+data['path']);assert hashlib.sha256(raw).hexdigest()==data['sha256'];same_tables[data['path']]=data['sha256']
previous_art=json.loads((R/'图标背景DK_2120'/'最终交付核对回执.json').read_text(encoding='utf-8'))
for path,h in previous_art['source_sha256'].items():assert hashlib.sha256(git('show',c['commit']+':'+path)).hexdigest()==h
assert set(git('diff-tree','--no-commit-id','--name-only','-r',c['commit']).decode().splitlines())==set(c['files'])
current_rows=list(csv.reader(__import__('io').StringIO(git('show',c['commit']+':'+a['path']).decode('utf-8-sig')),delimiter='\t'))
parent_rows=list(csv.reader(__import__('io').StringIO(git('show',c['parent']+':'+a['path']).decode('utf-8-sig')),delimiter='\t'))
assert all(n[:-1]==o for n,o in zip(current_rows,parent_rows)) and len(current_rows)==len(parent_rows)==7
keys=[x['DK'] for x in a['symbol_mapping']]
cmd=['git','-C',str(W),'grep','-n','-F',*[v for k in keys for v in ['-e',k.removeprefix('DK_')]],c['commit'],'--','client/Assets/Editor/Config/DisplayKey','client/Assets/Res/Config/DisplayKey']
reg=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);assert reg.returncode==1 and not reg.stdout.strip()
ui=subprocess.run(['git','-C',str(W),'grep','-n','-F','SymbolDKs',c['commit'],'--','client/Assets/Scripts/UI'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT);assert ui.returncode==1 and not ui.stdout.strip()
const_path='client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs';assert hashlib.sha256(git('show',c['commit']+':'+const_path)).hexdigest()==g['ConstCfg_sha256']
text_ex='client/Assets/Scripts/CSShared/Common/Cfg/CfgProtoTextEx.cs';assert (W/'gdconfig/Tools/table_exporter/CfgProtoTextEx.cs').read_bytes()==git('show',c['commit']+':'+text_ex)
proof={'commit':c['commit'],'tree':c['tree'],'parent':c['parent'],'only_two_changed_paths':c['files'],'old_fifteen_columns_unchanged':True,'decoded_config_fields':g['decoded_bytes'],'official_generated_changed_class':g['changed_CfgProtos'],'unchanged_generated_classes':g['unchanged_CfgProtos_count'],'same_business_source_sha256':same_code,'same_other_table_sha256':same_tables,'prior_five_DK_cells_preserved':previous_art['source_sha256'],'new_six_DK_registration_grep_exit':reg.returncode,'new_field_UI_consumer_grep_exit':ui.returncode,'CfgProtoTextEx_generated_unchanged':True,'failed_ledger_rows_verbatim':failed,'review_policy':'新字段仅有配置类，不等于UI接入；新六DK与前五DK共11个缺配套资源，保持未放行。旧配置/业务源码原样，前轮遗留及运行缺证按固定blob继承复核，不伪造测试。'}
(O/'主会话差量复核证据.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
history=[x for x in rows if x['来源']=='bug-index' and x['结论']=='不通过'];missing=[x['条目ID'] for x in history if 'commit' in x['证据'] or '修复提交' in x['证据']]
mapping='\n'.join('|'+str(x['symbol_index_one_based'])+' / '+str(x['symbol_index_one_based']-1)+'|'+x['item_name']+'（'+str(x['item_id'])+'）|'+x['DK']+'|' for x in a['symbol_mapping'])
readme=f'''# 星璃老虎机：SymbolDKs配置与生成类交付

leader与ed关心：哪个SHA可接、六图顺序、生成属性/字段号、资源和UI依赖是否放行。

当前远端基座 **`{c['commit']}`**，父`{c['parent']}`，分支`{c['branch']}`；已用git ls-remote逐SHA核对相同，WT clean。[WIP MR !5230]({mr['web_url']})→dev_festival，仍opened/WIP，未合并/未部署。此MR同时包含此前四个字段、必要生成类及五个图标/背景引用；本次只追加一张TSV和一个官方CfgProtos生成类。

## 字段契约与六项顺序

`ActvSlotMachine103791.SymbolDKs`：客户端`string[]`，表尾第16列（0基15），实际配置proto **tag16**，生成属性`SymbolDKs`。字段注释含DK_，官方导表按资源数组登记六项依赖；不是手拼普通字符串/不是新增网络协议。旧字段tag1～15不挪。

|符号序号 / 数组下标|SymbolItems实际道具|SymbolDKs|
|---|---|---|
{mapping}

六项严格跟`SymbolItems`一致。`RuleSymbolOrder=4,6,1,2,3,5`是另一套规则展示顺序，本次未改，也不用于重排该数组。最后的moonsigil图案按派单对应老虎机币3791001，不引入月亮球兑换券或新道具。

此前`SupremeSkinID=104404`、`DKLegendVideo`空、`DKSupremeVideo=DK_video_celeste_skin04_entrance_sbs`均保留；`SReward`仍仅21880001/21880044/21880087/21880173四条true，其余212条false。旧15列逐格不变，全部概率、奖励数量、阶段、价格、限购、文案及其它表未改。

## 官方生成与新鲜验证

- 本人WT完整官方ExportTable exit0、隔离目录GenCSharp exit0；源配置/命令/cwd/日志及SHA见[导表隔离生成与bytes反查](导表隔离生成与bytes反查.json)。没有在共享主仓跑GenCSharp。
- 全564个CfgProtos中仅ActvSlotMachine.cs有差量，另563个逐字节相同，含ConstCfg.cs与ActvSlotMachineReward.cs；CfgProtoTextEx生成结果也逐字节相同。没有为“生成物一起交”制造无意义改动；同MR已包含此前SReward对应生成类。
- 实际bytes反解核六个完整DK_键与道具顺序、tag16、旧tag1～15及四真/212假，均通过。生成的tableResInfo包含六键，配套资源owner可参考[本轮依赖清单](生成tableResInfo_配套重导参考.txt)，集成后仍须重导。
- 按同一冻结tree`{c['tree']}`：本轮服务端编译0错、现有44单测通过/0失败；全量GameMainLogic冻结离线编译0错。编译未连接共享Unity/3080/beta，未启动或部署服务器。下层DLL只复用已证明cs/asmdef输入相同的快照，非编译proto/meta差量如实登记在[冻结输入](冻结输入.json)。
- 忽略的proto/bytes留作证据，不强制混入MR；必要TSV与官方生成类同批提交，[generated_schema](generated_schema/)存真实本轮配置proto证据。

## 必须配套的资源与界面接入

六个新图案DK在此基座Display/Path均零命中，旧五个图标/背景也仍待ed配套，合计**11个DK依赖**。`SymbolDKs`在旧UI消费点为0，只有生成类有属性；所以这次不是转轮图案已显示或已验。

Claude linkang-ed负责在界面MR注册Display/Path/图片/meta，接入v5的`cfg.SymbolDKs`，逐六种图案核对并连续录屏。配套MR号/注册SHA待leader转交。**两份MR必须配套合入，两边齐全后按集成版本统一导表、资源依赖生成、打包与实载，不能只发基座配置。** !5230描述已明确并GET回读，未擅改ed的UI业务.cs/prefab/Layout/DK资产。

## 标准独审及未决项

范围3AO（103791/103792/103793），438条/4片：通过{counts.get('通过',0)}／不通过或未核{counts.get('不通过',0)}／不适用{counts.get('不适用',0)}，verify **✅台账完整**。[原台账](配置审查/)与[主会话差量复核](主会话差量复核证据.json)保留逐条证据；完整不等于整套活动通过。

去重后新增接续条件是“六图资源落库＋UI消费新列”，和上一轮五个DK共用配套资源依赖；缺项不伪造为通过。原基座Type505/网络proto tag81与目标撞号（已报14处整合冲突）、勋章获取跳到消耗入口、子活动按ContentID遍历未读绑定、兑换Sort不符清单、私密皮ShowReq、外部窗口/预购408h文案、完整价值/人群余额敞口与iGame部署等仍待协调；不是新字段引入的新数值问题。

历史单本轮未完成复验{len(history)}条，其中{len(missing)}条明确缺修复commit/继承证据：{', '.join(missing)}。交研发/QA补证，不将缺证报成历史BUG已全部复现。所有真实支付、跨服榜、卡册/皮肤属性与互动、结束补发/回收、长屏与录屏等实机项继续未验。

## 接管下一步

ed从远端`{c['commit']}`接续，使用上表0～5下标读取图案；提交11键注册及实际UI消费的MR号/SHA给leader。两MR集成后重导、核DK→GUID/meta→实体→依赖清单，再验证转轮六图、奖池/大奖记录与SBS/背景，并做连续录屏。旧返场纪念卡五项GUI记录仍未验，见[待验交接](../数值配置_v1_1502/纪念卡返场补充/GUI待验_交接说明.md)。本单没有complete该GUI记录。
'''
(O/'README.md').write_text(readme,encoding='utf-8')
receipt={**c,'final_checked_at':datetime.datetime.now().astimezone().isoformat(),'push_executed':True,'remote_readback':remote,'MR':{'iid':5230,'url':mr['web_url'],'state':mr['state'],'draft':True,'dependency_description_readback_equal':True},'SymbolDKs':g['decoded_bytes']['SymbolDKs'],'SymbolDKs_proto_tag':16,'previous_columns_unchanged':True,'ConstCfg_unchanged':True,'other_unchanged_generated_count':563,'review_counts':counts,'review_parts':parts,'review_verify_exit':verify.returncode,'review_complete_not_release_pass':True,'historical_unverified_rows':len(history),'historical_missing_commit_rows':missing,'new_UI_consumer_present':False,'resource_DK_registration_present':False,'resource_runtime_accepted':False,'GUI_accepted':False,'whole_activity_release_approved':False}
(O/'最终交付核对回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')

marker='<!-- slot-symbol-dks-current -->';end='<!-- /slot-symbol-dks-current -->'
body=f'''## 转轮图案：当前远端基座与字段接管

- 当前远端`{c['commit']}`（父b774acaed823），同分支`{c['branch']}`，[WIP !5230]({mr['web_url']})→dev_festival；逐SHA核推送，未合/未部署。包含此前四字段/生成类与五DK引用。
- `ActvSlotMachine.SymbolDKs`表尾客户端string[]/tag16，依SymbolItems顺序6项，旧1～15及SReward不变；只新增TSV＋一个官方生成类，ConstCfg与其它563类无差异。官方导表/隔离生成exit0、bytes六项反查通过、双端编译0错、44单测通过。
- 新六DK和此前五DK共11项资源依赖归ed，旧UI尚未消费SymbolDKs；须配套MR齐全后同批集成导表/打包/实载。字段映射、审查与接管下一步看[唯一入口](转轮图案SymbolDKs_2128/README.md)。438条独审{counts.get('通过',0)}通过/{counts.get('不通过',0)}未核或不通过/{counts.get('不适用',0)}不适用，verify✅仅表示完整；整体/GUI未放行。

'''
for path in [R/'README.md',R/'数值配置_v1_1502'/'README.md',R/'数值配置_v1_1502'/'决策记录_按模块.md',R/'数值配置_v1_1502'/'换皮清单.md']:
 text=path.read_text(encoding='utf-8');text=re.sub(re.escape(marker)+r'.*?'+re.escape(end)+r'\s*','',text,flags=re.S)
 text=text.replace('## 定稿图标与背景：当前远端基座','## 21:20图标背景记录（已由上方新基座包含）').replace('- 当前远端基座`b774acaed823c813b74f1c8769de4ba2e05b662e`','- 21:20远端基座`b774acaed823c813b74f1c8769de4ba2e05b662e`')
 b=body if path.parent==R else body.replace('(转轮图案SymbolDKs_2128/','(../转轮图案SymbolDKs_2128/')
 i=text.index('\n')+1;path.write_text(text[:i]+'\n'+marker+'\n'+b+end+'\n'+text[i:],encoding='utf-8')
for path in [R/'图标背景DK_2120'/'README.md',R/'UI配置列_2105'/'README.md']:
 text=path.read_text(encoding='utf-8');mark='<!-- superseded-by-symbol-dks -->'
 if mark not in text:
  i=text.index('\n')+1;text=text[:i]+f'\n{mark}\n后续SymbolDKs追加提交`{c["commit"]}`已推送并包含本目录改动；当前最新基座/配套依赖以[转轮图案接管入口](../转轮图案SymbolDKs_2128/README.md)为准。本目录原始回执保留当时状态，资源/GUI仍未放行。\n'+text[i:];path.write_text(text,encoding='utf-8')
print(json.dumps({'commit':c['commit'],'remote_verified':True,'review_counts':counts,'verify':'✅ 台账完整','SymbolDKs_tag':16,'resource_runtime_accepted':False,'MR':mr['web_url']},ensure_ascii=False))

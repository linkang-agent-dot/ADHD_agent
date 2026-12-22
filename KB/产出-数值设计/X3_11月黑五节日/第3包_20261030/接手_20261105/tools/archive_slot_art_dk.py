"""Finish the evidence ledger and register the published, still dependent DK patch."""
from pathlib import Path
import csv,collections,datetime,hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[1];O=R/'图标背景DK_2120';V=O/'配置审查';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
c=json.loads((O/'本地追加提交.json').read_text(encoding='utf-8'));p=json.loads((O/'推送逐SHA核对.json').read_text(encoding='utf-8'));m=json.loads((O/'MR描述更新回读.json').read_text(encoding='utf-8'));e=json.loads((O/'导表回执.json').read_text(encoding='utf-8'));changes=json.loads((O/'五单元格修改与引用证据.json').read_text(encoding='utf-8'))
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
assert git('rev-parse','HEAD').decode().strip()==c['commit'] and git('rev-parse','HEAD^{tree}').decode().strip()==c['tree']
assert not git('status','--porcelain').strip()
remote=git('ls-remote','origin','refs/heads/'+c['branch']).decode().strip();assert remote==p['remote_readback']==c['commit']+'\trefs/heads/'+c['branch']
assert m['sha']==c['commit'] and m['state']=='opened' and (m.get('draft') or m.get('work_in_progress'))
assert '必须配套合入' in m['description'] and all(x['new'] in m['description'] for x in changes['changes'])
assert e['export_exit']==0 and len(e['decoded_bytes'])==5
for path,h in c['source_sha256'].items():assert hashlib.sha256(git('show',c['commit']+':'+path)).hexdigest()==h

verify=subprocess.run([sys.executable,'-X','utf8',r'C:/Users/linkang/.claude/skills/x3-config-review/scripts/verify_ledger.py',str(V)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
output=verify.stdout.decode('utf-8',errors='replace');(V/'verify_ledger_最终.log').write_text(output,encoding='utf-8')
assert verify.returncode==0 and '✅ 台账完整' in output,output[:1200]
rows=[];part_counts={}
for f in sorted(V.glob('ledger_part*.csv')):
 part=list(csv.DictReader(f.open(encoding='utf-8-sig',newline='')));part_counts[f.stem]=dict(collections.Counter(r['结论'] for r in part));rows+=part
assert len(rows)==438 and len({x['条目ID'] for x in rows})==438
counts=dict(collections.Counter(r['结论'] for r in rows));failed=[r for r in rows if r['结论']=='不通过']

# Reuse only exactly identical source evidence from the preceding reviewed commit.
old=json.loads((R/'UI配置列_2105'/'主会话复核证据.json').read_text(encoding='utf-8'))
inherited={};baseline=c['parent'];assert baseline==old['commit']
for path,data in old['source_slices'].items():
 raw=git('show',c['commit']+':'+path);assert hashlib.sha256(raw).hexdigest()==data['sha256'];inherited[path]=data['sha256']
other_tables={}
for name,data in old['tables'].items():
 if name in ['Item','ActvOnline']:continue
 raw=git('show',c['commit']+':'+data['path']);assert hashlib.sha256(raw).hexdigest()==data['sha256'];other_tables[data['path']]=data['sha256']
unchanged_trees={x:git('rev-parse',c['commit']+':'+x).decode().strip() for x in ['client','server']}
assert all(git('rev-parse',baseline+':'+x).decode().strip()==h for x,h in unchanged_trees.items())
assert set(git('diff-tree','--no-commit-id','--name-only','-r',c['commit']).decode().splitlines())==set(c['files'])
paths=git('ls-tree','-r','--name-only',c['commit'],'--','client/Assets/Editor/Config/DisplayKey','client/Assets/Res/Config/DisplayKey').decode().splitlines()
# One source-tree grep suffices; exit 1 is the expected zero match result.
grep=subprocess.run(['git','-C',str(W),'grep','-n','-F',*[v for x in changes['changes'] for v in ['-e',x['new'].removeprefix('DK_')]],c['commit'],'--','client/Assets/Editor/Config/DisplayKey','client/Assets/Res/Config/DisplayKey'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
assert grep.returncode==1 and not grep.stdout.strip()
premises={'checked_commit':c['commit'],'tree':c['tree'],'parent':baseline,'reviewed_parent_evidence':str(R/'UI配置列_2105'/'主会话复核证据.json'),'code_and_all_resource_trees_unchanged':unchanged_trees,'inherited_source_sha256_verified':inherited,'inherited_other_table_sha256_verified':other_tables,'only_changed_cells':changes['changes'],'new_keys_in_frozen_Display_Path':[],'zero_match_grep_exit':grep.returncode,'tableResInfo_official_generated_contains_keys':True,'tracked_tableResInfo_in_resource_MR_pending':True,'source_findings_policy':'旧问题以相同blob及旧git-show证据继承；新增5个资源缺注册在本提交复核，按配套依赖保留失败，不伪造注册/不凭导表成功放行实载。','failed_ledger_rows_verbatim':failed}
(O/'主会话差量复核证据.json').write_text(json.dumps(premises,ensure_ascii=False,indent=2),encoding='utf-8')
dependency_rows=[r['条目ID'] for r in failed if any(x in r['证据'] for x in ['新DK','新背景','新图标','五个','5个','slotcoin','slot_bg_celeste','celeste_medal'])]
history=[r for r in rows if r['来源']=='bug-index' and r['结论']=='不通过']
missing=[r['条目ID'] for r in history if 'commit' in r['证据'] or '修复提交' in r['证据']]
true_baseline={'must-check-100','must-check-072','bug-lib-009','PC-014','bug-lib-019'}
assert true_baseline<={r['条目ID'] for r in failed}
table='\n'.join('|'+x['id']+'|'+x['field']+'|'+str(x['column_zero_based'])+'/'+str(x['column_one_based'])+'|'+x['old']+'|'+x['new']+'|' for x in changes['changes'])
readme=f'''# 星璃老虎机：定稿图标与背景配置引用

leader/ed关心：哪个提交可接、改哪列、配套资源齐不齐、能否单独发布。

基座分支`{c['branch']}`已推至 **`{c['commit']}`**，父`{baseline}`。`git ls-remote`逐SHA等于本地，工作区干净。此前四列提交`f005f073`也随同推到远端。[WIP MR !5230]({m['web_url']})目标dev_festival，仍opened/WIP；描述已回读核对包含五键和配套依赖，**未合并、未部署**。

## 五个单元格与真实列名

|行ID|TSV字段|索引：0基/第几列|旧值|新值|
|---|---|---|---|---|
{table}

Item表图标列确切叫`DK_Icon`（生成属性`DKIcon`），没有名为IconBg的列；`DK_MiniIcon`、`DK_Prefab`保持空，`DK_Background`四行仍`DK_Bg_CM_Item4`。活动背景列确切叫`ActvImg`；`ActvIcon`保持原值，103792/103793也没顺手改背景。其余单元格逐记录对照父提交完全不变，数值、品质、概率、限购、文案及schema均未动。

## 与ed界面资源MR的强依赖

本冻结tree的Display/Path对五个新键均零命中，也没有对应新图片；**这份配置不能单独合后发布**。资源由Claude linkang-ed注册（Display/Path/图片/meta以及必要资源依赖清单），配套MR号/注册SHA待leader转交。两份MR须配套合入，齐全后从集成版本统一导表、生成资源依赖清单、打包和实载验收。没有为凑导表通过伪造占位DK，也没有复制改写ed拥有的资源文件。

现有UISlotMachine主窗从Prefab加载，并非单凭AO.ActvImg渲染整屏；本次配置值不能证明实机背景已换，ed需按v5界面实现验证。四个道具需要在背包、奖池/抽奖按钮、兑换与礼包等实际使用页检查图标；主界面还要验证背景、对比度和遮挡。

## 导表、bytes与编译边界

- 本人WT官方全量ExportTable **exit0**，日志有三条成功签名且无Traceback；[导表回执](导表回执.json)登记输入/输出/cwd/命令/源码与日志SHA。
- 实际Item.bytes/ActvOnline.bytes反序列化，四个`DKIcon`及`ActvImg`五键均与派单一致；tableResInfo生成输出也含五键。资源owner可参考[本轮生成依赖清单](生成tableResInfo_配套重导参考.txt)，最后仍须按两MR集成结果重新导出。
- 纯字符串数据变更，不改C#/schema/协议，所以未重跑代码编译或GenCSharp；client/server整树与已编译父提交逐字节相同。父版本双端0错、44单测只是代码证据，**图片实载/GUI/连续录屏仍未验**。
- 不提交忽略的bytes、temp_dev或复制生成表到共享主仓；未使用共享Unity、3080、beta或Jenkins。

## 标准独立审查与未决项

范围3AO（103791/103792/103793），438条/4片。**通过{counts.get('通过',0)}／不通过或未核{counts.get('不通过',0)}／不适用{counts.get('不适用',0)}；verify✅只表示台账完整，不是发布验收通过。** [台账](配置审查/)与[主会话差量复核](主会话差量复核证据.json)按同一tree`{c['tree']}`。

去重后本次新增只有一个根因：**五DK资源未配套**；涉及多份清单的条目包括{', '.join(dependency_rows)}。保留不通过，待ed配套注册后再复查，不把它重复报成多个不同BUG。

原基座问题仍有：Type505/协议tag81与目标撞号（已报14处整合冲突的一部分，must-check-100）；勋章获取965208跳到消耗入口103793（bug-lib-009）；Shop/Daily仍按ContentID遍历而非宿主绑定（must-check-072）；兑换Sort与清单价格顺序不符（PC-014、bug-lib-019）。本次没有动这些源码/数值，详见[前一轮独审结论](../UI配置列_2105/独立审查与交付结论.md)。私密皮ShowReq、预购408h文案/真实窗口、卡限购与榜门槛、完整价值及人口/余额敞口、iGame服表/提单与同批版本、真实购买/结算、卡册及皮肤资源和交互继续待核。机检扩到组168的28AO，组外3735问题不冒作本次五个引用引入。

历史索引本轮未完成复验{len(history)}条，其中{len(missing)}条明确缺修复commit/继承证据：{', '.join(missing)}。这些是待研发/QA补证，不等于已复现全部历史BUG。

## 接管下一步

ed可从远端`{c['commit']}`接续。注册五个精确DK后把MR号和注册SHA交leader；两份齐全后按集成提交重导并核Display→Path→GUID/meta→图片→tableResInfo，再做受影响页实载与连续录屏。普通皮SBS新DK仍另等ed转交，本次未改DKLegendVideo的空值。

本单只交配置引用及WIP MR描述；活动整体、资源配套和GUI实机均未放行。返场纪念卡五项GUI验收仍在原manifest中保留未验，见[GUI待验交接](../数值配置_v1_1502/纪念卡返场补充/GUI待验_交接说明.md)。
'''
(O/'README.md').write_text(readme,encoding='utf-8')
receipt={**c,'final_checked_at':datetime.datetime.now().astimezone().isoformat(),'push_executed':True,'remote_readback':remote,'MR':{'iid':5230,'url':m['web_url'],'state':m['state'],'draft':True,'dependency_description_readback_equal':True},'verification':{'official_export_exit':0,'decoded_DK_fields':5,'old_cells_preserved':True,'schema_or_code_changed':False,'new_compile_required':False,'new_keys_registered_in_base':False},'review_counts':counts,'review_parts':part_counts,'review_verify_exit':verify.returncode,'review_complete_not_release_pass':True,'historical_unverified_rows':len(history),'historical_missing_commit_rows':missing,'DK_runtime_accepted':False,'GUI_accepted':False,'whole_activity_release_approved':False,'paired_resource_MR':'Claude linkang-ed，编号待leader转交'}
(O/'最终交付核对回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')

# Update the unique entry and module ledgers. Preserve old receipts as historical facts.
marker='<!-- slot-art-dk-current -->';end='<!-- /slot-art-dk-current -->'
body=f'''## 定稿图标与背景：当前远端基座

- 当前远端基座`{c['commit']}`，分支`{c['branch']}`；[WIP !5230]({m['web_url']})→dev_festival，已逐SHA核推送，未合/未部署。包含此前四列`f005f073`；旧“仅本地未推”的记录是当时状态。
- Item3791001～4只改`DK_Icon`，103791只改`ActvImg`；MiniIcon/Prefab/品质底板/入口图标未动。五键与真实列号、导表exit0/bytes反查、审查及证据见[唯一入口](图标背景DK_2120/README.md)。
- **强依赖ed界面资源MR配套合入及同批导表/打包/实载**；基座当前五DK缺注册/图片，MR描述已明确，不得单独发布。本次client/server整树无差量，不重复编译。438条标准独审已完整：{counts.get('通过',0)}通过/{counts.get('不通过',0)}未核或不通过/{counts.get('不适用',0)}不适用，verify✅仅表示完整；原基座整合冲突、GUI/录屏未放行。

'''
for path in [R/'README.md',R/'数值配置_v1_1502'/'README.md',R/'数值配置_v1_1502'/'决策记录_按模块.md',R/'数值配置_v1_1502'/'换皮清单.md']:
 text=path.read_text(encoding='utf-8');text=re.sub(re.escape(marker)+r'.*?'+re.escape(end)+r'\s*','',text,flags=re.S)
 text=text.replace('## v5界面配置列：基座本地追加（21:05单）','## 21:05字段契约历史记录（当时仅本地，现已随新基座推送）')
 text=text.replace('- 当前本地基座增量：','- 21:05提交时的本地增量：')
 # Only revise the historical generated card, never its immutable JSON evidence.
 text=text.replace('**未推送/未合并**，!5230远端仍是之前基座，不能把本地新SHA说成已在远端。','当时未推送/未合并；现已随上方b774acaed823推送到!5230，原始回执保留当时状态。')
 b=body if path.parent==R else body.replace('(图标背景DK_2120/','(../图标背景DK_2120/')
 i=text.index('\n')+1;path.write_text(text[:i]+'\n'+marker+'\n'+b+end+'\n'+text[i:],encoding='utf-8')
ui=R/'UI配置列_2105'/'README.md';text=ui.read_text(encoding='utf-8');note='<!-- superseded-push-status -->'
if note not in text:
 i=text.index('\n')+1;text=text[:i]+f'\n{note}\n后续基座`{c["commit"]}`已推送并包含本目录的f005f073字段提交；下文“未推送”及原始JSON均指21:05交付当时状态。当前依赖/审查以[定稿DK交付入口](../图标背景DK_2120/README.md)为准，资源/GUI仍未放行。\n'+text[i:];ui.write_text(text,encoding='utf-8')
print(json.dumps({'commit':c['commit'],'remote_verified':True,'review_counts':counts,'verify':'✅ 台账完整','resource_runtime_accepted':False,'MR':m['web_url']},ensure_ascii=False))

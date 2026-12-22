"""Register the three-art correction, empty-slot contract and scoped evidence."""
from pathlib import Path
import collections,csv,datetime,hashlib,io,json,re,subprocess,sys
R=Path(__file__).resolve().parents[1];O=R/'SymbolDKs_三图回落更正_2128';V=O/'配置审查';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
c=json.loads((O/'本地追加提交.json').read_text(encoding='utf-8'));a=json.loads((O/'单格更正逐格核对.json').read_text(encoding='utf-8'));e=json.loads((O/'官方导表与真实bytes空位反查.json').read_text(encoding='utf-8'));push=json.loads((O/'推送逐SHA核对.json').read_text(encoding='utf-8'));m=json.loads((O/'MR描述更新回读.json').read_text(encoding='utf-8'));probe=json.loads((O/'官方转换器空位实测.json').read_text(encoding='utf-8'))
def git(*cmd):return subprocess.check_output(['git','-C',str(W),*cmd])
assert git('rev-parse','HEAD').decode().strip()==c['commit'] and not git('status','--porcelain').strip()
assert git('rev-parse','HEAD^{tree}').decode().strip()==c['tree']
remote=git('ls-remote','origin','refs/heads/'+c['branch']).decode().strip();assert remote==push['remote_readback']==c['commit']+'\trefs/heads/'+c['branch']
assert m['sha']==c['commit'] and m['state']=='opened' and (m.get('work_in_progress') or m.get('draft'))
assert '8个DK' in m['description'] and a['after_value'] in m['description']
assert all(k not in m['description'] for k in e['removed_three_resource_keys'])
assert e['ExportTable_exit']==0 and e['decoded_SymbolDKs']==a['after_array']==probe['converter_result'] and e['count']==6
for folder,h in c['code_and_resource_trees_identical_to_parent'].items():assert git('rev-parse',c['commit']+':'+folder).decode().strip()==h
assert git('diff-tree','--no-commit-id','--name-only','-r',c['commit']).decode().strip()==a['path']
current=list(csv.reader(io.StringIO(git('show',c['commit']+':'+a['path']).decode('utf-8-sig')),delimiter='\t'));parent=list(csv.reader(io.StringIO(git('show',c['parent']+':'+a['path']).decode('utf-8-sig')),delimiter='\t'))
expected=[r.copy() for r in parent];expected[6][15]=a['after_value'];assert current==expected
verify=subprocess.run([sys.executable,'-X','utf8',r'C:/Users/linkang/.claude/skills/x3-config-review/scripts/verify_ledger.py',str(V)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
text=verify.stdout.decode('utf-8',errors='replace');(V/'verify_ledger_最终.log').write_text(text,encoding='utf-8');assert verify.returncode==0 and '✅ 台账完整' in text,text[:1000]
rows=[];parts={}
for p in sorted(V.glob('ledger_part*.csv')):
 rr=list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')));parts[p.stem]=dict(collections.Counter(r['结论'] for r in rr));rows+=rr
assert len(rows)==439 and len({r['条目ID'] for r in rows})==439
counts=dict(collections.Counter(r['结论'] for r in rows));failed=[r for r in rows if r['结论']=='不通过'];history=[r for r in failed if r['来源']=='bug-index'];missing=[r['条目ID'] for r in history if 'commit' in r['证据'] or '修复提交' in r['证据']]
old=json.loads((R/'UI配置列_2105/主会话复核证据.json').read_text(encoding='utf-8'));same={}
for path,data in old['source_slices'].items():
 b=git('show',c['commit']+':'+path);assert hashlib.sha256(b).hexdigest()==data['sha256'];same[path]=data['sha256']
kept=[k for k in a['after_array'] if k]
reg=subprocess.run(['git','-C',str(W),'grep','-n','-F',*[v for k in kept for v in ['-e',k.removeprefix('DK_')]],c['commit'],'--','client/Assets/Editor/Config/DisplayKey','client/Assets/Res/Config/DisplayKey'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT);assert reg.returncode==1 and not reg.stdout.strip()
ui=subprocess.run(['git','-C',str(W),'grep','-n','-F','SymbolDKs',c['commit'],'--','client/Assets/Scripts/UI'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT);assert ui.returncode==1 and not ui.stdout.strip()
proof={'commit':c['commit'],'tree':c['tree'],'parent':c['parent'],'only_one_cell_changed':True,'actual_exported_array':e['decoded_SymbolDKs'],'array_count':6,'empty_positions_one_based':[2,3,5],'code_schema_and_resources_unchanged':c['code_and_resource_trees_identical_to_parent'],'same_business_source_sha256':same,'actual_schema_hashes':e['unchanged_schema_sha256'],'existing_system_icon_fallbacks':a['fallback_items'],'new_dedicated_resource_key_count':3,'all_current_resource_dependencies':8,'remaining_three_DK_register_grep_exit':reg.returncode,'UI_SymbolDKs_consumer_grep_exit':ui.returncode,'parent_compile_evidence_only_not_fresh_compile':c['verification']['parent_compile_receipt'],'failed_ledger_rows_verbatim':failed,'review_policy':'原样业务源码/数值遗留以同blob复核；本次实核单格更正与正式bytes空位，三张系统专属图取消，UI回落实现与资源实载仍未验，不把未核当已复现。'}
(O/'主会话差量复核证据.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
ids=[3791003,19003,11004,3791002,52003,3791001];names=['星璃兑换币宝箱','传奇技能书','1小时通用加速','星璃纪念勋章','万能传奇信物','星璃老虎机币'];fallback={int(x['ID']):x for x in a['fallback_items']}
table='\n'.join('|'+str(i+1)+' / '+str(i)+'|'+name+'（'+str(ident)+'）|'+(a['after_array'][i] or '空串 → '+fallback[ident]['DK_Icon'])+'|' for i,(ident,name) in enumerate(zip(ids,names)))
readme=f'''# 星璃转轮：三张专属图＋系统道具空位回落（当前方案）

leader/ed关心：空元素能不能保留、哪三项空、按哪个SHA和读取约定接。

用户更正“系统内已有的道具不用改”。**本方案替代此前六张全专属图的显示方案**：只保留第1/4/6位新道具专属转轮图，第2/3/5位为空串。仅改103791.SymbolDKs一个数据格；未改已有系统道具、任何Item图标/背景、schema、生成类、数值或文案。

当前远端基座`{c['commit']}`（父`{c['parent']}`），分支`{c['branch']}`，已用git ls-remote逐SHA核对相同；WT clean。[WIP MR !5230]({m['web_url']})→dev_festival，描述旧六图段已替换并GET回读一致，仍opened/WIP，未合并/未部署。

## 当前六位值与回落图标

|符号序号 / 数组下标|SymbolItems实际道具|SymbolDKs或空值回落|
|---|---|---|
{table}

TSV只需连续逗号保留空位，不填减号或字面双引号：

```text
{a['after_value']}
```

## 官方规则与实际bytes证据

- [官方转换器实测](官方转换器空位实测.json)：从官方ExportTable入口初始化后调用FieldTypes.List(Str)，split与Str.strip保留六项和三个空串；资源登记register_depend_res跳过空串，只登记三张专属图。protobuf序列化往返也保留六项。
- [本轮全量官方导表](官方导表与真实bytes空位反查.json) **exit0**，源为本人WT TSV。反解实际ActvSlotMachine.bytes，Count=6、第2/3/5位为空串、tag16不变。生成tableResInfo包含保留的三键，取消的skillbook/speedup/herotoken三专属键已不在本轮依赖中。
- 生成类case130对每个ReadString无条件Add，最后ToArray，源码未过滤空字符串；这是对已编译源码的静态核对，不能当Unity实机结果。
- 三个系统回落图标均已命中原有Display_Item与Path_Item注册，见[注册命中证据](三个系统回落图标_注册命中.log)；没有为它们新建或替换图标，静态登记不替代实机回落验证。
- ActvSlotMachine/Reward/ConstCfg三个proto与父版本逐字节相同，client/server整树也完全相同。故本次未重新GenCSharp、编译或跑44单测；[父版本编译/测试回执](../转轮图案SymbolDKs_2128/最终交付核对回执.json)证明相同代码双端0错/44通过，不能冒称本次新跑。只有这一格TSV需新提交。

## 给ed的读取契约（已报leader转交，界面回落未验）

1. 按SymbolItems的原下标读取SymbolDKs，六位不压缩；位置2/3/5对应数组下标1/2/4。
2. 数组缺项或该值null/empty时，回落**同一下标**的Item(SymbolItems[i]).DKIcon；禁止Where/RemoveAll过滤空元素，避免勋章和老虎机币图错位。
3. 主转轮、结果、规则页都用相同选择逻辑。实际界面尚未消费SymbolDKs，需ed在其界面MR接入并实载验证；尚未取得ed回执或录屏，不写“双方已验”。

这次“系统已有道具不用改”的适用范围只有19003/11004/52003的专属转轮图；不扩大成回退3791001～4的新道具图标或103791背景。上一版三张系统专属转轮资源不再需要本配置引用，不在本任务里删除ed的资产。

## 配套、独审与未决

资源需求从11降为**8个DK**：此前四道具图标＋活动背景5个，本次宝箱/勋章/老虎机币专属转轮图3个。三张非空转轮图在基座Display/Path仍缺注册；资源与实际读取归Claude linkang-ed。两份MR须配套合入，按集成版本统一导表、资源依赖生成、打包与实载。配套MR号/注册SHA待leader转交；未单独发配置。

标准独审3AO、439条/4片（新增“空位保序与回落”规则已入must-check真源）：{counts.get('通过',0)}通过／{counts.get('不通过',0)}不通过或未核／{counts.get('不适用',0)}不适用，verify **✅台账完整**。[台账](配置审查/)与[主会话差量复核](主会话差量复核证据.json)按tree`{c['tree']}`；完整不等于整体活动通过。

去重后本次显示接续仍是“八DK落库＋UI按位空值回落”，与本格数据是否正确分开。原基座Type505/协议tag81撞号（14处整合冲突的一部分）、勋章获取跳兑换店、子活动ContentID遍历未用绑定、兑换Sort、ShowReq、完整价值/人口库存敞口、iGame排期服表和真实支付/结算等仍未放行。历史索引未完成复验{len(history)}条，其中{len(missing)}条明确缺修复commit/继承证据：{', '.join(missing)}；缺证不等于旧BUG都复现。

新截图/主转轮回落/连续录屏仍未验。旧返场纪念卡五项GUI记录也保持未验，见[待验交接](../数值配置_v1_1502/纪念卡返场补充/GUI待验_交接说明.md)。本任务没有complete或重置这些GUI记录。

接续：ed从远端`{c['commit']}`取配置，按上述6位/3空契约读取；资源齐全后在集成提交验证三个专属图与三个系统回落图都在正确位置，并保留连续录屏与源码指纹。
'''
(O/'README.md').write_text(readme,encoding='utf-8')
receipt={**c,'final_checked_at':datetime.datetime.now().astimezone().isoformat(),'push_executed':True,'remote_readback':remote,'MR':{'iid':5230,'url':m['web_url'],'state':m['state'],'draft':True,'dependency_description_readback_equal':True},'actual_SymbolDKs':e['decoded_SymbolDKs'],'empty_positions_one_based':[2,3,5],'resource_dependency_count':8,'review_counts':counts,'review_parts':parts,'review_verify_exit':verify.returncode,'review_complete_not_release_pass':True,'UI_contract_reported_to_leader':True,'ed_ack_received':False,'UI_fallback_accepted':False,'resource_runtime_accepted':False,'GUI_accepted':False,'whole_activity_release_approved':False}
(O/'最终交付核对回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')

start='<!-- slot-symbol-empty-current -->';end='<!-- /slot-symbol-empty-current -->'
body=f'''## 当前转轮方案：三张专属图＋三个系统空位回落

- 最新远端`{c['commit']}`（父74e274cc5f61），同分支`{c['branch']}`，[WIP !5230]({m['web_url']})→dev_festival；远端SHA核验一致，未合/未部署。
- 用户定“系统已有道具不用改”：SymbolDKs仍6位，仅1/4/6为专属图，2/3/5为空串；连续逗号表示空位，官方导表exit0/实际bytes Count6及三空位已核。只改一个数据格，schema/C#/既有系统图标不变，本次不重编未变代码。
- ed按原下标读取，null/empty回落对应Item.DKIcon，不能过滤空项；需求从11减到8个配套DK。最新映射/原串/读取契约/证据见[唯一入口](SymbolDKs_三图回落更正_2128/README.md)。439条独审{counts.get('通过',0)}通过/{counts.get('不通过',0)}未核或不通过/{counts.get('不适用',0)}不适用，verify✅仅表示完整；资源/GUI仍未验。

'''
for path in [R/'README.md',R/'数值配置_v1_1502'/'README.md',R/'数值配置_v1_1502'/'决策记录_按模块.md',R/'数值配置_v1_1502'/'换皮清单.md']:
 text=path.read_text(encoding='utf-8');text=re.sub(re.escape(start)+r'.*?'+re.escape(end)+r'\s*','',text,flags=re.S)
 text=text.replace('## 转轮图案：当前远端基座与字段接管','## 21:28首次加列历史（六专属图已由上方三图回落方案替代）').replace('- 当前远端`74e274cc5f61acee9473a0a96d2b6db87765d40e`','- 首次加列时远端`74e274cc5f61acee9473a0a96d2b6db87765d40e`')
 b=body if path.parent==R else body.replace('(SymbolDKs_三图回落更正_2128/','(../SymbolDKs_三图回落更正_2128/')
 i=text.index('\n')+1;path.write_text(text[:i]+'\n'+start+'\n'+b+end+'\n'+text[i:],encoding='utf-8')
for path in [R/'转轮图案SymbolDKs_2128'/'README.md',R/'图标背景DK_2120'/'README.md',R/'UI配置列_2105'/'README.md']:
 text=path.read_text(encoding='utf-8');marker='<!-- superseded-by-three-art-fallback -->'
 if marker not in text:
  i=text.index('\n')+1;note=f'\n{marker}\n**当前方案已更正：SymbolDKs第2/3/5位为空串，只有1/4/6三张专属图；总配套DK为8个。** 最新远端`{c["commit"]}`，[当前读取契约/证据](../SymbolDKs_三图回落更正_2128/README.md)。下方旧“六专属图/11依赖”属于已替代的显示方案，仅保留当时加列/编译等历史证据，勿据此继续制作三张系统道具专属图；资源/GUI仍未放行。\n';path.write_text(text[:i]+note+text[i:],encoding='utf-8')
print(json.dumps({'commit':c['commit'],'remote_verified':True,'review_counts':counts,'verify':'✅ 台账完整','empty_positions':[2,3,5],'resource_dependencies':8,'GUI_accepted':False},ensure_ascii=False))

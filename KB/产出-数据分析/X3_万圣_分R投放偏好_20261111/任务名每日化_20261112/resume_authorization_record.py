"""16:00授权更正：只更新KB和Codex经验，不修改产品仓或远端。"""
from pathlib import Path
import json

BASE=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_分R投放偏好_20261111')
HERE=BASE/'任务名每日化_20261112'
ROOT=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\功能总览_20261111')
proof=json.loads((HERE/'1600授权更正_远端复核.json').read_text(encoding='utf-8-sig'))
assert proof['mr_state']=='merged' and proof['source_in_df'] and proof['merge_commit_in_df']
notice="""> **16:00最新更正生效：用户明确“那个没问题，我让他推的”，62bd任务名及客户端可选命名格式为直接授权；15:50叫停单作废，不再等待一页文案定稿。** 最终源tip `5f36cc3595b8cf38c3d42f2c96b16068a76493d4` 已经!5466合入df `a757240a199037f2ad1a89150838725d840db41a`。源分支现已不存在，不重建/重复push。**本次需客户端代码与配置一起交付，Text单独热更不够；实机未核。** [最新交付入口](C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/任务名每日化_20261112/README.md)。下文相反状态仅为历史。

"""
p=HERE/'README.md'
old=p.read_text(encoding='utf-8')
start=old.find('# 仅每日任务名增加')
assert start>=0
old=old[start:]
old=old.replace('→ dev_festival，opened、非Draft；未合任何主线。','→ dev_festival，已merged，合并提交`a757240a199037f2ad1a89150838725d840db41a`。')
old=old.replace('PUSH-VERIFY、ls-remote、MR.sha三证一致，仅feature分支已推；dev_festival/dev/master/qa都不含本提交。新鲜机器证据`远端核实_最终.json`；当前技术mergeable/无冲突，不自动合入。','此前PUSH-VERIFY确认feature推送生效；本轮MR保存的source SHA与本地一致，远端df包含source及merge两个提交。源ref已不存在，无需重建/补推。当前机器证据`1600授权更正_远端复核.json`；旧`远端核实_最终.json`保留作14:39时点证据。')
old=old.replace('下一步仅由leader安排共享owner加载新提交及配置，补两页运行显示，再决定合入；不重启标题/描述方案。','源码已合入df；后续由发布owner按客户端代码＋配置一起交付，并另排两页新名称的运行显示。当前没有待推提交或冲突，不重启标题/描述候选方案。')
p.write_text(notice+old,encoding='utf-8')
for p in [BASE/'README.md',BASE/'MR与分支核对_20261112/README.md',ROOT/'交接_01a1ca6d_20261112.md']:
 p.write_text(notice+p.read_text(encoding='utf-8'),encoding='utf-8')
p=ROOT/'5466_待定稿_一页决策稿_20261112.md'
if p.exists():
 history="""> **历史材料：15:50派单已被16:00更正作废，本页不再请求用户定稿，也不作为撤出代码的依据。用户已明确授权62bd含客户端命名格式；以任务名交付入口为准。**

"""
 p.write_text(history+p.read_text(encoding='utf-8'),encoding='utf-8')
(BASE/'待用户定稿_20261112_叫停后/README.md').write_text('历史暂存：15:50叫停单已被16:00更正作废，用户明确授权62bd含客户端命名格式。本目录三套文案不再执行或请求定稿；不删除历史文件。最新交付入口：'+str(HERE/'README.md')+chr(10),encoding='utf-8')
p=HERE/'gui-evidence.json'
manifest=json.loads(p.read_text(encoding='utf-8'))
manifest['implementation_status']='authorized_and_merged_runtime_pending'
manifest['approval_status']='16:00用户明确62bd（含客户端格式）为直接授权；15:50叫停撤销，不再等待草稿定稿'
p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'5466_交接远端核实_20261112.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
p=Path(r'C:\ADHD_agent\CodexMemory\RECIPES.md')
lines=p.read_text(encoding='utf-8').splitlines(keepends=True)
hits=[i for i,line in enumerate(lines) if '**X3每日节日累充双高档**' in line]
assert len(hits)==1
i=hits[0]
line=lines[i].rstrip().replace('!5444提dev待合','!5444已合dev')
if 'TaskNameFormat' not in line:
 line+=' 11-12补充：!5466已合df(a757240，源5f36cc3)；仅每日列表行119/121/122/123用可选客户端TXT字段TaskNameFormat“每日{0}”包原GetTaskDesc，保留动态价格，勿全局改共享901/902；**需客户端代码+配置交付，Text单发旧客户端不显示前缀**。16:00用户明确此方案直接授权，15:50停单作废；导表/bytes/离线编译与双向审计已验，实机另验。当前入口=`'+str(HERE/'README.md')+'`（仅列表行名，不适用于既有AO标题纯Text改名）。'
lines[i]=line+chr(10)
p.write_text(''.join(lines),encoding='utf-8')
assert '16:00最新更正生效' in (HERE/'README.md').read_text(encoding='utf-8')
assert '已merged' in (HERE/'README.md').read_text(encoding='utf-8')
assert 'TaskNameFormat' in p.read_text(encoding='utf-8')
print(json.dumps({'KB_updated':True,'authorization':'user confirmed','source_tip':proof['source_tip'],'merged_df':proof['merge_commit_sha'],'new_push_needed':False,'runtime_tested':False},ensure_ascii=False))

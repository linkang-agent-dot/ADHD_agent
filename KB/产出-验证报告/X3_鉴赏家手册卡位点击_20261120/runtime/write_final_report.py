import json,hashlib,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).parent
CASE=ROOT.parent
sys.path.insert(0,str(CASE))
from mr_ops import request
SID='01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498'
receipt=json.loads((CASE/'delivery_receipt_v2.json').read_text(encoding='utf-8'))
states=[]
for r in receipt['receipts']:
    mr=request('GET',f"/projects/2859/merge_requests/{r['mr']}")
    diffs=request('GET',f"/projects/2859/merge_requests/{r['mr']}/diffs?per_page=100")
    assert mr['sha']==r['commit']
    assert mr['source_branch']==r['branch']
    assert mr['state']=='opened' and not mr.get('draft',mr.get('work_in_progress'))
    expected=2 if r['target']=='master' else 1
    assert len(diffs)==expected
    assert all(x['new_path'] in ('client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs') for x in diffs)
    (ROOT/f"mr-final-{r['target']}.json").write_text(json.dumps({'mr':mr,'diffs':diffs},ensure_ascii=False,indent=2),encoding='utf-8')
    states.append({'iid':mr['iid'],'state':mr['state'],'draft':False,'merge_status':mr.get('detailed_merge_status'),'has_conflicts':mr.get('has_conflicts'),'sha':mr['sha']})
receipt['final_mr_states']=states
receipt['video_sha256']=hashlib.sha256(Path(receipt['video']).read_bytes()).hexdigest()
(CASE/'delivery_receipt_v2.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
table='|目标|最终MR|分支|commit|\n|---|---|---|---|\n'
for r in receipt['receipts']:
    table+=f"|{r['target']}|[!{r['mr']}](https://git.tap4fun.com/x3/x3-project/-/merge_requests/{r['mr']})|`{r['branch']}`|`{r['commit']}`|\n"
body=f'''UUID：{SID}

**Unity运行验证通过，主仓现场已还原。最终修复已改为手册prefab预绑定；旧3行OnLoad方案作废。**

实测环境：Unity2022.3.61f1c1、C:/x3-project/client、local3080/QA32693、节日册1081002（AO106113），测试加载MVID93900a16-a8b0-4882-9c71-d849a79f0c8a；运行的C#为原逻辑，只有手册prefab带本次资源引用改动。

{table}

最终改动：`client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab:29624`在手册内覆写嵌套MiniGameCardItem.TriggerListener→同实例既有EventTriggerListener，17增；共享MiniGameCard.prefab不改。master !5944另删除旧`UICardBookHandbook.cs:111-113`3行，合计2文件17增3删；df !5941相对目标只有prefab17增，净C#变化0。

实机结论：普通首格/黑金首格均打开11232601详情；点现役第二章书签后打开11232701，切回普通页仍对应新章；再回第一章逐一点击九格，详情分别为11232601～11232609，9/9通过。九个卡位各有且仅有1个MiniGameCardItem.Start详情回调，含原Slot模板。操作为原生pointerDown→pointerUp→pointerClick，无手工调用详情回调。准备阶段直接用真实册号/章号UIData打开手册，因此未声称从HUD活动入口全链路已验。

测试角色这些藏品均未拥有（详情num=0）；已拥有卡状态、许愿提交/分享/频道选择本轮未测。没有支付、领奖、GM、改服务器时间或发送聊天。截图中的加号是原逻辑的未拥有状态，不伪造已拥有数据。

连续录屏：[{Path(receipt['video']).name}]({receipt['video']})，55.53秒，H264/yuv420p/2000×1740；源783帧/55.4秒≈14.1fps，成片CFR30。原片、步骤JSON、首/中/尾解码抽帧及普通/黑金/切章截图均在runtime/；ffmpeg完整解码exit0。约3.3s普通详情、8.3s黑金详情、12.9s新章节、16.6s切回、19.6～54.3s逐格9/9。右侧“检查中”是操作进行时标记，后续逐格有通过回执。

验证与还原：双支离线GameMainLogic全量编译0错误（306 warnings；master7723源、df7728源），Unity新鲜日志0个C#编译错误；GUI inspect/finish/complete均通过。两分支PUSH-VERIFY均✅远端等于本地、工作区干净，补ls-remote回读一致、未推提交数0。主仓C#与prefab逐字节原像一致，HEAD/暂存条目/完整status均与开工基线一致；GameBoot内存gameServerID还原3010，场景dirty=False，Play=False、compiling=False。录屏回调已停，共享Unity归属交回原持有者user(linkang)，同归属JSON附还原回执。本地服进程未动。

重要纠正：旧master !5940已在本轮实测期间被他人合入，其3行修复不完整；本轮未自行合任何MR。当前需处理后续master !5944（zhangli）与更新后的df !5941（leader）。两者已去Draft交审，当前未合、未发DLC；生效=服务器不动×客户端发DLC（含手册资源AB与热更代码回退）。B续册只吸收最终prefab引用，撤掉旧OnLoad3行，禁止整文件覆盖。

证据：`delivery_receipt_v2.json`为最新机器回执；`runtime/coverage.json`为9格详情数据；`runtime/v2-all-nine-listeners.json`为每格1回调；`runtime/restore-receipt.json`与`runtime/final-editor-handoff.json`为还原。初版delivery_receipt.json、旧3行MR描述及初次绑定静态检查仅历史，不得用来宣称当前修复。
'''
report=Path(f'C:/ADHD_agent/CodexDispatch/reports/{SID}.md')
if not (CASE/'initial-report-history.md').exists():(CASE/'initial-report-history.md').write_bytes(report.read_bytes())
report.write_text(body,encoding='utf-8')
if not (CASE/'README-initial-history.md').exists():(CASE/'README-initial-history.md').write_bytes((CASE/'README.md').read_bytes())
readme='# 鉴赏家手册卡位点击：最终修复与接管\n\n'+body+'''
## 接管决策

- 根因：模板资源里的TriggerListener序列化字段为0。资源实例可以先跑Start；手册首格复用原模板，之后在OnLoad补字段只能补救后来的8个克隆，无法补回首格已跳过的注册。
- 最终选择：只在手册自身的嵌套实例做序列化override，并用本地stripped引用接本实例监听器；不改共享卡片资源，不复制/手动重跑Start，不在Refresh重复注册，不重写详情业务。
- 骨/皮：骨=手册Slot模板→卡片组件→监听→原详情；皮=册/章/两页签美术。本次只补骨中的引用，切章数据仍由原组件更新。换皮时先核资源字段，再核模板自身和克隆回调数及实际点击。

## 最终/历史目录

- FINAL：本README、delivery_receipt_v2.json、gui-evidence.json、build-v2-combined.log、runtime/coverage.json、runtime/smoke-results.json、runtime/mr-final-*.json、runtime/restore-receipt.json、runtime/final-editor-handoff.json、runtime/鉴赏家手册_卡位点击验证.mp4与_steps.json。
- 原生过程：runtime/frames-prefab-v4/共783帧，handbook-raw.mp4及*-prefab-v4.png；不删除。frames-first/frames-complete-pointer/frames-prefab-v3为旧方案或测试驱动排查过程，不能作最终通过证据。
- 历史：README-initial-history.md、initial-report-history.md、初版delivery_receipt.json、旧mr-master/df描述、before/after静态检查；原根write_report.py/finalize_evidence.py/mr_ops.py仅初版流程，**不要重跑覆盖当前入口或重建旧3行MR**。
- 后续工具：runtime/fix_prefab.py只适用尚未打该override的自有WT；runtime/mr_v2.py管理当前两MR；runtime/smoke.py驱动真实UI点击，但每轮须换新帧目录；runtime/restore_v2.py只还原该轮精确备份，有后续编辑则拒绝覆盖。不要跨轮用旧原像。

## 复验边界

本轮仅交互绑定与真实详情流程，未改变或验收数值、领奖/交易/聊天、全部54张卡的逐张行为，未发布DLC。后续上线核DLC包含当前对应commit及手册AB，再由线上包复验。开发分支均走MR，不直推主线。
'''
(CASE/'README.md').write_text(readme,encoding='utf-8')
print(json.dumps({'report':str(report),'mrs':states,'video':receipt['video']},ensure_ascii=False))

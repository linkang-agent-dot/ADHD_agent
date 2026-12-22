from pathlib import Path
import sys,json,subprocess,datetime
O=Path(__file__).parent;W=Path(r'D:/X3Worktrees/bf-flashsale-p2-20261103')
sys.path.insert(0,r'E:/X3Worktree_BFAlbum_20261102')
import gitlab_ops as api
branch='feature/bf-flashsale-p2-stage-df11-20261103'
sha=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode().strip()
remote=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/heads/'+branch]).decode().split()[0]
assert sha==remote and not subprocess.check_output(['git','-C',str(W),'log','origin/'+branch+'..'+branch,'--oneline']).strip()
v=json.loads((O/'commit_verify.json').read_text(encoding='utf-8'))
assert v['commit']==sha and v['prepush_exit_code']==0 and v['committed_sources_match_export']
current=api.req('GET','/merge_requests/4996')
assert current['state']=='opened' and current['work_in_progress'] and current['source_branch']==branch and current['target_branch']=='dev_festival_11'
description=current['description'];a=description.index('两期累计');b=description.index('新增9 Pack',a)
stage='''两期累计门槛按用户11-03决定改为 **2/5/10份**，共用黑五专用Reward8212201/2/3：蓝鉴赏箱230012×1、紫鉴赏箱230013×1、**万能传奇信物52003×1**。第三档门槛保持10，原橙箱不再作为阶段奖；首期/二期都生效，通用Reward302/2022/100内容不改，$4.99罗盘保持12。

信物数量：A按用户指定1000钻/个，原橙箱最低1000钻÷1000=1个；B按货架众数约$2/个、500钻/$，1000钻=$2，得1个。两口径在该汇率下等价，建议1，不为价格尾数翻倍投放。当前同玩法$49.99/25个约$1.9996/个是含钻石/VIP赠品的混合包旁证，不是剥离赠品后的净单品售价；不据此裁定全项目面值。蓝/紫最低有条件售价40/200钻加信物成交锚1000，合计1240钻；普通蓝紫售价80/400加同锚1000合计1480钻。两种总额均非开箱EV、无限兑换或回收价。

代码只读核查：导表要求正数、严格递增、等长且≤31档，2<5<10合法。服务器本期货架到账计数在PriceType现金过滤前，钻石档也计1份；UI读配置门槛，未发现写死3/6。每场九档、每档限1不变，10份至少跨两场；只买两天六场钻石档最多6份，能达2/5不能达10。计数与领取状态按活动实例持久化的源实现已核，但未运行验证。

'''
description=description[:a]+stage+description[b:]
start=description.index('验证：');end=description.index('保持WIP',start)
e=json.loads((O/'export_result.json').read_text(encoding='utf-8'))
description=description[:start]+f'''验证（当前修订，源commit {sha}）：
- 本轮仅追加两TSV/五行改动：8210/8212门槛及说明，16134025/26说明，16134027道具与说明；蓝紫数量、第三档数量1、全部九包及白名单不变。实际源fingerprint见修订目录apply_plan.json/static_verify.json。
- 自有WT D:/X3Worktrees/bf-flashsale-p2-20261103，在gdconfig/Tools/table_exporter运行 C:/Python314/python.exe -X utf8 ExportTable.py，exit{e['exit_code']}、{len(e['errors'])}错误；{e['warning_count']}警告=342未用proto import+1稀疏WT会所素材检查跳过，后者没有验会所资源。六源SHA与当前提交blob相同；本轮导出bytes反查通过，旧版导表不冒充新验证。
- 官方converter原函数核2/5/10合法，并拒绝重复/零门槛；pre-push dry-run通过。独立task-checker本轮意见及新鲜导表/源码证据见修订目录。
- 未触发Jenkins。运行录屏按用户指令暂停（运行版本阻塞#16）；本MR不声称GUI或运行验收通过。

证据唯一入口：C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/第2包未验项_20261103/3733配置草案/二期与黑五专属阶段奖_20261103/README.md
本轮新鲜证据：修订_门槛2510与传奇信物_20261103/README.md；完整对照：二期货架与黑五阶段奖_对照.md。

'''+description[end:]
payload={'title':'WIP: X3NEW-3733 二期抢购换投放与黑五2/5/10阶段奖','description':description}
(O/'MR_update_payload.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
api.req('PUT','/merge_requests/4996',payload)
d=api.req('GET','/merge_requests/4996')
assert d['state']=='opened' and d['work_in_progress'] and d['sha']==sha and d['target_branch']=='dev_festival_11' and d['merged_at'] is None
assert '第三档门槛保持10' in d['description'] and '2/5/10份' in d['description']
(O/'MR_readback.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
r={'at':datetime.datetime.now().astimezone().isoformat(),'commit':sha,'remote_sha':remote,'push_verified':True,'unpushed_commits':0,'MR':api.summary(d),'merged':False,'thresholds':[2,5,10],'stage_items':[230012,230013,52003],'stage_counts':[1,1,1],'third_threshold_kept':10,'runtime_tested':False}
(O/'delivery_receipt.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(r,ensure_ascii=False,indent=2))

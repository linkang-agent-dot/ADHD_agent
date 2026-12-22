"""Make the latest full-base ownership correction the case's cold-start entry."""
from pathlib import Path
import json,subprocess,hashlib,datetime
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=R/'完整基座MR_2039更正';m=json.loads((O/'MR实际回读.json').read_text(encoding='utf-8'));s=json.loads((O/'本地完整基座提交.json').read_text(encoding='utf-8'));conf=json.loads((O/'冲突文件清单.json').read_text(encoding='utf-8'));W=Path(s['wt'])
assert m['iid']==5230 and m['sha']==s['commit'] and m['work_in_progress'] and m['state']=='opened'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args]).decode().strip()
assert git('rev-parse','HEAD')==s['commit'] and not git('status','--porcelain') and git('branch','--show-current')==s['branch']
for p,h in s['source_hashes'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==h
assert git('ls-remote','origin','refs/heads/'+s['branch'])==s['commit']+'\trefs/heads/'+s['branch']
block=f'''## 当前实现基点：完整基座 WIP !5230（最新分工更正）

用户关心：ed从哪里接、有没有重复源码、哪些改动必须先协调。

- [基座MR !5230]({m['web_url']})：`{s['branch']}` → `dev_festival`，已推送逐SHA确认，WIP未合；冻结SHA `{s['commit']}`，原WT `{s['wt']}` 已clean。ed从该SHA建UI分支，初期以基座分支为目标。
- 此提交完整保留179个展开文件（client123/server19/gdconfig37），与0aec冻结同179路径逐blob相同，本轮没有改源码/配置。按用户要求引用已有导表exit0、双端0错、44/44测试回执，未重跑，也不声称最新目标组合已验证。
- **当前14处真实冲突，不能直接合入或部署。** 旧504/505需与正式507/508同步，协议tag81被占；MESSAGE_VERSION同为2654而内容不同，必须统一协议/版本。代码/协议/DK整合由leader指定单一owner；本窗口推后未擅改代码。
- 数值TSV继续由本窗口负责，可按用户授权在基座分支追加；`.cs`/Prefab/协议/Layout改动先报leader协调。UI、Layout/Builder/Prefab、大奖记录及UI文案由ed接续。
- 下文“独立配置先合”的旧分工已被本条替代。!5229与!4876仍保留参考，不能与新基座未经整合重复合入。BP/累充两案仍是基于1fd081的待选草案，未写入此基座；用户选案后按业务键脚本重放，不用TSV cherry-pick。

详细[当前基座接管]({{entry}})、[冻结与发布边界]({{desc}})；其余数值讨论保留，不能把旧编号/协议或旧回执当最新目标集成放行。
'''
def prepend(path,body):
 old=path.read_text(encoding='utf-8');begin='<!-- slot-full-base-current -->';end='<!-- /slot-full-base-current -->'
 if begin in old:
  a=old.index(begin);b=old.index(end,a)+len(end);old=old[:a]+old[b:]
 parts=old.splitlines(keepends=True);path.write_text(parts[0]+'\n'+begin+'\n'+body+'\n'+end+'\n\n'+''.join(parts[1:]).lstrip(),encoding='utf-8')
for p,prefix in [(R/'README.md','完整基座MR_2039更正/'),(E/'README.md','../完整基座MR_2039更正/'),(E/'决策记录_按模块.md','../完整基座MR_2039更正/'),(E/'换皮清单.md','../完整基座MR_2039更正/'),(R/'外部供币_BP与累充_2039/README.md','../完整基座MR_2039更正/')]:prepend(p,block.format(entry=prefix+'README.md',desc=prefix+'MR说明.md'))
readme='# 星璃老虎机完整基座：给ed与leader的接手入口\n\n'+block.format(entry='README.md',desc='MR说明.md')+'''
## 必须保留的边界

这是源文件冻结基点，可以fork；不是可直接合入的最新dev_festival整合结果。没有部署、共享Unity写入、3080/beta操作、jolt/Jenkins、实机或录屏。本轮导表/编译/单测复用源SHA一致的已有回执，正常commit/push hooks已运行。

!5230的14处冲突不是自动选一边能安全解决：保留目标并行功能，统一新空协议tag和507/508后再导表、编译与运行。未经协调不要两个窗口同时改同一批源码。若要由本窗口处理代码冲突，先由leader登记文件归属。

## 产物目录

|产物|用途/状态|
|---|---|
|MR说明.md、MR实际回读.json|当前WIP MR与完整分工/发布边界；服务端含主程序集，客户端仅范围静态DLC分类；旧包阻断未核|
|提交前源文件与验证回执.json、本地完整基座提交.json|179源文件新鲜SHA、冻结blob一致与旧导表/双端/44测试回执复用；源码本轮改动0|
|推送逐SHA核对.json、push.log|远端SHA等于本地、无未推提交；不是仅凭命令exit判成功|
|冲突文件清单.json、local_conflict_check.log|14文件真实冲突；未在WT进行merge或选边|
|DLC静态边界.log|仅父b776→f285范围静态分类，不代表实际上一整包基线发布放行|
|MR描述回读核对.json|API只去掉末尾LF，正文一致；没有重复创建第二个MR|
|独立基座发布核对.json|只读验收结果；尚未落盘则在途，不能假称通过|
|最终基座交付核对.json|当前源/分支/远端/MR/文档的收口证据；不代替产品运行验收|

历史数值/配置拆分/BP两案目录均保留，不删除或整包覆盖。旧混合ZIP不是环境安装器；需要真实整合时重新对最新目标逐字段/源码差量审计。
'''
(O/'README.md').write_text(readme,encoding='utf-8')
(O/'决策记录_按模块.md').write_text('''# 完整基座：按模块决策

目标：让ed从唯一源码起点接续UI，避免重复重放同一批代码。

- **源码基点**：遵从用户最新更正，把旧WT全部冻结内容提交，而不是再从dev_festival复制代码。179展开文件与既有冻结快照一致，因此能够复用原回执；这也保留了旧编号/协议冲突，明确WIP不放行。
- **验证**：用户要求不重跑已有导表/双端编译/44测试，本轮重新核源与日志SHA、暂存blob、远端SHA和MR。旧快照与最新target组合不是同一事，不混报。
- **并行分工**：ed从固定SHA fork，改UI；数值后续只追加TSV。共享代码/协议/DK的14处冲突先报leader指定owner，避免第二次平行重放。Text仍分配置key与UI key，先核基座已有内容，不整体重复移植旧排除清单。
- **BP/累充**：两方案尚待业务选择，保留原1fd081来源与各自导表/9/10证据。选择后重放到最终基座，不同时叠A/B，不把未来方案标成f285已经包含。
- **发布**：当前源可取用，不可直接合入。保留目标并行功能、正式507/508、空tag与兼容版号后再验证；不使用批量ours/theirs或force push。生产、共享环境、真实部署均未授权执行。
''',encoding='utf-8')
(O/'换皮清单.md').write_text('''# 完整基座换皮/整合清单

骨架：P2老虎机216结果、每日/阶段/兑换/排行榜、3740券、回执/退款保护、共享规则测试及现有UI。以f285完整基座为代码起点，不再重复移植同批cs/prefab。

必须替换/对齐：旧主504/每日505→正式507/508；活动/礼包协议新空tag及官方生成物、MESSAGE_VERSION/MD5；DK并集及目标DeliveryModule/PostProcessData并行内容。由单一代码owner处理，不在未协调的窗口改。

配置变体：A保留2500/4000门槛、供币减20%补钻；B保留给币、3800/5300门槛，两者互斥。BP新103794/累充103795及同秒关期映射等尚未进入基座，按用户选择与最新整合前提重放。已修获取路线965207等可从!5229对照，不能把旧基座字段当最新数值结论。

验证：当前归档179路径与原冻结等价；未来只要代码/协议/表内容改变就记录新的输入与适用验证，不能永远引用f285旧回执。UI要连续真实录屏；当前没有共享环境或产品运行完成态。
''',encoding='utf-8')
print('FULL_BASE_HANDOFF_ARCHIVED',m['iid'],s['commit'],len(conf['conflicted_files']))

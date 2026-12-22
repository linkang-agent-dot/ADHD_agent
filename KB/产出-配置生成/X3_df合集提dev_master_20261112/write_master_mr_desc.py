import json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
INV=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
V=json.loads((HERE/'master_final_verification.json').read_text(encoding='utf-8'))
WT=r'D:\x3p-wt-bf-df-sync-master-20261112'
net=subprocess.check_output(['git','-C',WT,'diff','--name-only',V['target'],V['tip']]).decode().splitlines()
parts=['将df已合、master尚缺的黑五功能集中同步，保留master现有修复；本MR待用户或zhangli合并，不自动合并/部署。',
'','## 源MR与范围',
'','| df源MR | 内容 | df合并提交 |','|---|---|---|']
for m in INV['mrs']:
    parts.append(f"| !{m['iid']} | {m['title']} | `{m['merge_commit_sha'][:12]}` |")
parts += ['', '!5194与!5327共用同一合并提交，实际只搬一次。按17:12补充，!5479接在!5478后带入；源范围固定截至!5479 `f5fbe3c97a9`，共11个源MR、10个独立合并提交。',
'','## 搬运与目标保护',
'','- TSV用官方x3_row_sync_branch逐业务键搬行，先做同基线检查；无cherry-pick、无批量选边。',
'- !5466目标已有Item180200/Reward67130~67132，本次不重复增加奖励。复用任务表原空占位列TaskNameFormat，只给119/121/122/123增加每日格式；100653~656白名单补8包；103912中文源文及16语仅删错误奖励句。',
'- ActivityMeta保留master捐赠红点修复；StorageMeta.Item保留聊天背景券修复；Tools保留WebGL登记；其余按源增量三方融合。DK/白名单保目标条目并带入源增量，GUID/meta/LFS配套保留。',
f"- 本地功能提交`aa9d5c85fd1`，保留真3-way同步master `{V['target'][:12]}` 的合并记录`7fe935273cc`，之后追加!5479；当前tip `{V['tip']}`。该次目标更新为陨星修复，与合集文件无交集。MR净变更{len(net)}文件，不带ProtoGen bytes/MD5/VersionControl。",
'','## 验证',
'','| 门禁 | 结果 |','|---|---|',
'| 本人master WT完整本地ExportTable | exit0；输出D:/X3Export/bf-df-sync-master-20261112-r1，日志ExportTable.log |',
'| 独立双向TSV审计 | 30表、182420 key，3478286目标保留cell与7571源最终cell义务，零丢行/零丢值；含Text校对列，Reward19535组连续/DisplayOrder全过，84触及组无克隆截段 |',
'| 同步新目标后输入复核 | 30表SHA与审计/导表时一致，导表器也未改 |',
'| 最终离线客户端编译 | !5479追加后R3：7599源/343引用，0错误；305条CS警告＋UNT0006/RA1006各1条，共307条，未逐条确认是否既有；D:/X3Export/bf-df-sync-master-20261112-r3-5479/client_build/client_compile.log |',
'| GUID / LFS | 94GUID三分支无撞号；54对象共45811899字节，大小/SHA256及物化回读全部通过 |',
'| DK pre-build（最终ref） | exit0，objPath存活/完整性blocking0；4个既有缺const告警保留 |',
'| 官方pre_push_check --dry-run（最终tip对固定master） | exit0 |',
'',r'完整本地证据：C:\ADHD_agent\KB\产出-配置生成\X3_df合集提dev_master_20261112\README.md。',
'',r'Export命令：python C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/run_daily_recharge_dev_export.py D:/X3Export/bf-df-sync-master-20261112-r1 D:/x3p-wt-bf-df-sync-master-20261112；有效cwd为该WT/gdconfig/Tools/table_exporter。未触发Jenkins/jolt。',
'','## 已知遗留与发布方式',
'','- **!5478需打包负责人补核BundleConfig中`Res/Audio/HeroClubQte`的进包登记并真打包验收。** 本次带原有收集器/Tools/BundleMark改动，不把Editor直读等同真包通过。',
'- **艾琳娜边框图留白不透明仍待df资源上复核。** 本MR按已合源搬运，不自行改美术。',
'- !5479（`15de94d284e` / merge `f5fbe3c97a9`）已按用户补充带入：成片自然播完、配乐淡出后释放音频节点并注销帧驱动，依赖!5478。两文件与df源内容逐字节一致，其他文件不变。',
'- !5327包含持久DataModel/共享配置与协议改动，不能仅按服务端Hotfix发布；需完整服务端构建及相应进程部署/重启，具体Game/Map/Center范围由发布owner确认。',
'- 客户端C#与资源须配套交付（DLC/整包边界由打包负责人结合现网基线确认）；!5466每日名前缀只热更Text不够。MESSAGE_VERSION未由本MR额外升号，老包业务兼容/是否需挡版本未实机核。',
'- 离线编译不代表服务器编译、Editor打包代码或实机验收。协议完整再生成钩子因稀疏WT未检出ProtogenCli项目未完成，该项不记通过；源码协议改动按已合df原内容保留。',
'- 未操作共享Unity、未部署；运行/真包仍待负责窗口验收。',
'- 独立收口核对确认迁移保真与本次三门禁通过；未重算原已合源方案的经济价值，不宣称完成全配置数值设计审查。',
'','## 各源MR文件清单',
'','以下为各df源合并的完整路径清单；已在master相同的项幂等跳过，最终净清单见末尾。']
for m in INV['mrs']:
    parts += ['',f"<details><summary>!{m['iid']}（{len(m['files'])}个源路径）</summary>", '','```text',*m['files'],'```','','</details>']
parts += ['','<details><summary>本MR最终净文件清单</summary>','','```text',*net,'```','','</details>','']
(HERE/'master_mr_description.md').write_text('\n'.join(parts),encoding='utf-8')
print('description files',len(net),'bytes',(HERE/'master_mr_description.md').stat().st_size)

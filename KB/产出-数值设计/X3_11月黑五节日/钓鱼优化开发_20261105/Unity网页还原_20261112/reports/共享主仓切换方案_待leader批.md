# [已批准·执行中] 临时切 df 验钓鱼，08:30 前逐字节还原 dev

leader 关心：今晚能否安全借用唯一 Unity 验收钓鱼，且明早 dev 自测和 e9 09:35 续开任务不受影响。

## 只读现状（本轮已核）

主仓 `C:/x3-project` 在 `local/dev-20261112`、HEAD `00a162717e2`，20 项在途变化。唯一 Unity PID11612；Center65/Game3080/Map3081 的原命令行和 bin cwd 已用psutil实查并保存。23:22桥读Play=true、PlayerID=0、语言cn；不把历史32448登录截图当当前在线状态。开发 WT 在 E 盘，尚未写主仓。

## 请求批准范围

1. 离线开发/完整编译通过后，给主仓建立临时 `local/fishing-web-runtime-20261112` 分支，起点为本轮 df 候选提交；不移动 dev 原分支，不碰 origin/dev/master。
2. 退出 Play、桥接保存状态并正常退出唯一 Unity；优雅停当前三服。按原参数原 cwd 重启，始终不另开第二个 Unity。
3. 临时使用 df 服务端/协议/配置；真实新 QA 号仅造钓鱼测试数据，不改用户32448、不调服时间、不清库、不动 e9 计划任务。
4. leader 按每模块并排截图和差异清单验收。获通过才录干净连续游戏录像。
5. 最迟北京 11-13 07:00 停止新增验收、开始回退；08:30 前还原并给逐字节回执。若编译/登录/验收失败，也先按时还原。

## 备份与机器校验

复用已实证工具 `x3_main_repo_wip_backup.py`：D盘独立新备份 `D:/X3FishingRestore_20261112/baseline`，保留真实在途字节、删除清单、status原文/SHA与原分支HEAD。前次 `D:/X3主仓备份_20261112` 是17点切dev之前的旧环境，本次不拿它恢复当前dev。

切换前再封存：原 index、PlayerPrefs/Boot现场、进程命令行、四份ProtoGen、当前三服 bin 的程序集与 Hotfix、候选相对主仓全部变化路径的磁盘原像与SHA（含在途项）。新建文件列明移至隔离保留目录，回退不执行全局clean；其他窗口若有新写入，先检测后保留，不用旧备份覆盖。

全量受影响路径已实做：`D:/X3FishingRestore_20261112/branch-baseline/snapshot.json` 覆盖7490路径（23:44补齐完整客户端ProtoGen，23:50新增4个Shader/材质路径的不存在原像；旧基线保留在snapshot-history），包含在途、完整分支差异、四份全部配置、三服Hotfix/顶层程序集。已复验7490路径字节差异0、NUL格式status与基线相等。原status SHA256=`ebffbbb09d4d55a95850f5d94f90b789b3d9ca6d89bd8a280e098601fe1a5735`。D约剩6.1GB；Library不全复制，回退用dev源码重编，不宣称整Library字节一致。

## 现在可审的具体候选与回退脚本

- 最新本地候选 commit：`757b299ab8443f40d9d446082f5ea5976f33c3e9`；相对df共54文件，补修结果材质/标题/混合渔获框后WT干净。未推送、未开MR。
- 当前候选离线7619源/343引用，0错误、305警告；`E:/X3FishingRestore_20261112/quality-material-build/client_compile.log`。
- 本人WT完整官方导表exit0、三签名、无ERROR，356条protoc告警；`E:/X3FishingRestore_20261112/export-verification.json`。
- i18n独立14/14客观项通过；11键16语本地、Google表实际10语共110格回读一致，详见本目录`i18n独立验收.json`。
- 受控分支工具：`C:/ADHD_agent/KB/方法论/tools/x3_branch_trial.py`。隔离fixture验证了原分支/在途/原status/运行文件回退、晚写阻断、新增文件隔离保留。
- 一键环境回退：`pwsh -File E:/X3FishingRestore_20261112/rollback_fishing.ps1 -Approved -QaUid <本轮QA号>`，仅在本次trial journal存在时可执行。桥停录/退Play/关唯一Editor→优雅停三服→精确还原→PlayerPrefs整键还原→原参数原cwd串行重启三服→开唯一Unity；就绪判据只看本次新增日志片段。最终编译/协议/登录验收另出回执。脚本已做静态语法检查，未在共享主仓执行。
- 用户要求V7原片不改，收线V7c约7.58Mbps超过仓库6Mbps策略；本地候选仅`SKIP_VIDEO_CHECK=1`保留原片，其余hook通过。该例外不隐瞒、不自动压缩；本案不上线，最终MR也会明示供leader处理。

## 切换后门槛

- tsv3way driver已核非空；不做合并或tsv搬运。
- 用候选client已提交ProtoGen或本人WT本地导出产物，四份喂齐后逐文件MD5一致；主仓不导表，不触发Jenkins。
- 按官方本地服脚本等价编译三服（0 C#错），恢复原sid/nid/csid/cwd；本次启动后的Success日志、监听和GM业务行都核。
- 唯一Unity重导/重编0错，协议版本/MD5与服务端一致，新QA号登录，跳过引导后走真实入口。

## 一键回退的范围

关闭本轮录制回调、正常登出保存测试号，退出Unity、优雅停三服 → 切回原dev分支 → 恢复精确原像/在途/删除/原index → 移出仅本轮新增文件（保留到备份隔离目录） → 恢复四份ProtoGen/原服务端二进制 → 原命令行重启三服 → 唯一Unity打开dev重编 → 32448登录验证。

回执必须包括：原分支/HEAD、全部受影响源文件与在途SHA差异0、原status字节SHA、ProtoGen四份各自还原SHA、三服新就绪行、Unity协议/编译/登录截图、PlayerPrefs/Boot还原结果、owner交回e9。若有Unity自动新写的图集/meta，单列其源与保存路径后恢复，不用status条数代替字节核对。

## 当前审批状态

leader linkang-64于2026-11-13 01:41通过本会话LEADER_DISPATCH明确批准全部5项（见leader批准_20261113_0141.md）。已先备份登记owner；唯一Editor和三服正常退出，临时分支已切757b299ab844，官方build-only执行中。08:30前还原要求不变。

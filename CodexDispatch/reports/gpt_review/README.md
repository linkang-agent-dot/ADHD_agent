# GPT 代码审查专员

本窗口：01a20761-b1d6-7790-ab41-bec62e9f2d17。目标是在 MR 阶段检查代码和逻辑，报告能定位到 head、文件与行号的结论；只读仓库，不提交、不合并、不发 GitLab 评论。

## 本轮结果
| MR | 已审 head | 阻断 | 建议 | 报告 |
|---|---|---:|---:|---|
| !5908 Draft | c2b7bdde | 0 | 0 | [5908.md](5908.md) |
| !5948 | ddfd0b93 | 0 | 0 | [5948.md](5948.md) |
| !5957 | 986b847e | 0 | 2 | [5957.md](5957.md) |
| !6067 已合并补审 | 18e9d3b5 | 0 | 3（新增1、继承2） | [6067.md](6067.md) |
| !6088 Draft/WIP（收口已closed） | b3947994 | 0 | 1 | [6088.md](6088.md) |
| !6108 →master | 27c56828 | 1 | 1 | [6108.md](6108.md) |
| !6109 →dev | c212fbc8 | 1 | 1 | [6109.md](6109.md) |
| !6108 A 复审 →master | 48e70bc0 | 1（混版本，原冷启动问题已堵） | 2 | [6108_A.md](6108_A.md) |
| !6109 A 复审 →dev | 93bb2290 | 1（同上） | 2 | [6109_A.md](6109_A.md) |
| !6108 A2 冲突前 →master | 9dd055b8 | 0 | 2 | [历史报告](6108_A2_before_merge.md) |
| !6109 A2 冲突前 →dev | 5862e4dd | 0 | 2 | [历史报告](6109_A2_before_merge.md) |
| !6108 A2 最终 →master | cdad94ef | 0 | 2 | [6108_A2.md](6108_A2.md) |
| !6109 A2 最终 →dev | cde11ba3 | 0 | 2 | [6109_A2.md](6109_A2.md) |

前四单为静态代码审查；!6088另执行轻量45+10项；!6108/!6109各执行23项及支付状态丢失补充探针并发现阻断。均未做完整项目构建或实机；测试替身范围、具体提交及结论以各报告为准。

11-24 A/A2 复审均为 leader 明确授权：A2 服务端入口缩为 pre-pay proof，封住原冷启动及混版本误放 P1。最终解冲突 head 每线34+4+8+2项及共用实际BSON5项通过，结论可进实机补测。18/18代码补丁增删相同；新证据统一 `_A2_final_*`，冲突前产物留历史。上游已恢复GP双选项，并带入活动结束+1h预约宽限/付款后冲突转人工；新报告已更新，不能再引用旧「永远占券/GP仅Web」当当前行为。20秒是付款前证明窗口，超窗锁券仍按用户A口径，不要求B；刷新preparedAt后仍持久撤销资格，不得以刷新时间恢复取消。未操作Unity/部署/MR。

## 接管
1. 待审取单入口：`C:/ADHD_agent/KB/方法论/tools/x3_gpt_review_queue.py list`，令牌从 User 环境变量加载到当前子进程，禁止输出值。
2. 每单 diff、源码快照、SHA256 清单及结论在本目录。review_snapshot.py 是本轮只读取证脚本，不是改代码工具；会重新获取当前 head，审查中更新的 head 必须检查新增差异后才能出结论。
3. 按专员派单规则，一个 MR 只审一次，作者后续修改是否复审由 leader 决定。队列 done 是本地审查登记，不是 GitLab approval 或合并。
4. 30 分钟取单是职责要求；本轮未安装后台调度或无人值守审查服务，不把前台接任说成后台服务已启动。
5. 已合并补审也从指定 MR 取 diff，固定 source head 和 merge commit；不重写旧报告。`snapshot_mr.py` 可按 iid/expected-head/compare 保存单单快照。配置 bytes 若是 LFS 指针，先按 oid 找本地对象；对象缺失时只读 GitLab 固定 ref 的 raw/lfs 接口，核 SHA256 和大小后解码，不 fetch/checkout。!6067 的限定核验入口为 `6067_verify_switch.py`，通用配置审查仍归 Claude。
6. 支付审查要追真实下单前的最后一个交互与取消回调；路由测试把选择窗 stub 成 false 时，“全绿”不覆盖该取消分支。!6088固定源码与日志可接管，系统调试复核使用真实方法配边界替身；建议整改后是否复审仍由leader派单，不修改历史结论。
7. 支付“已交平台”的内存锁只保证同进程恢复；检查冷启动/进程回收后复用token，不能以缺static锁证明未下单。!6108/!6109补充探针保留了这一方法与反例，明确区分真实代码执行、状态丢失模拟和未执行的真机支付。
8. A 取消资格需分开测 fresh 与 reused：服务端对 reused=false 拒绝旧证明，不能证明 fresh=true 也安全；客户端撤销 Fresh 集合不改变服务器字段，应组合官方旧客户端与新服务端检查 SDK 回调。新增字段 BSON 补证用 git 固定版本的项目自带包、真实 model 与实际 convention，不能以 JSON 重载代替；full:true 要追到 ReplaceOne，避免省略 false 留住旧 true。入口工具为 `6108_A_extra_probe.py`、`6108_A_bson_probe.py`、`6108_A_route_probe.py`，均只写本报告目录。
9. 共享 IsValidCancelProof 保留 SDK 历史语义时，要看实际服务端入口的额外收窄，不能只看共享白名单。A2 的原 Legacy 风险断言在旧A成功复现、新版应在精确风险断言非0退出；需另配正向8项证明券仍保留、B不可抢、晚到guard能过。原字节 replay 使用 `coupon_review_frozen_replay.py <label>...`；比较/BSON使用 `coupon_review_compare_bson.py <master-label> <dev-label>`。Git归一LF与历史CRLF文本相同但字节不同，复跑固定历史bytes并记录SHA。

!6088 状态更新：leader 20:28撤回，停止该MR后续工作；旧head报告仅留历史。其后20:35新派单单独检查官方4078的一条锁券风险，结论在[4078_official_master.md](4078_official_master.md)：指定master/dev有同类问题，4075未覆盖，预约无超时释放；不扩为官方修复的全量审查。


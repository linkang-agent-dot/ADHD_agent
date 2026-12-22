# 正式服热更记录核查

截至 2026-11-21 15:28 北京时间，未找到 !6000 合入后执行服务端热更的记录；不能据此断言所有正式服仍是旧版，因为其中15服随后重新上线启动。

| 环节 | 本轮读取到的记录 |
|---|---|
| 最近文件释放 | inner kadmin x3-hotupdate-flow，history 407318，task 498306；14:16:21开始、14:16:59成功。commitId 是工作流脚本提交，不能当游戏源码提交。 |
| 最近实际热加载 | prod PlayService 日志最晚14:38:35；14:00～14:54窗口共106条完成日志，104个serverid。后续无新的 copyFiles=True 或主 Reload Finished 记录。 |
| 修复合入 | master !6000，14:54:43，merge cd7fd913b790cbd1c78bc4b7bbc8975547a3bb59。 |
| 合入后重启 | 14:59～15:17，15个PlayService重新上线。kadmin标记master、Run，LastOperation=online；日志对应15条Config.Init Success，但gitCommitID=unknown。 |
| 真实现金结果旁证 | 最近24小时47笔双倍券settled，47笔Local、0笔Paid；仅作观察，不能替代版本证明。 |

15服：1170、1310、1910、1930、2060、2100、2360、2430、2440、2480、2520、2560、2600、2650、2800。LastDeployTag=master 不能证明所用镜像含14:54刚合的源码，尚缺镜像构建提交号。GitLab pipelines查询返回403；旧Jenkins服务端job已停用或记录过旧，未据此推断当前构建。

证据：summary.json、kadmin_release_history.json、latest_real_reload.jsonl、reload_or_boot_after_fix.jsonl、restarted_apps.json、settled_24h.jsonl。reload_24h.jsonl 是上限1000条的探索查询，不用于全量计数。

全部操作为只读查询，未触发任何生产热更、重启、部署或探针GM。结论是「修复上线仍未确证」，不是「已证明全部未上线」。后续要拿到新镜像/Hotfix产物与!6000的版本对应，再查实际加载或Paid结算。

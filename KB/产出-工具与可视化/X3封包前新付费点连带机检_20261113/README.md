# X3 新付费点连带机检

目的：在封包前机器检查付费点的累充、每日、BP、榜结算、回收、正式配置和提单是否齐全。

- **FINAL（d1四处修正）**：[27项自查、六事故回归、49→48→47 BLOCK及命令](reports/d1_工具修正完成_20261113.md)。工具完成不等于当前配置放行。
- 初版交付：[20项自查与原始六事故回归](reports/完成回报.md)，后续以d1修正版为准。
- 正式实现只读入口位于 `C:/Users/linkang/.claude/skills/x3-festival-precheck/`，维护用法读其中SKILL.md及references/commands.md。
- `revision-d1/`保存最新固定ref/同快照前后对照、27项测试、六事故回归、原话精确豁免和改动diff；`receipt.json`含实际改动文件SHA。`reports/historical-final-v3`、`current-tip-final-v3.*`及更早first/second/history/current报告为初版与过程历史，不能替代最新FINAL。
- `before`为开工原始4文件备份；`evidence`保存只读iGame完整分页、历史ref及范围豁免；`test-fixtures`是保留的隔离测试数据，不是产品配置。
- 本轮无配置/服务/Unity/iGame变更；需leader继续处理报告列出的配置、提单和政策未决项。

- **11-13 当前 df 分诊（d1）**：[reports/d1_分诊_20261113.md](reports/d1_分诊_20261113.md)。豁免后为 BLOCK 49，A 类只剩 101048 缺 800055~059 这 1 条真问题；F 类真漏提 106113 / 100657（疑似）。豁免文件 `evidence/current-scope-exemptions-d1-triage-v4.json`；结果 `reports/current-tip-d1-triage-v4.*`。

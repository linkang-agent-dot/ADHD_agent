# Skill 同步 dry-run 纳入运行态与密钥配置

- 日期：2026-08-03
- 任务：实现 Claude → Codex Skill 单向同步器并审计首次 dry-run。
- 现象：初次清单把 `x3-media/state/`、`state/history.jsonl`、含 `grfal_cookie`/`art_token` 字段的实际 `config.json`，以及活动部署批次结果 JSON 纳入 add/modify；查 errata 模板时还误把 README 预期在 `errata/open/README.md`，实际位于 `errata/README.md`。
- 根因：排除规则只覆盖缓存、日志和临时后缀，没有落实“运行状态与密钥配置永不进入同步”的资产边界；读取模板前未先用 `rg --files` 核实路径。
- 处理：在 apply 前的只读审计中拦截；补 `state/`、实际 `config.json`、批次/结果 JSON 排除测试与实现；模板路径改为先检索再读取。整个过程中未执行 live apply，Codex Skills 树指纹未变化。
- 状态：open

---
## 复核结论（2026-08-03，Claude 批量分诊）
- 已修复:同步器排除规则+29测试覆盖,dry-run复核通过
- 状态：resolved

- 再犯 2026-08-28：apply_patch 追加history.jsonl时因手工抄写上一行SHA256遗漏字符，verification failed

- 再犯 2026-08-31：读取GameServer和MapServer下env.json时报路径不存在

- 再犯 2026-11-17：只读诊断搜GameLogic目录及run-v2/production-runtime.py两路径不存在。

- 再犯 2026-11-23：子代理已写run.py，但主代理猜verify_client_coupon_payment.py与未落盘README，读取失败

- 再犯 2026-11-25：阶段奖边界断言期待0却出现3阶段奖励

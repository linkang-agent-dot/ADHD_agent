# 审查报告 FINAL：fix/restore-lost-lc-keys-qa-20260910（恢复 qa 丢失的 43 个 LC key + 13 个多语言 cell）

- 审查日期：2026-09-10
- 对象：worktree `C:\X3\gdcfg-lckeys-qa`，HEAD d426550a，基线 origin/qa 92f6f393（= merge-base）
- 改动：仅 `tsv/i18n/Text__Text.tsv`，+53/-7
- 结论：**内容正确，可按 --no-ff 合入 qa；但事故根因与 commit 描述不同，修复不会随普通合并到达 dev_festival，也到不了 master 的 cell。**
- 方法论沉淀：[[方法论/X3配置仓_Text表合并驱动LC盲区事故与审计_20260910]]

## 核实项

| 项 | 结果 |
|---|---|
| 新增 key | 43，与 587b54a2 / origin/dev / origin/master 逐格一致 |
| 丢失 key / 新增重复 key / 列数 | 0 / 0 / 全部 27 列 |
| 丢失前 qa 基线 587b54a2 的残余回退（key 与 cell） | 0 |
| 9 个物理 cell（13 逻辑）三方判据 O==A!=B 且结果==B | 9/9，反向 0，与 origin/dev 一致 |
| x3_text_rewrite_audit --base origin/qa | cleared/unquoted/revived/dropped 0；2 垃圾行为 origin/qa 存量 |
| pre_push_check --dry-run HEAD origin/qa | 硬拦截 0，i18n_bad_key 软告警 43（LC 前缀天然不合规，全量 321 与丢失前持平） |
| ai_config_review --no-ai | 无命中 |

## 真问题

1. **根因是驱动盲区**：用 O=e5ab984d / A=ae0a212a / B=6e9d40a4 回放 `scripts/tsv_merge_pro.py`，输出 blob 1274ecc9 与 3dd77e17 逐字节相同；驱动报「全部 14 项自动完成」同时丢 43 key、吃 13 cell。`TEXT_KEY_PREFIXES=("TXT_","Text_")` 使 LC_/lc_ 行（533 行）不可见。
2. **传播预演**（同一驱动）：

| 方向 | 43 key | 9 个 LC cell |
|---|---|---|
| qa(修复后) → dev_festival | 全部再丢 | 不受影响 |
| qa → dev | 保留 | 保留 |
| qa → master | 保留 | master 旧值不被覆盖 |

## 建议

1. 本分支 --no-ff 合入 qa，校验绿可推。
2. dev_festival 单独 cherry-pick f85b417b，合完按 `^(LC_|lc_)` 比 key 集合。
3. 修驱动：非 TXT_/Text_ 的 key 行纳入 key 识别 + remote-only 行数守恒断言；修好前所有 Text 表合并先跑 `x3_text_merge_replay.py replay --target ...`。
4. 发版前在 master 侧单独核 9 个 cell。

## 复现命令

```
python C:/ADHD_agent/KB/方法论/tools/x3_text_merge_replay.py replay --base e5ab984d --local ae0a212a --remote 6e9d40a4
python C:/ADHD_agent/KB/方法论/tools/x3_text_merge_replay.py replay --target origin/dev_festival --source HEAD
python C:/ADHD_agent/KB/方法论/tools/x3_text_merge_replay.py restore-check --against origin/qa --sources origin/dev,origin/master,587b54a2
python C:/ADHD_agent/KB/方法论/tools/x3_text_merge_replay.py threeway --base e5ab984d --local ae0a212a --remote 6e9d40a4 --result HEAD
python C:/ADHD_agent/KB/方法论/tools/x3_text_rewrite_audit.py --base origin/qa --head HEAD --repo .
```

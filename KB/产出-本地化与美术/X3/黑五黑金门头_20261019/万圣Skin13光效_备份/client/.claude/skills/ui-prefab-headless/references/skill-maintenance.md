# 持续沉淀约定

每次用本 skill 造完一个界面，收尾时回写增量：

1. **新解剖的元素契约** → `references/precedent-*.md` 增节 / 增行（附先例 prefab 名 + 文件:行实证）；找不到合适的现有 references 文件时新建 `references/precedent-<name>.md`，并在 `SKILL.md §2` 索引表追加一行
2. **新踩的坑** → 规则化并入对应 references 或 SKILL.md § + `SKILL.md §4` 错误表增行（**只写错误与规避，不写纠错过程与日期叙事**）
3. **工具链新判别** → `SKILL.md §3`；新增自查项 → `SKILL.md §1` 步骤 5 清单
4. **重量级新契约**（先例数 ≥3、或跨多个 references 引用）→ 单独新建 `references/precedent-<name>.md`

## 锚点写法：不写代码行号

指向源码时**只写文件 + 符号名**（类 / 方法 / 字段 / 特征字符串），**不写 `Xxx.cs:123` 或 `#L123`**。

理由很实际：行号一次无关提交就失真，而**失真了不会有任何提示** —— 读者跳过去看到的是另一段代码，要么以为断言错了，要么照着错的位置改。符号名的改动频率则低一个数量级，且改了通常连带全仓重命名，反而会被搜索发现。2026-08-28 审查实测：本 skill 20 处行号锚点里已有 1 处漂移（`WndMgr.cs` 的 `referenceResolution` 从 510 漂到 520）。

| 写法 | 例 |
|---|---|
| ✅ 文件 + 符号名 | `ButtonScale.cs` 的 `Awake()`、`UISaveData` 的 `CheckAndFixData` |
| ✅ 文件 + 特征串（无合适符号名时） | `UISaveData.cs` 的 `CheckAndFixData`，搜 `for missing component` |
| ✅ 文件 + 复核命令 | 复核：`grep -n referenceResolution client/Assets/TFWCore/Script/UIBase/WndMgr.cs` |
| ❌ 行号 | `ButtonScale.cs:191`、`[...](Xxx.cs#L158)` |

**注意行号常常是纯冗余** —— 本次清理里多处原文已写着符号名、行号只是附在后面（`ChildGroupController.OnInit（ChildGroupController.cs:130-153）`），删掉零损失。

回写后复扫（应无输出。`--exclude` 是排掉本文件 —— 上面那张表里的 ❌ 反例本身会命中，不排会每次都报假阳性）：

```bash
grep -rn '\.cs:[0-9]\|#L[0-9]' --include=*.md --exclude=skill-maintenance.md \
  client/.claude/skills/ui-prefab-headless/
```

> 同源规则见工程根 [`.claude/rules/doc-writing.md`](../../../../../.claude/rules/doc-writing.md) §「锚点用不变量」的抗腐优先级：commit hash > 符号名 > 文件路径 > **行号** > 聚合计数。

## 收进沉淀的判据

- 只是这一个界面的一次性技巧 → 不进沉淀
- 未来 ≥2 个界面会重复用到、或后续读者会重复踩的坑 → 沉淀
- 有先例 prefab / 文件:行 / 扫描样本数支撑 → 才写进 references（无实证的推断不入）

## 无增量的显式声明

即便本次没有新沉淀，收尾也要显式说"本次无新增契约 / 坑 / 工具链判别"，避免"忘了回写"混淆成"没有增量"。

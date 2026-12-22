你在做 X3 配置审查（第 2/4 片）。只读：不改配置、不 commit/push、不切分支、不动 C:\x3-project 工作区。**唯一允许写的文件是下面这份台账。**

范围：ref=dev_small_random_wheel，ActvGroup=-，活动：150901(X3NEW-4054 圣诞小额随,T509)
配置真源：`git -C C:\x3-project show dev_small_random_wheel:gdconfig/tsv/<表>.tsv`（先 fetch）。宽表按表头英文字段名定位列，禁数列；tsv 用 python csv 模块（delimiter='\t'）读。⛔ 禁读老仓 C:\x3\gdconfig。
机检报告（已跑）：D:\CodexEvidence\SmallRandomWheel_r15\config_review\precheck.md

## 你的任务
台账：`D:\CodexEvidence\SmallRandomWheel_r15\config_review\ledger_part2.csv`，共 105 行。**逐行**填「结论」「证据」两列，写回同一文件（utf-8-sig，保持列和行数不变，不许删行、改前三列）。

- 结论只能填：`通过` / `不通过` / `不适用`
- 证据必须是你实际查到的东西：表名+行ID+实际值，或 git commit 号，或代码 文件:行号。写「已检查」「无问题」「同上」= 没查。
- `不适用` 要写为什么不适用（例：本范围没有 ActvType=65 的活动；该单是结构性修复 commit xxx 已继承——要给 commit）。
- 已预填「不通过/通过」的机检行（PC-*）你只复核，不同意就改并写理由；空着的 PC 行（机检 WARN）要你判。
- 历史 BUG 单行（bug-index）：判「本范围有没有同一个坑」，看修法是结构性（自动继承，给 commit）还是配置型（要在本范围活动上照做一遍，查实际值）。
- **数值类条目不许用「和克隆源/上一期一致」当通过理由**：凡给玩家东西/回收补偿/价格，写出单价怎么算的（从道具用途倒推）、给出多少、总敞口量级。

## 交回
台账填完后，最后一条消息只输出：
```
PART 2 完成：通过 X / 不通过 Y / 不适用 Z
不通过：
- 条目ID | 一句话问题 | 证据 | 建议修法
```
不许编造工具输出；查不实就填「不通过」并在证据里写「未核：原因」。

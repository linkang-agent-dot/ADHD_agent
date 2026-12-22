# Text TSV 只读属性阻断安全编辑器写入

- 日期：2026-08-06
- 任务：更新马戏团寻宝 AO103101 / RuleTips40001 多语言文案
- 现象：`tsv_edit.py` 对 `tsv/i18n/Text__Text.tsv` 的 16 列 dry-run 全部通过，但首个实际写入报 `PermissionError: [Errno 13] Permission denied`；此前非 i18n 两表写入正常。
- 根因：不是只读属性（Attributes=Archive、IsReadOnly=False），也不是外部进程长期占用。PowerShell 的 `Current()` helper 使用 `[IO.File]::ReadLines()` 惰性枚举并在返回后未及时释放句柄；同一 PowerShell 进程随即调用 Python 写文件，造成自锁。独占打开复查已成功。
- 处理：改为一次性 `[IO.File]::ReadAllLines()` 取原始目标行并释放句柄，再调用 `tsv_edit.py`；禁止在写入前保留 ReadLines 惰性枚举器，且不重跑扫描或改 xlsx 覆盖 TSV。
- 状态：open

- 再犯 2026-08-12：补丁用文件尾部RuleTips多行正文作上下文，因逻辑单元格含裸换行且实际尾段更长，apply_patch无法匹配。

- 再犯 2026-08-12：试图只截取870102多语言超长行前半段做替换，apply_patch要求整行完全匹配而失败。

- 再犯 2026-08-13：向Text__Text.tsv表头后插入6行时，apply_patch因锚点的尾部制表符数量不一致而找不到上下文

- 再犯 2026-08-13：存钱罐本地化修复过程中多次口头称18语言，实际Text__Text.tsv语言列为cn/en/sp/fr/id/de/kr/zh/ru/ua/jp/it/pl/po/tr/th共16列。

- 再犯 2026-08-14：假设 tsv/Text__Text.tsv 存在，Select-String 报文件不存在

- 再犯 2026-08-14：ActvOnline 部分合法历史行只有56列而字段头57列，严格等宽 dry-run 误报

- 再犯 2026-08-17：新增航海配套脚本dry-run时，ActvExchange续行首列“专属/每日刷新”被当成ID并报重复。

- 再犯 2026-08-17：尼罗配套i18n dry-run假设 ActvExchange 134100 标签有对应TXT key，实际Text真源零命中。

- 再犯 2026-08-26：按r[0]=='ID'定位i18n表头触发StopIteration

- 再犯 2026-08-31：为定位pre_push_check的Text超宽告警，手写PowerShell把Text首行当表头，错误统计出41950行并输出超大结果。

- 再犯 2026-09-01：把TSV路径放在子命令前，工具报 invalid choice，dry-run未执行。

- 再犯 2026-09-02：万能互动信物已从排行榜奖励改到兑换商店，但 TXT_Item_ObtainTips_1230 仍显示周年福箱排行榜获取，导致道具获取途径展示错误。

- 再犯 2026-09-02：万能互动信物已从排行榜奖励改到兑换商店，但 TXT_Item_ObtainTips_1230 仍显示周年福箱排行榜获取，导致道具获取途径展示错误。

- 再犯 2026-10-29：将 Text__Text.tsv 用 splitlines 拆行后重写，物理行数从预期 53593 变成 54117

- 再犯 2026-10-30：修星璃铭牌脚本dry-run按splitlines取第六物理行ObtainDesc不存在，断言停止、未写盘。

- 再犯 2026-10-30：只读七键打包dry-run在读取MP4源时UTF8解码失败，D包和主仓均未写。

- 再犯 2026-10-30：备注修正先把第5行备注字段名也当空元数据导致断言失败，后又遗漏tsv路径导致dry-run文件不存在

- 再犯 2026-11-03：本轮23条Text行末补了8空列，16语言和导出都通过，但独立验收指出新行宽度不符当前19列表头。

- 再犯 2026-11-05：兑换补充Part2代理只读审查曾把i18n/Text当普通TSV，字段查找ValueError，随后已改用实际首行语言表头完成16语核验。

- 再犯 2026-11-06：合并BP草案的dry-run用Records.ids扫描整个Text表，遇到历史重复TXT_Item_Subtitle_2022断言；未写配置

- 再犯 2026-11-12：helper最后用p.write_text写目录，导致PermissionError

- 再犯 2026-11-24：修正29守护输出路径后剩1项因WT内Text__Text.tsv缺失失败

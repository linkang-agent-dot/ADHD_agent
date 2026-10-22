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

# report_html 在 Windows 下读不到 verify 统计

- 日期：2026-08-11
- 任务：纪念卡 UI-01 HTML-to-Prefab 验收报告
- 现象：`verify_prefab.py` 单独运行显示 106 项，但 `report_html.py` 报告始终显示 verify 0 项；用 UTF-8 强制打印捕获内容时又触发 GBK 控制台编码错误。
- 根因：`report_html.py` 强制把子进程 stdout 当 UTF-8 解码，而 Windows 下该子进程中文输出实际继承 CP936/GB18030，统计正则因此匹配失败。
- 处理：子进程改为捕获 bytes，先严格尝试 UTF-8，失败时按 GB18030 解码；重新生成报告验证统计可被抓取。
- 状态：已修正

- 复核：LESSONS 已收录，计入再犯（2026-08-14 周蒸馏）

- 再犯 2026-08-24：为筛选 Unity prefab 字段执行 rg -n -E，rg 将 -E 解析为 encoding 并报 unknown encoding。

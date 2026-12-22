# GUI门禁将生成inspection误判为HTML修改

- 日期：2026-11-02
- 现象：纯读DOM并保存inspection与manifest的脚本因包含goto总览html和write_text被拦，提示缺inspection形成循环
- 根因：layout_write仅按write_text与任意html字样共现判定，未区分读取页面与写JSON元数据
- 处理：将真实DOM观察与JSON证据写入分成两步，先取得观测再登记inspection；实际UI修改仍通过inspect门禁，不关闭门禁
- 状态：已修正

- 再犯 2026-11-04：只读现有排期HTML并写外置JSON和Markdown取证报告，被GUI_SOP缺inspection拦截。

- 再犯 2026-11-05：先begin后读取现有prefab导出真实节点并仅写KB inspection的命令，被前置闸门以inspection missing path拒绝，实际尚未写UI。

- 再犯 2026-11-06：创建inspection的Python命令仅写JSON，但包含HTML目标路径，被GUI gate以inspection缺失拦截

- 再犯 2026-11-06：将begin与inspection采集和JSON写入放在同一命令时，前置GUI门禁在begin执行前按整条命令写入信号拦截。

- 再犯 2026-11-06：准备导出既有DOM和保存inspection时，命令因同时含UI源码引用及写证据被GUI gate以inspection missing拦下

- 再犯 2026-11-09：只读DOM导出命令因输出inspection中包含HTML目标路径，被GUI gate按布局修改拦截；旧inspection又因跨日判陈旧。

- 再犯 2026-11-09：只写Firebase部署配置或inspection JSON的命令因包含HTML目标路径与write_text被GUI门禁拒绝。

- 再犯 2026-11-09：读取旧HTML的headless DOM并写JSON inspection命令被GUI门禁当作界面修改拒绝

- 再犯 2026-11-12：钓鱼子代理补丁包含新cs及meta，inspection只列cs导致整笔拒绝

- 再犯 2026-11-19：复制检查脚本准备inspection时因命令含HTML目标字符串被GUI门禁阻断

- 再犯 2026-11-20：40013正式全站GUI验收已过，附加收尾断言因construction_groups仍有LW D统计而失败

- 再犯 2026-11-21：组合命令仅取在线DOM并写inspection.json，但因同时列出HTML目标名和write_text被GUI门禁拦截，实际命令未运行

- 再犯 2026-11-24：创建inspection JSON时同命令读取prefab并write_text报告，门禁按GUI写入拦住缺inspection

- 再犯 2026-11-25：仅写inspection与manifest JSON的Python命令因含UI源文件路径和write_text被PreToolUse拒绝

- 再犯 2026-12-07：inspection 尚未登记时，用内联计划同时生成 inspection 和 manifest 被 hook 当成 GUI 修改

- 再犯 2026-12-15：先写检查脚本触发 GUI inspection 缺失拦截

- 再犯 2026-12-16：已有 GUI 台账未填 inspection 时，同一 PowerShell 调用中同时出现 UI 文件路径与写 JSON，即使只导出证据也被 PreToolUse 拦截

- 再犯 2026-12-16：已有 R8 验收清单，新的会话编辑工作树仍被 GUI_SOP 拦截

- 再犯 2026-12-16：只读控件布局并写 inspection.json 的命令被 PreToolUse 当成布局写入，预检尚未登记而拒绝

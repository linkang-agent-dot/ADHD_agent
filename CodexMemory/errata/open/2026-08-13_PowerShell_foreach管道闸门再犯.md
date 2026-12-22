# PowerShell foreach管道闸门再犯

- 日期：2026-08-13
- 现象：合并查询 iGame 两页时使用 foreach 块，内部含管道，被 LINT-GATE 拦截
- 根因：没有先按 LESSONS 将 foreach 结果收集或完全避开 foreach
- 处理：改成两次显式请求 page1/page2，再合并数组过滤；本轮不再使用 foreach 语句块
- 状态：已修正

- 再犯 2026-08-13：读取MemorialCard目标行时PowerShell循环内直接使用管道，被PreToolUse拦截，命令未执行。

- 再犯 2026-08-16：外层模板串嵌入动态正则后Node代码语法错误，随后PowerShell说明文字又触发变量插值解析错误

- 再犯 2026-08-19：查询 HeroSkin 两个版本时，在 foreach 循环体内使用 git show 管道，被 ps-foreach-pipe PreToolUse gate 拦截。

- 再犯 2026-08-19：查询两个GitLab项目MR时，PowerShell foreach块内直接接管道，被PreToolUse闸门拦截

- 再犯 2026-08-20：配置列数校验命令被 LINT-GATE:ps-foreach-pipe 拦截

- 再犯 2026-08-21：查询 Jira transitions 的只读命令在执行前被 ps-foreach-pipe lint gate 拦截

- 再犯 2026-08-25：只读DK清单脚本被LINT-GATE:ps-foreach-pipe拦截，未执行。

- 再犯 2026-08-26：排查UIHeroInfo引用时把UIHeroInfo*.cs直接作为rg路径参数，被lint gate拦截。

- 再犯 2026-08-26：搜索 art-skills 目录时在 foreach 语句块内直接使用管道，被 PreToolUse LINT-GATE 拦截。

- 再犯 2026-08-26：虽先用数组收集 foreach 输出，但循环体内部仍含 Get-ChildItem 管道，被 ps-foreach-pipe 硬拦截

- 再犯 2026-08-28：查询海妖皮肤剧情播放链时，rg 路径参数包含 *.cs，被 PreToolUse lint gate 拦截。

- 再犯 2026-08-28：修正通配符后仍把 -g 放到路径参数之后，被 PreToolUse lint gate 拦截。

- 再犯 2026-08-28：对单个 MechaSkin.cs 使用含 .* 的正则，lint gate 误判为路径通配符并拦截。

- 再犯 2026-08-31：图片统计命令被 LINT-GATE 拦截

- 再犯 2026-08-31：为了读取两个历史 task json，foreach 语句块末尾直接接 ConvertTo-Json 管道，被 PreToolUse LINT-GATE:ps-foreach-pipe 拦截。

- 再犯 2026-09-03：检索 token 配置时把 -g 放在多个路径后，lint gate 再次拦截。

- 再犯 2026-09-03：PowerShell foreach 块内直接把 Get-ChildItem 管道到 Where-Object，被 lint gate 拦截。

- 再犯 2026-09-03：在 foreach 块内直接接 Get-ChildItem 管道被 PreToolUse 拦截

- 再犯 2026-09-03：查 PlayerTitle 配置时使用了路径通配符，lint gate 拦截。

- 再犯 2026-09-04：rg 的 -g 写在路径参数后被 lint gate 拦截

- 再犯 2026-09-04：rg 的 -g 写在路径参数后被 lint gate 拦截

- 再犯 2026-09-04：rg 多目录搜索把 -g 放在路径后被 lint gate 拦截

- 再犯 2026-09-04：rg 在多目录查询中把 -g 写到路径之后被 lint gate 拦截

- 再犯 2026-09-11：foreach 体内对象表达式管道被 lint gate 拦截

- 再犯 2026-09-20：在 PowerShell 命令中把 rg 的 -g 参数放在路径之后，PreToolUse LINT-GATE 拦截

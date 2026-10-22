# Datain 单元素筛选 JSON 与 errata README 路径

- 日期：2026-08-03
- 任务：对比 X3 马戏节与深海节 D0-D2 收入
- 现象：PowerShell 将单元素 `dimensionFilters` 数组经管道传给 `ConvertTo-Json` 后解包成对象，Datain 脚本收到非数组结构并报 `AttributeError: 'str' object has no attribute 'get'`；随后按文字说明读取 `errata\open\README.md`，但实际 README 位于 `errata\README.md`；HTML 生成后，浏览器自动化安全策略又拒绝访问本地 `file://` URL；task-checker 首次启动同时指定 `agent_type` 与 `fork_turns=all` 被编排器拒绝；修报告时首次 `apply_patch` 因未包含整条单行 CSS 上下文而匹配失败。
- 根因：PowerShell 管道枚举单元素数组；AGENTS.md 对 README 所在目录的表述与当前目录结构不一致；浏览器运行时不允许自动化访问本地文件 URL；专用 agent 角色不能使用完整历史 fork；长单行内容补丁上下文不精确。
- 处理：用 `ConvertTo-Json -InputObject $array` 保留外层数组后重跑；errata 格式改读父目录 README；不绕过浏览器安全策略，改用静态 HTML/数值校验并向用户提供本地可点击文件链接；task-checker 改为 `fork_turns=none` 并在任务文本中显式给出全部路径与清单；重读目标文件后把 HTML 修改拆成三个小补丁并使用完整行上下文。
- 复发：同日 FCOL 马特乌斯分析时再次照 AGENTS.md 文字去读 `errata\open\README.md` 并报路径不存在；随后通过列目录确认并改读 `errata\README.md`。在入口规范修正前，固定直接使用父目录路径。
- 再犯：2026-08-11，X3 英雄品质 UI 元素拆分任务再次读取 `errata\open\README.md`；已改为父目录路径，并单独记录知识库根目录漂移。
- 状态：open

- 再犯 2026-08-12：检查海妖参考HTML候选时，将多个检查放在一条PowerShell命令中；最后一个rg零匹配返回exit 1，使整条命令标记失败，尽管前面信息已正常输出。

- 再犯 2026-08-12：PowerShell 一次性长命令在 CSS url 正则处解析失败，首次脚本版本也因双引号中的字符类报 ParserError。

- 再犯 2026-08-13：PowerShell 读取上下文命令中多写一个右括号，Promise.all 整组读取失败

- 再犯 2026-08-13：读取 SKILL.md 分段时把 .Count-1 直接写进嵌套数组，触发 Object[] op_Subtraction 报错

- 再犯 2026-08-13：把 Select-Object -First 误写成 Select-Object-First，导致可选文本规格搜索失败。

- 再犯 2026-08-18：用完整 52/99 关超长 TSV 行作为 apply_patch 上下文，工具未能匹配已存在文本

- 再犯 2026-08-19：直接 Get-Content ExportTable 可选 env.json，文件不存在导致命令失败

- 再犯 2026-08-19：rg -c 多文件输出为 path:count，Measure-Object -Sum 无法解析为数字

- 再犯 2026-08-27：invoke的参数类型JSON被PowerShell剥离引号，随后errata描述里再嵌套引号也失败

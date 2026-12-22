# PowerShell 管道模拟 hook 时中文 JSON 编码失败

- 日期：2026-08-03
- 任务：BTW / sub-agent 持久化回主对话机制
- 现象：用 PowerShell `ConvertTo-Json | python ... hook` 模拟 `SubagentStop` 时，中文 `last_assistant_message` 触发 `utf-8 codec can't encode ... surrogates not allowed`，留下空的 `final-handoff.md`。
- 根因：Windows PowerShell 管道到原生进程时的文本编码与 Python 标准输入解码不一致，中文经过管道后形成代理字符。
- 处理：测试事件尽量使用 ASCII，或直接用 `apply_patch` 补写 UTF-8 记录；真实 Codex hook 由运行时直接传 JSON，不依赖 PowerShell 文本管道。
- 状态：open

- 再犯 2026-08-13：rg 对 C:\\...\\*.meta.json 报文件名语法错误

- 再犯 2026-08-24：functions.exec中用普通JS模板字符串构造PowerShell命令，C:\\路径的反斜杠被JS解释，Python收到无反斜杠的相对路径。

- 再犯 2026-08-26：检查凌霜卡图alpha时使用 python - <<'PY'，PowerShell解析失败

- 再犯 2026-08-26：用于读取 PNG 尺寸与通道极值的 python -c 在 PowerShell 中因字典引号和反斜杠转义导致 SyntaxError

- 再犯 2026-08-28：媒体worker已在09:52终止，但主对话此前已final；SubagentStop只保存handoff，直到用户再次发消息才由UserPromptSubmit注入，用户被迫催进度。

- 再犯 2026-08-31：复杂CSharp表达式经过PowerShell和Python参数层后被拆成多条脚本并编译失败；首次记录命令也因嵌套引号再次解析失败

- 再犯 2026-08-31：rag_search.py 返回的中文标题和说明在 PowerShell 输出中乱码，但 SQL 主体仍可辨认。

- 再犯 2026-10-30：包含多段Python与Markdown文本的复合exec命令被宿主策略拒绝，命令未启动，无文件或API改动。

- 再犯 2026-11-06：RuleTips规则为反斜杠n串，脚本用更多反斜杠切分导致4段断言失败，未写配置

- 再犯 2026-11-12：只读审计解析器补充测试python-c中嵌入CSV引号产生unterminated string

- 再犯 2026-11-20：内联Python读取原ARM64文本时嵌入转义双引号，PS剥离后报unterminated string literal

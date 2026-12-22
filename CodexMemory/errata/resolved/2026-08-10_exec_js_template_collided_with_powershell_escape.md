# JS 模板字符串与 PowerShell 转义符冲突

- 日期：2026-08-10
- 任务：校验 HTML 内嵌图片尺寸
- 现象：`functions.exec` 在执行前报 `SyntaxError: Unexpected identifier 't$'`。
- 根因：JavaScript 模板字符串中直接包含 PowerShell 的反引号转义（`` `t ``），提前终止/扰乱了 JS 模板解析。
- 修正：跨层命令避免 PowerShell 反引号，改用 `-f` 格式化运算符输出。
- 状态：已修正

- 再犯 2026-08-12：在PowerShell中用node -e传含转义双引号的required token数组，进入Node后字符串被截断并报Invalid string escape

- 复核：LESSONS 已收录，计入再犯（2026-08-14 周蒸馏）

- 再犯 2026-08-19：worktree盘点脚本在进入shell前报SyntaxError Unexpected identifier n

- 再犯 2026-08-19：批量调用 tsv_edit 时在 JS template string 中写 PowerShell 的反引号换行，functions.exec 在执行前报 SyntaxError

- 再犯 2026-08-19：只读TSV字段汇总调用在V8解析阶段报Unexpected string，命令未执行；首次记录命令也因描述含未转义引号失败

- 再犯 2026-08-20：functions.exec 的 JavaScript 模板字符串中嵌入 PowerShell 反引号转义冒号，V8 在工具调用前报 Unexpected token ':'。

- 再犯 2026-08-20：ffprobe 汇总命令在 functions.exec 的 JavaScript 模板字符串内使用 PowerShell 反引号 t，V8 报 Unexpected identifier。

- 再犯 2026-08-20：把完整 exec JavaScript 再包进 String.raw/eval，导致 await 解析为非顶层、工具脚本 SyntaxError

- 再犯 2026-08-21：在 JavaScript FREEFORM 工具输入中把 const 赋值写成 PowerShell 的 @()，导致 V8 SyntaxError。

- 再犯 2026-08-21：tools.write_stdin轮询正在运行的Trino会话时返回SyntaxError Invalid or unexpected token

- 再犯 2026-08-27：工具调用在JavaScript解析阶段报 Unexpected string

- 再犯 2026-08-27：一次同时提交三条中文微信提醒查询时，web工具立即返回SyntaxError: Unexpected string，未执行搜索。

- 再犯 2026-08-27：再次在一次提交三条中文健康体重查询时立即返回SyntaxError: Unexpected string。

- 再犯 2026-08-27：并行检查三个worktree时，exec脚本在求值前报SyntaxError Invalid or unexpected token。

- 再犯 2026-08-27：functions.exec 内 exec_command 的 workdir 使用 C:\x3-project，触发 JavaScript invalid hex escape SyntaxError

- 再犯 2026-08-28：与上一条相同结构的exec_command包装在进入shell前报SyntaxError Invalid or unexpected token

- 再犯 2026-08-28：用JS模板字符串嵌套PowerShell插值和引号构造两个mailId状态查询时，functions.exec在执行前报SyntaxError

- 再犯 2026-08-28：functions.exec 中模板字符串拼 PowerShell 	 时 V8 SyntaxError，命令未执行

- 再犯 2026-09-01：创建 MR 的 exec 源在 description 中使用 PowerShell `n 后报 SyntaxError Unexpected identifier n

- 再犯 2026-09-01：创建GitLab MR时在functions.exec的JS模板串中直接嵌入PowerShell换行反引号，V8报Unexpected identifier

- 再犯 2026-09-01：检查导表目录时在JS模板串中嵌入PowerShell制表符反引号，V8报Unexpected identifier

- 再犯 2026-09-02：PowerShell换行反引号嵌入JavaScript模板字符串，functions.exec在命令执行前报SyntaxError

- 再犯 2026-09-15：functions.exec 内用 JavaScript 模板字符串拼接含 PowerShell `t 的命令时，V8 在反引号处提前结束模板并报 Unexpected identifier。

- 再犯 2026-11-09：并行只读核对WT时functions.exec JavaScript对象把workdir写成孤立字符串，解析SyntaxError，未执行任何命令。

- 再犯 2026-11-09：functions.exec脚本在yield_time_ms属性前误留引号，SyntaxError Invalid or unexpected token，脚本尚未执行。

- 再犯 2026-11-23：添加服务端只读审计片段时functions.exec报SyntaxError，未执行任何动作

- 再犯 2026-12-01：functions.exec 批量读取尚未发起就报 SyntaxError

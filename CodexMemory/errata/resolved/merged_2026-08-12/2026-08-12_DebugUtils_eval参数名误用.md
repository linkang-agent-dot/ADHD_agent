# DebugUtils eval参数名误用

- 日期：2026-08-12
- 任务：读取Unity当前编译状态
- 现象：client.py eval 使用了不存在的 --expression 参数，CLI要求 --code
- 根因：混淆了其他eval工具参数格式，未按client.py帮助调用
- 处理：后续固定使用 client.py ... eval --code <表达式>；本次GetCount已成功返回0
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-13：把表达式作为位置参数传给 client.py eval，CLI 报缺少 --code

- 再犯 2026-08-13：把表达式当位置参数，client.py 提示缺少 --code

- 再犯 2026-08-17：client.py eval直接跟表达式，CLI提示缺少--code

- 再犯 2026-08-19：调用 client.py eval 时传 --expr，CLI 提示必填 --code。

- 再犯 2026-08-21：client.py eval 返回 MissingMemberException，UnityEditor.Compilation.CompilationPipeline.isCompiling 不存在

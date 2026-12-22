# Unity compile retry must distinguish idle from previous compiler failure

- 日期：2026-12-07
- 现象：Fresh retry stopped before requesting compile because validation required scriptCompilationFailed=False after a first failed native build.
- 根因：The Editor sticky previous-compilation result flag is not isCompiling or isUpdating.
- 处理：Permit prior failed status only on the compile-request path after fixing the source, while requiring it clear for verification and Play.
- 状态：已修正

- 再犯 2026-12-10：S1 编译日志有新 Tundra 成功行，旧 CoPlay 闭包18秒超时；21891最终返回 isCompiling=false。

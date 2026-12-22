# 新表Config测试引用的client DLL缺少正式Cfg类型

- 日期：2026-11-25
- 现象：首次CS0246原因已由resolved-refs.json定位
- 根因：SDK RAR按CandidateAssemblyFiles优先选到Persistence/bin/compat旧同名GameMainLogic，尽管HintPath正确且唯一obj
- 处理：仅调整Config.Tests项目AssemblySearchPaths，让明确HintPath优先；原DLL实际包含八表，旧缺类型判断撤回
- 状态：已修正

- 再犯 2026-11-25：UseCandidateAssemblyFiles=false后最终resolved refs仍选bin/compat副本，测试因副本已更新而通过

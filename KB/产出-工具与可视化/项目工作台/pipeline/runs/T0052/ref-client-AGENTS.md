# X3 客户端 Agent 规范

适用于本仓库 `client/` 的 Unity 2022.3 LTS / C# 9.0 代码与文档。

先遵守根 [AGENTS.md](../AGENTS.md) 与 [CLAUDE.md](../CLAUDE.md) 的全仓规范，再读本目录 [CLAUDE.md](CLAUDE.md) 的客户端业务与框架接入约束。原本位于本文件的 UI/Meta 条款已合并至该业务文档，避免两份实现漂移。

## 唯一编码规范

始终先读共享 [agents-entry.md](../.agents/rules/client/agents-entry.md)。修改 C# 时继续读取五档：

- [语言与结构](../.agents/rules/client/unity-csharp-language.md)
- [框架与工具](../.agents/rules/client/unity-csharp-framework.md)
- [运行与工作流](../.agents/rules/client/unity-csharp-runtime.md)
- [性能与内存](../.agents/rules/client/unity-csharp-performance.md)
- [错误、调试与质量](../.agents/rules/client/unity-csharp-quality.md)

正文统一维护在当前 checkout/worktree 的根 `.agents/rules/client/`；Claude 原生规则仅为相对指针；Codex/Cursor 通过本文件读取共享规则，无需 `client/.codex/rules` 或 `client/.cursor/rules` 副本。无需软链接、机器路径或用户初始化。子目录可追加适用局部上下文；用户及更高优先级指令始终优先。代码职责是清晰、可维护、Clean Code / SOLID / 组件化；重构保持外部行为不变且只触及本次需求范围。工程结构见 [README.md](README.md)。

可脱离 Unity 测试的纯规则放 `Assets/Scripts/Rules/`，约束与测试入口见 [verification](../.agents/skills/verification/SKILL.md) 的「客户端纯规则」。Meta 收发流程（Ntf/Ack、请求中状态、超时、断线重连）用 EditMode 的 `MetaFlowHarness` 测，见同一文件的「客户端 Meta 收发流程」。
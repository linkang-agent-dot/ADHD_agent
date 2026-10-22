# TableProtoGen稀疏worktree缺ProtoGen目录仍返回exit0

- 日期：2026-08-26
- 现象：TableProtoGen已生成C#后因client/Assets/Res/Config/ProtoGen目录不存在抛DirectoryNotFoundException，但外层命令exit code仍为0
- 根因：稀疏worktree未携带运行时所需的空目录骨架，且工具异常未正确传播退出码
- 处理：先补齐ProtoGen目录后重跑，并同时核验日志无Exception与HeroSkin生成字段，不能只看exit code
- 状态：已修正

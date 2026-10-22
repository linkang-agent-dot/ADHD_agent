# 在x3-project子目录执行git对象路径时漏client前缀

- 日期：2026-08-14
- 现象：git rev-parse ref:Assets/...失败并提示实际路径是client/Assets/...。
- 根因：把shell工作目录相对路径误用于git tree对象路径；git对象路径始终相对仓库根。
- 处理：所有git show/rev-parse <ref>:<path>使用client/Assets/...仓库根路径。
- 状态：已修正

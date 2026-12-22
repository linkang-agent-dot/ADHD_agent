# LFS对象目录误按git-common-dir拼接

- 日期：2026-11-19
- 现象：LFS fetch成功后按common/lfs/objects读对象FileNotFound
- 根因：仓库配置了自定义LFS storage，未读取git lfs env的LocalMediaDir
- 处理：从git lfs env解析LocalMediaDir后按oid目录读取，保留SHA256校验
- 状态：已修正

# 全量git diff审计触发LFS clean写缓存耗尽C盘

- 日期：2026-11-02
- 现象：关闭独立Unity后全量git diff/status触发git-lfs clean，在.git/lfs/tmp写入时报磁盘不足；空diff输出不能视为通过
- 根因：将git diff/status当作物理只读，忽略LFS clean过滤器可能写对象与临时缓存；同时导入Library及资产物化消耗C盘
- 处理：源码定向git diff成功exit0；全资产以仅单命令禁clean/process的status读取、cat-file读HEAD指针及流式SHA256对比，零LFS缓存写入，不改全局git配置；另向用户列自有Library保留迁移清单待确认
- 状态：已修正

- 再犯 2026-11-26：R15要求只向D盘写缓存；git diff --check遇LFS字节文件仍调用global lfs.storage=E:/x3-lfs-store并因E空间不足失败。

- 再犯 2026-12-01：R2b 旧快照断言中断，前后 git status 一次一致、另一次不一致

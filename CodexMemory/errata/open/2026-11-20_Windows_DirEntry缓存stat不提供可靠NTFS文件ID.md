# Windows DirEntry缓存stat不提供可靠NTFS文件ID

- 日期：2026-11-20
- 现象：磁盘只读审计中2561个缓存文件811MB被去重成22字节，inode/nlink均0，物理回收估算明显错误；未据此执行删除。
- 根因：直接用os.scandir的DirEntry.stat缓存作NTFS身份，在本机Python3.14返回st_ino/st_dev/st_nlink=0；Path.lstat同一文件返回真实身份和链接数。
- 处理：硬链接统计改为逐文件Path.lstat并拒绝零inode/nlink，重跑审计；不把占位ID用于去重和释放量。删除仍为0。
- 状态：已修正

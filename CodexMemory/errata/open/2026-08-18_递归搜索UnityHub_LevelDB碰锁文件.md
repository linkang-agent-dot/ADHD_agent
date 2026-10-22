# 递归搜索UnityHub LevelDB碰锁文件

- 日期：2026-08-18
- 现象：rg递归扫描UnityHub存储时因LOCK文件被Hub占用而退出1
- 根因：未先排除LevelDB运行时锁文件
- 处理：限定.ldb和.log并显式排除LOCK，零匹配单独看待
- 状态：已修正

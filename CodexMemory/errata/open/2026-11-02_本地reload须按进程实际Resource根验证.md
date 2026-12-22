# 本地reload须按进程实际Resource根验证

- 日期：2026-11-02
- 现象：写三bin镜像并改MD5后ReloadGameServer报成功但0表，dump仍500/1500
- 根因：当前3080进程cwd为server/Resource，Load Table Data使用Assets相对路径；经验四目录没有覆盖真实Resource根
- 处理：核对实际cwd+Load Table Data日志+Resource字节，三bin恢复原备份；仅真实Resource三表按5行叠加及对应MD5，dump确证650/1200后才录真领奖；运行手册补实际根判据
- 状态：已修正

- 再犯 2026-11-21：仅在本窗227候选解出DLL前路径断言失败，未构建/未改原APK

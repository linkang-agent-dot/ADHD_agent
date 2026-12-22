# Reward反解误遍历全部proto字段包含标量CfgCount

- 日期：2026-11-06
- 现象：导表正常返回后，反解helper遍历CReward.DESCRIPTOR的每个字段并迭代，CfgCount是int不可迭代；同时服务重启使原进程回执丢失
- 根因：没有先看Reward.proto实际容器结构，通用遍历假设过宽，退出码落盘又晚于反解
- 处理：只读CReward.Configs.values并断言10目标行；官方子进程returncode在反解前先落盘，保留原日志后只补一次出口验证
- 状态：已修正

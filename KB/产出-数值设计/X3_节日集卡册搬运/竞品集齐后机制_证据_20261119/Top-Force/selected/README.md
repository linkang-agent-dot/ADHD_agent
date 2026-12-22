# 文本语料

- 来源：`Assets/Res/RawData/Language1Conf.bytes` ~ `Language15Conf.bytes`（protobuf，字段名来自热更 DLL GameMsg_cfgraw.dll 的 Language* 类）。
- 共 12900 个键，15 种语言：CN EN TC JP KR DE FR ES PT IT IDN TH PL RU TR。键在 15 张表之间没有重复。
- `lang/<语言>.json`：键 → 原文，原样保留，包括英文等语言里用于断词的软连字符 U+00AD。
- `strings_all.csv`：一键一行，列出全部语言和来源表名；`key_prefix_summary.csv` 按键前缀统计。这两份已去掉 U+00AD。
- `objects.json`：道具（ItemConf）720 条和英雄（CardConf）32 条的名称与描述；`stories.json`：英雄台词/来源 32 条、剧情 PlotConf 329 条、无人机对话 DialogueConf 8 条。
- 文本中的 `<color=...>` 富文本标签原样保留，`{0}` 和 `%s` 占位符未填充。
- 服务器下发的公告、邮件正文、活动文案不在包内，见 TRIAGE.md 的缺口。

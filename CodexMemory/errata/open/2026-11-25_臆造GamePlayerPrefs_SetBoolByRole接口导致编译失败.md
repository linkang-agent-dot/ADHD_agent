# 臆造GamePlayerPrefs SetBoolByRole接口导致编译失败

- 日期：2026-11-25
- 现象：M3全量客户端csc 7794源中1个CS0117，GamePlayerPrefs无SetBoolByRole
- 根因：按GetBoolByRole对称猜setter，未读现役Voyage写入行
- 处理：追现役OnBtnSkipAnimTrigger真实写法后替换，重新冻结全量csc验证
- 状态：已修正

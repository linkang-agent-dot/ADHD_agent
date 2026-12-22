# 钓鱼规则UI｜对齐现役活动

用户指出上一版外观不匹配后，已改为直接复用普通活动真实入口的UIRuleDesc.prefab。原金色标题栏、关闭按钮、黄色页签、正文样式和滚动布局均用该原生组件，没有手拼同款。原UiActivityCommonRules整页样式已停用；此前批准的文案、16语和配置数值保留。

提交`990526ad97c699bb6e5e086c38003e40ead11543`，local/df-20261114，未推送/合MR。4文件：UIRuleDesc支持可选的运行时Pages且保留默认RuleIds路径；UIRuleTabSlotItem支持本地化页签名；RankColumn把规则内容送到原生窗；ActivityLayout把正常Info入口与目标栏统一。

实际源码离线编译0错误；共享Unity新MVID见editor-ready.json。原生实际点击Info→三个页签→滚动到底→关闭→普通活动100812/规则11007→关闭→目标栏再开，通过。原活动配置正文与修改前逐字一致。三个页签截图overview/level/targets，底部数值targets-bottom；参照native-reference与回归existing。连续录屏native-raw.mp4。

本轮只纠正UI外观与两个入口，不修改批准文案、数值或任何服务器。16语在本地继续生效；Google云表OAuth过期待恢复登录的问题仍未解决，不能报成已云同步。用户对新UI的视觉复看待确认。

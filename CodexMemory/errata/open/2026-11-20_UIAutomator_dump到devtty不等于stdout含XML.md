# UIAutomator dump到devtty不等于stdout含XML

- 日期：2026-11-20
- 现象：兼容弹窗ADB复核脚本解析失败，before.xml只有UI hierchary dumped to: /dev/tty，没有XML，未发送输入
- 根因：非PTY adb shell里dump /dev/tty只回状态文本，不应把stdout当完整XML
- 处理：改dump到本人/data/local/tmp唯一命名XML，再exec-out cat读实际XML；保留旧失败输入，使用新revision重试，待验证
- 状态：open

- 再犯 2026-11-20：在自有DXQ工具安装任务里uiautomator dump /dev/tty仅返回完成提示，无XML，辅助确认job失败；未发出点击。

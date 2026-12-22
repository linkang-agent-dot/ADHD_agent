# zipalign不支持-h帮助参数

- 日期：2026-11-21
- 现象：帮助探测-h显示unknown option但已打印真实Usage，未对APK执行修改
- 根因：迁移其他CLI帮助旗标，zipalign只支持-f/-p/-v/-z/-c
- 处理：以其本机Usage为准，签名候选实际zipalign -p 4和-c -p 4均exit0；不再传-h
- 状态：已修正

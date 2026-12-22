# GUI编译证据字段写成log而非path

- 日期：2026-11-20
- 现象：GUI finish额外报build log missing path，报告前置断言失败
- 根因：按SOP描述log语义拼了log键，未按当前check实现使用build.path
- 处理：补build.path指向现有新鲜编译日志；保留真实缺实机的两项阻塞
- 状态：已修正

- 再犯 2026-11-20：finish拒绝build log missing及截图早于源码：误写log键，并把实测后归档副本当待测源码

- 再犯 2026-11-27：R18三组实际CSC均exit0，但Stop报build log missing path。

- 再犯 2026-12-02：离线 CSC 已通过但 GUI finish 未识别 build 证据

- 再犯 2026-12-07：转盘GUI证据登记build.log后check --phase finish报build log: missing path，实机缺失另列

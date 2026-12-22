修复 df 合并前既有的 HeroChat/FishingGame 错误码撞段，解除导表 #1404 的 code_tid #4827 前置失败。

- HeroChat 六个值从1069001~6恢复为dev/master既有1066001~6；钓鱼保持1069。修正段登记注释。
- 根因：10/29的7e2f9cd把聊天迁到1069；之后f156acc已把钓鱼迁1069并明确1066归线上聊天，却未把聊天恢复。原df11→df合并未改这两个文件。
- symbol名称、Text_key、调用方、协议和TSV均不变。官方ScanTID修前复现6重复，修后全量exit0(1716 keys)，六项symbol/value与origin/master完全一致。
- 逐支复查：df11在f00c4172及当前fd320dd8均不含HeroChat模块，官方扫描原本exit0(1701 keys)，无需同步此修复；不向df11新增该模块。

发布：ErrCode为双端共享主程序，服务端需部署更新，客户端DLC；本次不执行环境发布。合入后重跑df导表。

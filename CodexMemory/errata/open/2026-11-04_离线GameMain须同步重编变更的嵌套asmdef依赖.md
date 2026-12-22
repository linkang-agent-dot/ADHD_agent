# 离线GameMain须同步重编变更的嵌套asmdef依赖

- 日期：2026-11-04
- 现象：当前dev GameMain编译7426源仅报LoopScrollRect缺DestroyedItemsRemovedCallback；Framework已重编仍无该成员
- 根因：该类属于Framework根下独立LoopScrollRect.Runtime asmdef，主框架工具会排除它，冻结D盘DLL仍是旧版
- 处理：从同Git tree定向编LoopScrollRect.Runtime，替换离线RSP中该引用后重编GameMain；保留首次失败证据，不改业务源码/主仓
- 状态：已修正

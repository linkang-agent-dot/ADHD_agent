# 第一层兜底错误打开套装弹窗且互动列表hidden被CSS覆盖

- 日期：2026-08-13
- 现象：用户实测从耳语/亲昵切回共饮预览时弹出获取套装弹窗
- 根因：上一版在 n===1 且套装未完成时主动调用 openSetOverlay；同时 .interactions 的 display:flex 可能覆盖 hidden，导致未完成态仍能点击第一层
- 处理：共饮点击永不打开套装弹窗；补 interactions[hidden]{display:none}；按未完成和3/3两条真实路径重新浏览器回归
- 状态：已修正

- 再犯 2026-08-13：修复共饮误弹套装后，互动界面三枚ICON全部消失

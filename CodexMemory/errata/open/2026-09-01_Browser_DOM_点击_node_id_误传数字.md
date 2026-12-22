# Browser DOM 点击 node_id 误传数字

- 日期：2026-09-01
- 现象：dom_cua.click 报 node_id must be a string
- 根因：把 DOM 中显示的数字节点号按 number 传入
- 处理：所有 dom_cua.click 的 node_id 都按字符串传入，并在点击前刷新 DOM
- 状态：已修正

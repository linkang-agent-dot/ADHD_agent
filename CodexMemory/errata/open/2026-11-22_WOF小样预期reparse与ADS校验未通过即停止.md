# WOF小样预期reparse与ADS校验未通过即停止

- 日期：2026-11-22
- 现象：compact C EXE:LZX exit0后逻辑SHA/长度/mtime/ID比较通过，但预期WOF tag及可见DATA stream联合断言失败；尚未执行回退或追加测试
- 根因：WOF存储API观察与预期不一致，需只读核实，不允许用主稀疏stream0推算全省
- 处理：立即停止WOF后续属性修改/批量，不重试技术；保存只读state+所有stream+当前SHA诊断交root，原日志保留
- 状态：已修正

# server_merge_audit依赖接口漂移

- 日期：2026-08-18
- 现象：合并后执行server_merge_audit.py --commit HEAD --no-dingtalk --json，因send_dingtalk模块缺少load_user_map抛AttributeError
- 根因：审计脚本与当前send_dingtalk模块接口不一致，--no-dingtalk仍无条件加载用户映射
- 处理：保留失败证据，不伪报审计通过；先用双亲内容守恒/行列审计和完整导表替代，后续修复脚本时让--no-dingtalk跳过用户映射依赖
- 状态：已修正

- 再犯 2026-08-19：merge_tsv_audit硬编码主仓审到2f3394d7而非当前a2c0d24d；server_merge_audit因send_dingtalk.load_user_map缺失崩溃

# 原批准manifest与派生union的SHA必须分账

- 日期：2026-11-21
- 现象：1564静图接库源预检把derived union的SHA与原批准单69dc直接相等比较，断言失败；尚未apply或发布。
- 根因：复用prepare_ss_manifest_union会追加来源信息并产生新的外层JSON，原批准SHA应核source_manifest_origin而非union外层。
- 处理：两层SHA分别核；proof指向原单，source_SHA保存union自己的落盘hash，逐款原行与原单完全相同；重跑预检PASS。
- 状态：已修正

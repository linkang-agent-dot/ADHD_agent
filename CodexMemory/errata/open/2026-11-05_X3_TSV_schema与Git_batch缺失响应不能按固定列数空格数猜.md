# X3 TSV schema与Git batch缺失响应不能按固定列数空格数猜

- 日期：2026-11-05
- 现象：离线分析初版把中文显示头当English字段头，纠正后严格矩形断言又拦住旧TSV省略尾空单元；另一只读inventory的Git missing路径含空格被错误split判成非blob。均在隔离/分析阶段，未写主仓。
- 根因：对结构化格式沿用固定行号/矩形/空格数假设，没有按真正的schema标记与协议行尾判断。
- 处理：English schema按首格ID动态定位，数据仅补schema范围内尾空格并拒绝非空越界，包含DisplayOrder逐业务字段核；Git cat-file missing按原始响应行尾判断，随后再解析正常OID/type/size。当前权威表分析v2和语义逐字段裁决已明确，不使用初稿。
- 状态：已修正

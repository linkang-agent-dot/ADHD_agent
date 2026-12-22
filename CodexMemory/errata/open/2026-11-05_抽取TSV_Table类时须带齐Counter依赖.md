# 抽取TSV Table类时须带齐Counter依赖

- 日期：2026-11-05
- 现象：复用原始行保留Table类准备时NameError Counter，尚未写配置
- 根因：AST隔离类仅传csv和io，漏带当前类依赖Counter
- 处理：现读类全文确认依赖，注入Counter后重跑；校验通过后才写WT，保留备份
- 状态：已修正

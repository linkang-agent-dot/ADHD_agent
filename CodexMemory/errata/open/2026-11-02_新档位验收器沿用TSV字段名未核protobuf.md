# 新档位验收器沿用TSV字段名未核protobuf

- 日期：2026-11-02
- 现象：只读核验中CRewardCfg无MinNum，值级checker把ActvScore空注释表头误当列1；业务配置未受影响。
- 根因：验证工具新增断言前未核真实protobuf字段与各表注释表头。
- 处理：读取CRewardCfg.DESCRIPTOR和真实表头再修正断言，重跑完整验收。
- 状态：已修正

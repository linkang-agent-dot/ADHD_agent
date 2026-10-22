# DisplayKey 注册名遗漏运行时 DK_ 前缀

- 日期：2026-08-13
- 现象：84 的已注册 DK 被校验误报不存在；Display asset 中 key 为 img_，配置运行时值为 DK_img_
- 根因：直接比较 YAML 原始 key，未按 DisplayKey 运行时命名规则补 DK_ 前缀
- 处理：注册集同时收录原始 key 与 DK_+key，再跑未知DK反例和全量导表
- 状态：已修正

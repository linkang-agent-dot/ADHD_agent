# DisplayKey 注册名遗漏运行时 DK_ 前缀

- 日期：2026-08-13
- 现象：84 的已注册 DK 被校验误报不存在；Display asset 中 key 为 img_，配置运行时值为 DK_img_
- 根因：直接比较 YAML 原始 key，未按 DisplayKey 运行时命名规则补 DK_ 前缀
- 处理：注册集同时收录原始 key 与 DK_+key，再跑未知DK反例和全量导表
- 状态：已修正

- 再犯 2026-08-28：审计YAML的 '- key:' 时 rg 报 unrecognized flag -，Display计数被误判为0

- 再犯 2026-11-19：初版只读扫描把全部DK误判未注册，未作为业务结论交付

- 再犯 2026-12-02：用运行时 DK_np_351 查编辑器 Display 表得到空，引发对照断言。

- 再犯 2026-12-02：圣诞屏蔽的本地完整导表报 1085 DK_ImageBig2 不在 Display_Memory.asset

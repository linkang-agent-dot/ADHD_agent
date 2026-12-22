# MCP读取CMemorialCard时猜测Name成员失败

- 日期：2026-08-12
- 现象：GameCommon.Cfg.CMemorialCard.I(87).Name返回MissingMemberException。
- 根因：未先describe运行时配置类型，TSV列Name在生成类中的成员名不一定保留为Name。
- 处理：先describe CMemorialCard或只读I(87)/ID等已确认成员，再按实际成员名验证。
- 状态：open

- 再犯 2026-08-20：直接执行 CHeroSkin.I(...) 返回 TypeAccessException，MCP 无法解析类型起点。

- 再犯 2026-08-20：describe CHeroSkin返回TypeAccessException无法加载类型

- 再犯 2026-08-27：读取 CActvOnline.I(108201).IsOn 报 MissingMemberException

- 再犯 2026-11-05：rg未列出GiftCoupon TSV后仍按类名猜ActvGiftCoupon__ActvGiftCoupon.tsv，读取失败。

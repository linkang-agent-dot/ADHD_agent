# X3本地配置只换Item和manifest导致ProtoGen混包

- 日期：2026-08-26
- 现象：同步Item.bytes与AllTableDataMd5后，UIHeroSupremeSetPop读取HeroSkin.bytes时报InvalidProtocolBufferException invalid UTF-8，窗口Show后立即关闭
- 根因：把同一次导表的ProtoGen误拆成局部文件覆盖；manifest来自新导表但其余bytes仍是旧批次，配置包内部不一致
- 处理：备份客户端与本地服当前ProtoGen后，必须从同一temp_dev整目录原子同步客户端、Game、Map，再退出Play重载并实机反查关键配置
- 状态：已修正

- 再犯 2026-08-27：用户只要求删除两条废弃 PlayerTitle 配置，我一度连同头衔凭证 Item 和 HeroSkin 三组件引用一起删除，导致开箱套装预览可能从三槽变两槽。

- 再犯 2026-08-31：用 rg -F 'Item.bytes :' 等子串读取 manifest，误命中 ArenaRankReward/其它后缀表，造成 3 个 MD5 假不一致

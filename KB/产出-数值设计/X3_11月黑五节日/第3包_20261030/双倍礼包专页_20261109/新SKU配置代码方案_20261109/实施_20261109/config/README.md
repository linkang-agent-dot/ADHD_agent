# 3740 配置实施交接

配置受众关心：可直接消费的生成类型、19档数值与本地导表结果。

## 结论

2026-11-09，本人WT `C:\x3p-wt-bf-coupon-3740-df-20261109`、分支 `feature/bf-coupon-3740-df-20261109`，基座 `a2ed74bedc5669f8f2e5ee06486f5bf79d0e1aaf`。新增19 Pack、57 Reward、1券Item、6任务、2活动、1组；追加DoNotRechargePoints且保留10000/10001；两张正式映射表分别19行和40行。未新增TimeCycle、未扩大ActivityBoundGiftPackTypes。

## 实际改动

完整文件清单及交接时SHA256见 `file_manifest.json`（46文件）。TSV计10份，自动生成两新配置表proto/bytes/Cfg类及Unity meta，更新7张既有表bytes、16语bytes及对应MD5行。CfgProtoTextEx与既有文件逐字节归一比较一致，未覆盖。原礼包配置行未改。

类型：`CActvGiftCouponPack`/`CActvGiftCouponPackCfg`，字段 `ID OriginalPackID ActivityID CouponItemID Category Family RecommendedOrder CoreItemIDs Sort`；`CActvGiftCouponRDefault`/`CActvGiftCouponRDefaultCfg`，字段 `ID Family RLevel PackID`。映射只用于分类/导航/默认档，奖励发放以Pack.Content为准。券DK统一 `DK_icon_global_GiftCoupon_x2`，专区礼盒DK为UI代理核到的现役 `DK_icon_global_Gift`；DK注册由UI代理负责。

Reward DisplayOrder按组1起递增；任务Order按6至1以适应现役降序显示。42本次key全16语，21条新文本自行翻译、其余复用现成译文。UI横幅中文沿UI代理最新批准输入，船只/海妖术语按拍板词表。

## 验证

有效命令：cwd=`本人WT/gdconfig/Tools/table_exporter`，`python ExportTable.py`，exit0。`export.log`确认InputPath为本人WT/tsv，尾部有protoc编译成功、generate localization bytes success、MD5 values generated；351条未使用import警告，无ERROR或Traceback。

官方 `TableProtoGen.exe --only_gen True --client_path 本人WT/gdconfig/temp_coupon_client` 只用两新proto+CustomMessage生成，exit0，日志 `generate_csharp.log`。UI追加后仅调用 `gen_i18n.GenI18n` 重导多语言，exit0，日志 `i18n_export.log`。`i18n_check.py all --since a2ed74bedc5669f8f2e5ee06486f5bf79d0e1aaf` exit0，日志 `i18n_check.log`。

`validation.json`：19档按现役原Pack→Reward→Item反查价格、核心×2/包装不变；40R档、42key16语、无PENDING。`binary_validation.json`：九张受影响表的客户端bytes用官方生成pb2反序列化通过，映射19/R40、19Pack限1、任务PreTrace1、AO TC0断言通过。25个配置/i18n bytes与导表输出逐字节一致。

## 未决项

未运行Unity/真实购买/服务器与客户端编译，由主代理整合。未commit、未push、未改网络协议或UI资源。`pre_push_check.py --dry-run`因新分支尚无远端ref返回2；它只验证提交ref，主代理统一提交后用显式本地/基准ref再跑。

首次误在WT根执行默认ExportTable，相对输入指向C:\tsv不存在却exit0；不采信该结果，日志 `export_wrongcwd_guard.log`留作诊断，工具在输入检查前创建C:\temp_dev构建目录，未擅自删除。有效导表只认上述正确cwd日志。

## 主对话下一步

统一暂存/提交前重新加入最终Text、16语bytes及MD5（UI最后三语术语修正），按本清单分块提交；主代理完成编译/服务端联调及task-checker整体验收。当前WT和生成临时目录保留。

## 提交后软告警修正

主代理a606aff1569eeee5015eca1649af2eb354e5f4cc提交后的pre-push指出新增21条Text行多于表头列数。只将本次21新行的第28尾空单元格删除，恢复27列，准确移除21个TAB字节；16语字段逐字节相同，旧行未动。工具根因：`i18n_translate.py`的width按全表最长行取值，混合旧数据已有28列。`gen_i18n.py`在无row0语言名的列直接continue，此尾空列不参与导出，bytes无需重导。修复证据=`i18n_tail_fix_evidence.json`，本次未暂存/提交。

## 17:07横幅指令补齐（当前增量）

提交5fb0eed7c937d9818c1319d443cf01df8cfdef38：AO103741.ActvDesc填“黑五专享！限时礼包双倍奖励！”，正式导出key为TXT_ActvOnline_ActvDesc_103741。现有已核16语译文复制到该key，当前合计43个相关key。客户端移除本地ShopDesc覆盖，沿用UIHelper.SetActivityBaseInfo读取AO。ActvDesc由CfgProtoTextEx按ID生成key，不是protobuf字段，因此ActvOnline.bytes保持原字节是正常结果；实际新key和译文在16语bytes中逐一解码核实。

正确WT本地ExportTable新鲜exit0：export_banner.log；7598源/343引用客户端重新编译exit0；增量i18n_check为0ERROR/0INFO；静态48/48。banner_validation.json为本增量证据，原file_manifest.json与13项独立审查保留为原提交冻结证据，不用于冒充这次重新检查。实机仍待共享Unity交接。

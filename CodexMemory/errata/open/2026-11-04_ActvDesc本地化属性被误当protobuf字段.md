# ActvDesc本地化属性被误当protobuf字段

- 日期：2026-11-04
- 现象：反查ActvOnline.bytes时直接访问cfg.ActvDesc触发AttributeError。
- 根因：TXT字段已由CfgProtoTextEx局部类按ID生成key，不在ActvOnline proto序列化字段中；误将TSV字段名等同protobuf属性。
- 处理：先查生成proto及CfgProtoTextEx，再直接解码16份i18n bytes验证目标key与文本；本案84项检查通过，不再猜字段。
- 状态：已修正

- 再犯 2026-11-06：官方导表子进程exit0后，回执脚本读取Reward.DropPara报AttributeError

- 再犯 2026-11-06：bytes核对脚本访问Reward.MinNum报AttributeError，导表本身已exit0

- 再犯 2026-11-09：对tableResInfo.txt直接json.loads报JSONDecodeError；实为一行一个DK。

- 再犯 2026-11-09：3740横幅中文和16语已提交，但AO103741.ActvDesc为空，客户端直接覆写ShopDesc key。

- 再犯 2026-11-11：反读配置bytes时访问Reward.MinNum，实际proto为Num，导致AttributeError

- 再犯 2026-11-12：验证脚本按TSV列名访问ActvDesc，但生成protobuf类没有此字段

- 再犯 2026-11-20：续册R2真实领奖资源正确，但验收断言限时券旧key数量完全相等失败：同cfg和deadline下11变15

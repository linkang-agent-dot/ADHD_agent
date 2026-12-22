# R15 配置 R1 收口

配置冻结5751e695；最终提交eccf2ebcbff65ac519bed2a92b7b2ef4eaff5f21。461条独立审查已完整填写，153条历史检查无缺行。原台账保留首次结论，不覆写成全绿。

本报告服务于本地研发验收；MR保持Draft，不代表生产上线批准。

| 原机检BLOCK | 收口依据 |
|---|---|
| AO-02 | 不适用：Type509即时发货，无期末未领奖励；Condition.GetReward=null/GetTotalSubActivityCount=0；服务端ActivityMeta.SmallRandomWheel真实支付时固定+随机直接Endow。不得盲填101109。 |
| BUG-01 | 153条历史条目已分到4片逐项形成结论；153个独立ID无重复遗漏。未能本地复验的SDK/设备问题仍为未核。 |
| SKIN-01 | 范围排除：全局皮肤视频检查命中的是本活动7种奖励闭包之外的历史皮肤；本轮不改皮肤。 |
| TITLE-04 | 范围排除：82058/82059/82060不在本轮30包/180组奖励闭包。 |
| DK-registration | 已修666ccdf：正式生成的Christmas_icon_1依赖已写tableResInfo；eccf原生实机加载入口正常，不使用旧内存白名单补丁。 |

## 正式上线仍待核

- 主材料正式数值、海妖占位与第6档SKU
- 正式TC/运营排期与节日累充AO关联
- 真实iOS/网页/安卓SDK付费及更新下载/设备适配
- 部分奖池道具完整价值与用途审计

本地运行实证以最终录屏目录的README、server-reconciliation.json、media-verification.json为准；钻石/VIP/GuildGift与主材料分开对账。MailID空不作为延迟结算缺陷，正式数值占位也不擅自改动。

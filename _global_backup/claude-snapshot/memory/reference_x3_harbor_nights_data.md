---
name: reference_x3_harbor_nights_data
description: X3 港湾之夜(感恩节联盟做菜,ActvType504/AO150401)数据口径与监控工具入口
metadata:
  type: reference
---
港湾之夜=跨服联盟上菜(做菜挂酒馆制作 ManufactureMeta→HarborNightsOnCraft)，配置表 ActvHarborNights__*.tsv(ContentID 50401)，5天上菜+2天开席。
- 参与口径: ods_user_asset reason_id='harbor_nights_reward'(change_type=1)；ods_user_activity_result 对504无行。
- 通行证 950401宾客$9.99/950402主桌$19.99/950403升级$9.99，礼包内容空⇒asset无buy_gift行，只能查 ods_user_order(11-23实测订单表当日即可查，非T+1)。
- 工具/首日结论: `KB/产出-数据分析/X3_感恩节_港湾之夜_监控_20261123/`（hn_monitor.py）。
- ☠iGame活动按审批时刻才真正开始：11-23 计划08:00、11:03才批⇒少3h，结束不自动顺延。同理见 [[reference_x3_oap_topup_cumrecharge]]（OAP需手动启用）。

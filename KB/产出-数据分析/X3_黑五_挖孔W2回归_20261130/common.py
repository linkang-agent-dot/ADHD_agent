# -*- coding: utf-8 -*-
"""本案公共口径（换期复跑只改这里）"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
PAYLOAD = r"C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\W2_iGame提单_证据_20261119\03_挖孔宿主_payload.json"
SRV = sorted(json.load(open(PAYLOAD, encoding='utf-8'))[0]['servers'][0])   # 82 服（iGame 单 servers，单组）
W0, W1 = '2026-11-23 08:00:00', '2026-11-30 08:00:00'   # 北京时间；iGame UTC 11-23 00:00 ~ 11-29 23:59:59
PD0, PD1 = '2026-11-22', '2026-11-30'                  # partition_date 粗筛（字符串）
SRV_SQL = ','.join(f"'{s}'" for s in SRV)
FAM = {  # 付费件家族（Pack 反查 + buy_gift 送铲反扫互验，见 口径统一.md §4）
  '直售连锁(ChainPack 859)': [str(x) for x in range(208501, 208508)],
  '成就礼包(AchievePack)': [str(x) for x in range(208511, 208526)],
  '通行证(102278/BP2263)': ['208561', '208562'],
  '锚点直购': [str(x) for x in range(13701, 13706)],
  '存钱罐类': ['208531', '208532', '208533'],
}
MIXED = {'黑五每日礼包P2(混合,送15铲+10罗盘)': [str(x) for x in range(800055, 800060)]}
DIG_IAPS = [i for v in FAM.values() for i in v]
ALL_IAPS = DIG_IAPS + [i for v in MIXED.values() for i in v]
def inlist(xs): return ','.join(f"'{x}'" for x in xs)
ORD = f"""SELECT server_id, user_id, iap_id, pay_price, created_at FROM v1090.ods_user_order
 WHERE partition_date BETWEEN '{PD0}' AND '{PD1}' AND created_at >= TIMESTAMP '{W0}' AND created_at < TIMESTAMP '{W1}'
   AND pay_status=1 AND actual_charge>0 AND server_id IN ({SRV_SQL})"""

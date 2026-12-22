"""X3 黑五 OAP 网页金砖累充回归 · 取数（只读 Datain TRINO_HF）。
用法：python query.py [stage|full] [job ...]
  stage = 阶段版，活动窗截至 2026-11-30 08:00（前 7 天完整）
  full  = 整期，活动窗截至 2026-12-07 08:00（12-07 下午 ETL 补齐后再跑；返利对账建议 12-10 后再跑一次）
窗口参数只在 PARAMS 里改；SQL 模板在 sql/*.sql（{S}{E}{P0}{PD0}{XE} 占位）。结果落 data/<mode>_<job>.json（SQL 文本未变不重跑）。
口径坑（详见 口径统一.md）：
- 网页到账真源 = ods_user_token_money_charge（shop_type='oap', pay_status=1），pay_price = 商品美元标价；ods_user_asset web_charge 只有金砖数。
- web_charge / token_money_charge 混了两类：①OAP 金砖商城（GoldPrice，计累充）②游戏内礼包走网页收银台（WebPrice，到账金砖秒级自动扣掉买包，不计累充）。
  判别：金砖数只在 WebPrice 出现 ⇒ 礼包；只在 GoldPrice 出现 ⇒ 金砖；重叠价位（1050/2100/5250/10500）看同玩家同价 TOKEN 单是否落在 [-60s,+3s]（礼包闭环）。
- ods_user_order 不含网页金砖单；TOKEN 单（pay_channel 63）是花金砖买包，不能和金砖到账重复加。
"""
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
from q import run

MODE = sys.argv[1] if len(sys.argv) > 1 else "stage"
PARAMS = {
    "stage": dict(S="2026-11-23 08:00:00", E="2026-11-30 08:00:00"),
    "full":  dict(S="2026-11-23 08:00:00", E="2026-12-07 08:00:00"),
}[MODE]
PARAMS.update(P0="2026-10-26 08:00:00", PD0="2026-10-25",   # 28 天长基线起点（= 万圣同周期起点，周一）
              XE="2026-12-10 08:00:00")                      # 返利 / 对账拉到数据最新（领邮件才打点）
HERE = os.path.dirname(os.path.abspath(__file__))


def sql(name, **kw):
    return open(os.path.join(HERE, "sql", name + ".sql"), encoding="utf-8").read().format(**PARAMS, **kw)


JOBS = ["web_rows", "iap_daily", "user_win", "rebate_rows", "rlevel", "lifetime", "asset_1700_check"]

if __name__ == "__main__":
    for j in (sys.argv[2:] or JOBS):
        if j == "user_win":   # 人×日分两片，防 50,000 行截断
            for s in (0, 1):
                rows = run(sql(j, SHARD=s), f"{MODE}_{j}_{s}")
                print(f"{j}_{s}", len(rows), "行", "☠截断" if len(rows) >= 50000 else "")
            continue
        rows = run(sql(j), f"{MODE}_{j}")
        print(j, len(rows), "行", "☠截断" if len(rows) >= 50000 else "")

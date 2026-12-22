"""复检补充（11-30）：
a) 两节日 D10~D15 内各活动的开/关/换期（参与口径，按 activityCfgID 首末参与时间，只列首或末落在 D9~D16 的）；
b) 万圣 102 服清单在 D10~D15 的实际存活（登录/下单服数），核停服/合服；
c) 相位对齐敏感性：万圣窗口整体后移 1 天，让「大富翁 P3 第 1 天」落在窗前末日（同黑五：P3 11-25 开 = 窗前末日）。
"""
import json, os
from q import q, HERE
from q7_fetch import LIKE

ACT_WIN = {'bf': ('2026-11-22', '2026-11-30', '2026-11-22 08:00:00', '2026-11-30 08:00:00'),
           'hw': ('2026-10-25', '2026-11-02', '2026-10-25 08:00:00', '2026-11-02 08:00:00')}
PHASE = {'hw_pre_ph': ('2026-10-27 08:00:00', '2026-10-30 08:00:00', '2026-10-27', '2026-10-30'),
         'hw_win_ph': ('2026-10-30 08:00:00', '2026-11-02 08:00:00', '2026-10-30', '2026-11-02')}


def main():
    sets = json.load(open(os.path.join(HERE, 'raw', 'server_sets.json')))
    for k, (p0, p1, a, b) in ACT_WIN.items():
        q(f"""SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, min(created_at) mn, max(created_at) mx, count(DISTINCT user_id) u, count(DISTINCT server_id) srv
          FROM v1090.ods_user_activity WHERE partition_date BETWEEN '{p0}' AND '{p1}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}'
          GROUP BY 1 HAVING count(DISTINCT user_id) >= 50""", f'act_{k}', limit=5000)
    hv = ",".join(f"'{s}'" for s in sets['hw102'])
    q(f"""SELECT 'login' src, server_id, count(DISTINCT user_id) u, min(created_at) mn, max(created_at) mx FROM v1090.ods_user_login
      WHERE partition_date BETWEEN '2026-10-26' AND '2026-11-01' AND created_at>=TIMESTAMP '2026-10-26 08:00:00' AND created_at<TIMESTAMP '2026-11-01 08:00:00'
      AND server_id IN ({hv}) GROUP BY 2""", 'hw102_alive', limit=5000)
    v = ",".join(f"('{p}',{lp})" for p, lp in LIKE)
    sel = []
    for w, (a, b, p0, p1) in PHASE.items():
        sel.append(f"""SELECT '{w}' wk,
          (SELECT count(DISTINCT user_id) FROM v1090.ods_user_order WHERE partition_date BETWEEN '{p0}' AND '{p1}' AND pay_status=1 AND actual_charge>0
             AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}' AND server_id IN ({hv})) payers,
          count(DISTINCT o.user_id) buyers, sum(o.pay_price) rev
          FROM v1090.ods_user_order o JOIN (VALUES {v}) AS s(pack,lp) ON o.iap_id=s.pack
          WHERE o.partition_date BETWEEN '{p0}' AND '{p1}' AND o.pay_status=1 AND o.actual_charge>0
            AND o.created_at>=TIMESTAMP '{a}' AND o.created_at<TIMESTAMP '{b}' AND o.server_id IN ({hv})""")
    q(" UNION ALL ".join(sel), 'hw_like8_phase')


if __name__ == '__main__':
    main()

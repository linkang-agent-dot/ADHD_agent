# -*- coding: utf-8 -*-
r"""三期前两日玩法道具（弹珠 1214+1217 / 钥匙 1226）获得来源，按人分类 → free_raw.json
分类（reason_id × reason_sub_id，探测见 free_probe.json）：
- paid_direct = buy_gift 且 sub ∈ 付费连锁/锚点
- paid_daily  = buy_gift 且 sub ∈ 该期每日礼包
- bp_track    = activity_bp_fund_reward（星光个人轨）/ activity_battle_pass_score_reward（福箱通行证轨）——免费轨+付费轨混在一起，按买没买通行证拆
- box_item    = use_item / use_item_reward_box（开道具箱，来源混合）
- signin      = activity_reward 且 change_count=1（节日签到每日 1 个；配置 Reward 62907 弹珠 / 62903 钥匙）
- recharge    = activity_reward 且 change_count>=RMIN（累充档 + 弹珠段每日充值任务：付费带出；弹珠 RMIN=2，钥匙 RMIN=20，周年累充 60150-59）
- free        = 其余全部（任务 activity_reward、免费连锁档 buy_free_gift / 免费档 buy_gift、全服基金 bp_fund_server_reward、
                福利关 actv_marble_cave_reward、拜访兑换、集市兑换、iGame 补发、许愿池、未领补发…）
用法：在 C:\ADHD_agent\skills\x3-festival-monitor 下 python <本文件>
"""
import sys, io, json, os, datetime as dt
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
H = os.path.dirname(os.path.abspath(__file__))
P = {
 "周年弹珠": dict(rmin=2, paid=[231602,231604,231606,231608,231610,231612,13045,13046,13047,13048,13049], daily=[800025,800026,800027,800028,800029]),
 "万圣弹珠": dict(rmin=2, paid=[212102,212104,212106,212108,212110,212112,130096,130097,130098,130099,130100], daily=[800045,800046,800047,800048,800049]),
 "周年福箱池2": dict(rmin=20, paid=[211110,211112,211114,211116,211118,211120,130063,130064,130065,130066,130067], daily=[800020,800021,800022,800023,800024]),
}
raw = json.load(open(os.path.join(H, "q2d_raw.json"), encoding="utf-8"))
ids = lambda l: ",".join(f"'{x}'" for x in l)
out = {}
for n, c in P.items():
    p = raw[n]; A_, B_ = p["win"]; a = A_[:10]; b = (dt.date.fromisoformat(B_[:10]) + dt.timedelta(days=1)).isoformat()
    cat = (f"CASE WHEN reason_id='buy_gift' AND reason_sub_id IN ({ids(c['paid'])}) THEN 'paid_direct' "
           f"WHEN reason_id='buy_gift' AND reason_sub_id IN ({ids(c['daily'])}) THEN 'paid_daily' "
           f"WHEN reason_id IN ('activity_bp_fund_reward','activity_battle_pass_score_reward') THEN 'bp_track' "
           f"WHEN reason_id IN ('use_item','use_item_reward_box') THEN 'box_item' "
           f"WHEN reason_id='activity_reward' AND change_count=1 THEN 'signin' "
           f"WHEN reason_id='activity_reward' AND change_count>={c['rmin']} THEN 'recharge' ELSE 'free' END")
    r = execute_sql(f"""SELECT user_id, max(server_id) sid,
      sum(CASE WHEN {cat}='paid_direct' THEN change_count ELSE 0 END) paid_direct,
      sum(CASE WHEN {cat}='paid_daily' THEN change_count ELSE 0 END) paid_daily,
      sum(CASE WHEN {cat}='bp_track' THEN change_count ELSE 0 END) bp_track,
      sum(CASE WHEN {cat}='box_item' THEN change_count ELSE 0 END) box_item,
      sum(CASE WHEN {cat}='signin' THEN change_count ELSE 0 END) signin,
      sum(CASE WHEN {cat}='recharge' THEN change_count ELSE 0 END) recharge,
      sum(CASE WHEN {cat}='free' THEN change_count ELSE 0 END) free
      FROM v1090.ods_user_asset WHERE partition_date BETWEEN '{a}' AND '{b}' AND (created_at - INTERVAL '8' HOUR) >= TIMESTAMP '{A_}'
      AND (created_at - INTERVAL '8' HOUR) < TIMESTAMP '{B_}' AND TRY_CAST(server_id AS INTEGER) IN ({p['srv']})
      AND asset_id IN ({ids(p['items'])}) AND change_type='1' GROUP BY 1""", "TRINO_HF")
    if r is None or len(r) >= 50000: raise SystemExit(f"{n} 查询失败或命中 5 万行上限")
    out[n] = r; print(n, len(r), file=sys.stderr)
json.dump(out, open(os.path.join(H, "free_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
print("ok")

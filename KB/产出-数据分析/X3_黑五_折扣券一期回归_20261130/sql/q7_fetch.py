"""万圣同周期：同 ID 同价 8 个 SKU（罗盘 207104~112 + 珍宝罐 280002/4/5）逐窗 × 服段；挖孔 2085xx 的代理（万圣弹弹乐 212102~110）只出数不进主口径。"""
import json, os
from q import q, HERE
from q6_fetch import WINS

LIKE = [('207104', 4.99), ('207106', 9.99), ('207108', 19.99), ('207110', 49.99), ('207112', 99.99),
        ('280002', 19.99), ('280004', 49.99), ('280005', 99.99)]
PROXY_DIG = [('212102', 4.99), ('212104', 9.99), ('212106', 19.99), ('212108', 49.99), ('212110', 99.99)]


def main():
    sets = json.load(open(os.path.join(HERE, 'raw', 'server_sets.json')))
    plan = [('bf_win', 'bf82'), ('bf_pre', 'bf82'), ('hw_win', 'hw102'), ('hw_pre', 'hw102'),
            ('bf_win', 'common'), ('bf_pre', 'common'), ('hw_win', 'common'), ('hw_pre', 'common')]
    for name, skus in [('like8', LIKE), ('proxy_dig', PROXY_DIG)]:
        v = ",".join(f"('{p}',{lp})" for p, lp in skus)
        sel = []
        for w, ss in plan:
            a, b, p0, p1 = WINS[w]
            sv = ",".join(f"'{s}'" for s in sets[ss])
            sel.append(f"""SELECT '{w}' wk, '{ss}' ss, count(DISTINCT o.user_id) buyers, count(*) orders, sum(o.pay_price) rev, sum(s.lp) listval,
                sum(CASE WHEN o.pay_price < s.lp-0.01 THEN s.lp-o.pay_price ELSE 0 END) give
              FROM v1090.ods_user_order o JOIN (VALUES {v}) AS s(pack,lp) ON o.iap_id=s.pack
              WHERE o.partition_date BETWEEN '{p0}' AND '{p1}' AND o.pay_status=1 AND o.actual_charge>0
                AND o.created_at>=TIMESTAMP '{a}' AND o.created_at<TIMESTAMP '{b}' AND o.server_id IN ({sv})""")
        q(" UNION ALL ".join(sel), f'hw_{name}')


if __name__ == '__main__':
    main()

"""节日累充白名单核对：节日里在卖的付费礼包，有没有都计入累充。

用法：
  python x3_recharge_whitelist_audit.py --keyword 万圣 [--groups 149,172] [--extra-ao 106109,106110,108204] [--ref origin/dev_festival]

做什么：
  1. 找节日活动行（列1 / 活动名含关键字，或 GroupId 在 --groups 里，或 --extra-ao）。
  2. 其中 ActvType=5 的是累充：查 ActvTask 是不是 TaskType 902、Parameter1=ContentID（不是就玩家充钱进度不动）。
  3. 收集「节日在卖的付费礼包」：节日活动的 ChainPackID 链里的礼包 + 活动 ContentID 能在 ActvBpFund 找到的付费票
     + 礼包备注（第 3 列）含关键字的礼包；只算付费的（第 7 列价格或第 8 列 PackPrice 非空）。
  4. 对每个累充打印：白名单缺了哪些、白名单里有哪些不存在的礼包。

☠ 判读：
  - 「缺」不一定都要补：没有入口引用的礼包（如没接上的锚点）、页签没开的商城包，补不补看是否真的在售。
  - 白名单里多出来的「非节日名」礼包常是有意共用的（罗盘锚点、存钱罐、许愿池），别当错。
  - 复用上个节日的内容时，顺带看礼包第 36 列显示名有没有上个节日的字样。
首用：2026-10-14 万圣（!3672 补了星光集结票 + 猜酒杯成就礼包）。
"""
import argparse
import csv
import io
import subprocess
import sys

REPO = 'C:/x3-project'


def table(ref, name):
    raw = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:gdconfig/tsv/{name}.tsv'], capture_output=True).stdout
    return list(csv.reader(io.StringIO(raw.decode('utf-8', 'replace'), newline=''), delimiter='\t'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--keyword', required=True)
    ap.add_argument('--groups', default='')
    ap.add_argument('--extra-ao', default='')
    ap.add_argument('--ref', default='origin/dev_festival')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    subprocess.run(['git', '-C', REPO, 'fetch', '-q', 'origin'], capture_output=True)

    A = table(a.ref, 'ActvOnline__ActvOnline')
    H = [r for r in A[:10] if 'GroupId' in r][0]
    ix = {n: H.index(n) for n in ('ContentID', 'ActvType', 'ChainPackID', 'GroupId', 'RechargePointPackWhitelist', 'ActvName')}
    groups = set(x for x in a.groups.split(',') if x)
    extra = set(x for x in a.extra_ao.split(',') if x)
    fest = [r for r in A if len(r) > ix['RechargePointPackWhitelist'] and r[0].isdigit()
            and (a.keyword in r[1] or a.keyword in r[ix['ActvName']] or r[ix['GroupId']] in groups or r[0] in extra)]

    P = {r[0]: r for r in table(a.ref, 'Pack__Pack') if r and r[0].isdigit()}
    paid = lambda p: p in P and (P[p][6] not in ('', '0') or P[p][7] not in ('', '0'))
    CP = {r[0]: r for r in table(a.ref, 'Pack__ChainPack') if r and r[0].isdigit()}
    BF = {r[0]: r for r in table(a.ref, 'ActvBpFund__ActvBpFund') if r and r[0].isdigit()}

    selling = {}
    for r in fest:
        c = r[ix['ChainPackID']]
        if c in CP:
            for p in CP[c][4].split('|'):
                if paid(p):
                    selling[p] = f'链{c}'
        if r[ix['ActvType']] == '82' and r[ix['ContentID']] in BF:
            for p in BF[r[ix['ContentID']]][2].split('|'):
                if paid(p):
                    selling[p] = f'BpFund{r[ix["ContentID"]]}'
    for p, row in P.items():
        if paid(p) and a.keyword in row[2]:
            selling.setdefault(p, '名含关键字')

    T = table(a.ref, 'ActvTask__ActvTask')
    rech = [r for r in fest if r[ix['ActvType']] == '5']
    print(f'节日活动 {len(fest)} 行，累充 {len(rech)} 个，节日在卖付费礼包 {len(selling)} 个\n')
    for r in rech:
        c = r[ix['ContentID']]
        ts = [t for t in T if len(t) > 8 and t[2] == c]
        bad = [t[0] for t in ts if t[3] != '902' or t[5] != c]
        wl = set(x for x in r[ix['RechargePointPackWhitelist']].split('|') if x)
        miss = sorted(set(selling) - wl, key=int)
        ghost = sorted(x for x in wl if x not in P)
        print(f'== {r[0]} {r[ix["ActvName"]]} content={c} 档位{len(ts)} 任务异常={bad or "无"} 白名单{len(wl)} 缺{len(miss)} 不存在{ghost or "无"}')
        for m in miss:
            print(f'     缺 {m} {P[m][2][:28]} 价={P[m][6] or "PP" + P[m][7]} 来源={selling[m]}')


if __name__ == '__main__':
    main()

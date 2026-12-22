# -*- coding: utf-8 -*-
"""公会远航赛 升降段全链路细测（10-16 用户要求：逐级升降 + 最高级/最低级边界 + 不满 6 盟冻结）。
做法：每轮先用测试 GM GMGuildRegattaSetLeague 把 13 个盟（我方 + 12 个机器人）摆到指定段位 → 下掉旧期、部署新期 →
我方撕票（机器人自动报名）→ 立即分组 → 按设计加公会分 → 立即结算 → 逐盟核对「段位 a->b」与预期。
用法：python 升降段全链路_20261016.py 1|2|3|4|5|all
规则（ActvGuildRegattaLeague）：
  青铜 升=分≥40000 不降 · 白银 升=前4且≥55000 降=倒数2且≤15000 · 黄金 升=前2且≥65000 降=倒数4且≤20000
  史诗 升=前2且≥75000 降=倒数2且≤25000 · 传说 不升 降=倒数2且≤30000 · 白银起组<6 整组不升不降，0 分一律降（无下段不动）
前置：本地服 3080/Center 65 跑着带 GMGuildRegattaSetLeague 的 Hotfix；Unity Play 登录 30978；109401 本地 IsOn=1。
"""
import os, re, subprocess, sys, time

T = r'C:\ADHD_agent\KB\方法论\tools'
GM = os.path.join(T, 'x3_gm.py')
OURS, OUR_UID = 7689005669929713665, 30978
RUNCS = r'C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\b0076eba-e325-434c-a314-a103b9bbb2fb\scratchpad\run_cs.py'
LOG = r'C:\ADHD_agent\KB\产出-数值设计\X3_联盟总动员\升降段细测_20261016_log.md'
NAME = {1: '青铜', 2: '白银', 3: '黄金', 4: '史诗', 5: '传说'}


def gm(args, csid=False, wait=10):
    cmd = [sys.executable, GM] + (['--csid', '65'] if csid else ['--sid', '3080']) + ['--wait', str(wait)] + list(args)
    return subprocess.run(cmd, capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8')).stdout.decode('utf-8', 'replace')


def pick(out, key):
    return next((l.strip() for l in out.splitlines() if key in l), '<无回包: %s>' % out.strip()[-160:])


CACHE = LOG + '.robots.json'


def unions():
    import json
    rb = []
    for _ in range(4):   # telnet 偶发丢回包（日志显示收到命令但没回）⇒ 重试，仍拿不到就用上次缓存
        rb = [(int(u), int(m)) for u, m in re.findall(r'unionID=(\d+).*?memberIDs=\[(\d+)', gm(['!gm GMListRobotUnions'], wait=20))]
        if len(rb) == 12:
            json.dump(rb, open(CACHE, 'w'))
            break
        time.sleep(5)
    else:
        rb = [tuple(x) for x in json.load(open(CACHE))]
        print('⚠️ GMListRobotUnions 无回包，用缓存名单', flush=True)
    assert len(rb) == 12, rb
    return [(OURS, OUR_UID)] + rb   # 下标 0=我方，1..12=机器人


def retry(args, ok, n=3, **kw):
    r = ''
    for _ in range(n):   # telnet 偶发丢回包（命令其实执行了），重发同一条幂等命令即可
        r = gm(args, **kw)
        if ok(r):
            return r
        time.sleep(3)
    raise AssertionError(r)


def set_leagues(us, leagues):
    # 一次 telnet 连接串发 13 条（每条单独连要 6~10s）；没回包的那几条再单独补发（设段位幂等）
    cmds = ['!gm @%d GMGuildRegattaSetLeague %d' % (m, lv) for (u, m), lv in zip(us, leagues)]
    out = gm(cmds, wait=40)
    for (u, m), lv in zip(us, leagues):
        if 'union %d line1:' % u not in out or not re.search(r'union %d line1:\d+->%d' % (u, lv), out):
            retry(['!gm @%d GMGuildRegattaSetLeague %d' % (m, lv)], lambda r, lv=lv: '->%d' % lv in r)


def new_period():
    gm(['!gm GMRemoveCrossServerActivityByCfgId 109401'], csid=True)
    gm(['!gm GMDeployAsArkByCfgId 109401 7200 3080'], csid=True)
    aid = int(re.search(r'id:(\d+)', gm(['!gm @%d GMPrintServerActivityByCfgId 109401' % OUR_UID])).group(1))
    p = os.path.join(os.path.dirname(RUNCS), '_join_tmp.cs')
    open(p, 'w', encoding='utf-8').write('Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReqGuildRegattaJoin(%dL);return "join";' % aid)
    subprocess.run([sys.executable, RUNCS, p], capture_output=True)
    time.sleep(4)
    m = pick(gm(['!gm GMGuildRegattaMatch %d' % aid], csid=True), 'match')
    return aid, m


def add(m, score):
    if score > 0:
        r = gm(['!gm @%d GMGuildRegattaAddUnionScore %d' % (m, score)])
        if not re.search(r'err=0 add=%d' % score, r):
            if 'err=' in r:
                raise AssertionError(r)
            print('⚠️ 加分无回包（不重发，免得加两次）@%d %d' % (m, score), flush=True)


# 每轮：13 个盟的 (段位, 分数, 预期 up/stay/down/None=不判)
ROUNDS = {
    1: ('白银 7 盟 + 青铜 6 盟', [
        (2, 70000, 'up'), (2, 60000, 'up'), (2, 55000, 'up'), (2, 54999, 'stay'), (2, 30000, 'stay'), (2, 16000, 'stay'), (2, 15000, 'down'),
        (1, 50000, 'up'), (1, 40000, 'up'), (1, 39999, 'stay'), (1, 20000, 'stay'), (1, 1, 'stay'), (1, 0, 'stay')]),
    2: ('黄金 8 盟', [
        (3, 90000, 'up'), (3, 65000, 'up'), (3, 64000, 'stay'), (3, 30000, 'stay'), (3, 25000, 'stay'), (3, 20000, 'down'), (3, 10000, 'down'), (3, 0, 'down'),
        (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None)]),
    3: ('史诗 6 盟', [
        (4, 90000, 'up'), (4, 80000, 'up'), (4, 76000, 'stay'), (4, 50000, 'stay'), (4, 26000, 'stay'), (4, 25000, 'down'),
        (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None)]),
    4: ('传说 6 盟（最高段）', [
        (5, 200000, 'stay'), (5, 150000, 'stay'), (5, 80000, 'stay'), (5, 50000, 'stay'), (5, 30001, 'stay'), (5, 30000, 'down'),
        (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None)]),
    5: ('不满 6 盟冻结：黄金 5 盟 + 传说 3 盟', [
        (3, 99000, 'stay'), (3, 70000, 'stay'), (3, 10000, 'stay'), (3, 1, 'stay'), (3, 0, 'down'),
        (5, 99000, 'stay'), (5, 10, 'stay'), (5, 0, 'down'),
        (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None), (1, 1000, None)]),
}


def run(n):
    title, plan = ROUNDS[n]
    us = unions()
    set_leagues(us, [p[0] for p in plan])
    aid, match = new_period()
    for (u, m), (lv, sc, exp) in zip(us, plan):
        add(m, sc)
    time.sleep(3)
    groups = pick(gm(['!gm GMGuildRegattaGroups %d' % aid], csid=True), 'stage:')
    st = pick(gm(['!gm GMGuildRegattaSettle %d' % aid], csid=True, wait=15), 'settled:')
    res = {int(u): (int(a), int(b), int(r), int(s)) for u, a, b, r, s in re.findall(r'(\d+):(\d+)->(\d+)#(\d+)\((\d+)\)', st)}
    lines, ok = ['activityId=%d' % aid, match, '分组: ' + groups], True
    for i, ((u, m), (lv, sc, exp)) in enumerate(zip(us, plan)):
        if u not in res:
            lines.append('❌ #%d union %d 未出现在结算结果（预期段位 %s 分 %d）' % (i, u, NAME[lv], sc))
            ok &= exp is None
            continue
        a, b, r, s = res[u]
        got = 'up' if b > a else 'down' if b < a else 'stay'
        if exp is None:
            continue
        good = got == exp and a == lv and s == sc
        ok &= good
        lines.append('%s #%d %s 组内第%d 分=%d：%s→%s（%s，预期 %s）%s' % ('✅' if good else '❌', i, NAME.get(a, a), r, s, NAME.get(a, a), NAME.get(b, b), got, exp,
                                                              '' if (a == lv and s == sc) else ' ⚠️起始段位/分数与设计不符'))
    lines.append('结算原文: ' + st)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write('\n### 全链路第 %d 轮：%s —— %s（%s）\n' % (n, title, '全部符合预期' if ok else '有不符', time.strftime('%m-%d %H:%M')))
        f.writelines('- %s\n' % l for l in lines)
    print('第 %d 轮 %s：%s' % (n, title, '全部符合预期' if ok else '有不符'))
    print('\n'.join(lines))
    return ok


if __name__ == '__main__':
    arg = sys.argv[1]
    for n in (ROUNDS if arg == 'all' else [int(arg)]):
        run(n)


def add_many(pairs):
    """[(会员uid, 分数)] 一次连接连发加公会分；没回包的只告警不重发（加分不幂等）。"""
    cmds = ['!gm @%d GMGuildRegattaAddUnionScore %d' % (m, s) for m, s in pairs if s > 0]
    if not cmds:
        return
    out = gm(cmds, wait=40)
    got = len(re.findall(r'err=0 add=\d+', out))
    if got < len(cmds):
        print('⚠️ 加分回包 %d/%d（缺的不重发）' % (got, len(cmds)), flush=True)

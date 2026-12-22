# -*- coding: utf-8 -*-
"""公会远航赛 升降段细测（10-16）：本地服 3080 / Center 65，机器人公会（本服上限 12）+ 测试号 30978 的公会。
每轮：下掉旧期 → 部署新期 → 测试号撕票（机器人自动报名）→ 立即分组 → 按设计给各盟加分 → 看分组 → 立即结算 → 打印「段位 a->b #名次(分)」。
用法：python 升降段细测_20261016.py A|B|C        （轮次见 KB 17_ 末节「10-16 升降段细测」）
依赖 Unity Play 已登录 30978（撕票走客户端请求）。
规则（ActvGuildRegattaLeague）：青铜 升=分≥40000(名次不限) 不降；白银 升=前4且≥55000 降=倒数2且≤15000 组≥6；黄金 升=前2且≥65000 降=倒数4且≤20000 组≥6；0 分一律降（无下段则不动）；组<GroupMin 整组不升不降（0 分照样降）。
"""
import json, os, re, subprocess, sys, time

T = r'C:\ADHD_agent\KB\方法论\tools'
GM = os.path.join(T, 'x3_gm.py')
OURS = 7689005669929713665
OUR_UID = 30978
RUNCS = r'C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\b0076eba-e325-434c-a314-a103b9bbb2fb\scratchpad\run_cs.py'
OUT = r'C:\ADHD_agent\KB\产出-数值设计\X3_联盟总动员\升降段细测_20261016_log.md'


def gm(args, csid=False, wait=10):
    cmd = [sys.executable, GM] + (['--csid', '65'] if csid else ['--sid', '3080']) + ['--wait', str(wait)] + list(args)
    r = subprocess.run(cmd, capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    return r.stdout.decode('utf-8', 'replace')


def robots():
    out = gm(['!gm GMListRobotUnions'])
    return [(int(u), int(m)) for u, m in re.findall(r'unionID=(\d+).*?memberIDs=\[(\d+)', out)]


def new_period():
    gm(['!gm GMRemoveCrossServerActivityByCfgId 109401'], csid=True)
    gm(['!gm GMDeployAsArkByCfgId 109401 7200 3080'], csid=True)
    aid = int(re.search(r'id:(\d+)', gm(['!gm @%d GMPrintServerActivityByCfgId 109401' % OUR_UID])).group(1))
    code = 'Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReqGuildRegattaJoin(%dL);return "join";' % aid
    p = os.path.join(os.path.dirname(RUNCS), '_join_tmp.cs')
    open(p, 'w', encoding='utf-8').write(code)
    subprocess.run([sys.executable, RUNCS, p], capture_output=True)
    time.sleep(3)
    print(_pick(gm(['!gm GMGuildRegattaMatch %d' % aid], csid=True), 'match'))
    return aid


def add(uid, score):
    if score > 0:
        r = gm(['!gm @%d GMGuildRegattaAddUnionScore %d' % (uid, score)])
        assert 'err=0' in r, r


def _pick(out, key):
    return next((l.strip() for l in out.splitlines() if key in l), '<无回包: %s>' % out.strip()[-200:])


def groups(aid):
    return _pick(gm(['!gm GMGuildRegattaGroups %d' % aid], csid=True), 'stage:')


def settle(aid):
    return _pick(gm(['!gm GMGuildRegattaSettle %d' % aid], csid=True, wait=15), 'settled:')


def log(title, lines):
    with open(OUT, 'a', encoding='utf-8') as f:
        f.write('\n### %s（%s）\n' % (title, time.strftime('%m-%d %H:%M')))
        for l in lines:
            f.write('- %s\n' % l)
    print('\n'.join([title] + lines))


def run(round_name, plan):
    """plan: [(unionId, memberUid, score, 预期)]"""
    aid = new_period()
    g0 = groups(aid)
    for u, m, sc, _ in plan:
        add(m, sc)
    time.sleep(3)
    g1 = groups(aid)
    st = settle(aid)
    res = {int(u): (a, b, r, s) for u, a, b, r, s in re.findall(r'(\d+):(\d+)->(\d+)#(\d+)\((\d+)\)', st)}
    lines = ['activityId=%d' % aid, '分组: ' + g1]
    ok = True
    for u, m, sc, exp in plan:
        a, b, r, s = res.get(u, ('?', '?', '?', '?'))
        got = '?' if a == '?' else 'up' if int(b) > int(a) else 'down' if int(b) < int(a) else 'stay'
        mark = '✅' if got == exp else '❌'
        ok &= got == exp
        lines.append('%s union %d 分=%s 名次=%s 段位 %s->%s 预期 %s' % (mark, u, s, r, a, b, exp))
    lines.append('结算原文: ' + st)
    log('第 %s 轮 %s' % (round_name, '全部符合预期' if ok else '有不符'), lines)
    return res


if __name__ == '__main__':
    rb = robots()
    assert len(rb) >= 12, rb
    R = sys.argv[1]
    if R == 'A':   # 12 个机器人都在青铜组：9 个升（含正好 40000）、39999 不升、两个 0 分不动
        sc = [49000, 48000, 47000, 46000, 45000, 44000, 43000, 42000, 40000, 39999, 0, 0]
        exp = ['up'] * 9 + ['stay'] * 3
        plan = [(u, m, s, e) for (u, m), s, e in zip(rb[:12], sc, exp)]
        plan.append((OURS, OUR_UID, 30000, 'stay'))   # 我们单独在白银组（1 盟 < 6 冻结），有分不动；0 分会被降，所以给分
        json.dump({'silver': [u for (u, m), e in zip(rb[:12], exp) if e == 'up']}, open(OUT + '.state.json', 'w'))
        run('A（青铜 12 盟）', plan)
    elif R == 'B':  # 白银 10 盟：我们 + A 轮升上来的 9 个
        silver = json.load(open(OUT + '.state.json'))['silver']
        mem = dict(rb)
        sc = [70000, 60000, 55000, 54999, 50000, 40000, 30000, 20000, 16000, 15000]
        exp = ['up', 'up', 'up', 'stay', 'stay', 'stay', 'stay', 'stay', 'stay', 'down']
        ids = [(OURS, OUR_UID)] + [(u, mem[u]) for u in silver]
        plan = [(u, m, s, e) for (u, m), s, e in zip(ids, sc, exp)]
        json.dump({'silver': silver, 'gold': [u for (u, m), e in zip(ids, exp) if e == 'up']}, open(OUT + '.state.json', 'w'))
        if len(sys.argv) > 2 and sys.argv[2] == 'noshot':
            run('B（白银 10 盟）', plan)
        else:
            aid = new_period()
            for u, m, s, e in plan:
                add(m, s)
            print('B 轮已加分，activityId=%d；截完主界面后执行：python 升降段细测_20261016.py Bsettle %d' % (aid, aid))
            json.dump({'silver': silver, 'gold': [u for (u, m), e in zip(ids, exp) if e == 'up'], 'B': [[u, m, s, e] for u, m, s, e in plan], 'aidB': aid}, open(OUT + '.state.json', 'w'))
    elif R == 'Bsettle':
        st = json.load(open(OUT + '.state.json'))
        aid = st['aidB']
        res_line = settle(aid)
        res = {int(u): (a, b, r, s) for u, a, b, r, s in re.findall(r'(\d+):(\d+)->(\d+)#(\d+)\((\d+)\)', res_line)}
        lines = ['activityId=%d' % aid, '分组: ' + groups(aid)]
        ok = True
        for u, m, s0, exp in st['B']:
            a, b, r, s = res.get(u, ('?', '?', '?', '?'))
            got = '?' if a == '?' else 'up' if int(b) > int(a) else 'down' if int(b) < int(a) else 'stay'
            ok &= got == exp
            lines.append('%s union %d 分=%s 名次=%s 段位 %s->%s 预期 %s' % ('✅' if got == exp else '❌', u, s, r, a, b, exp))
        lines.append('结算原文: ' + res_line)
        log('第 B 轮（白银 10 盟）%s' % ('全部符合预期' if ok else '有不符'), lines)
    elif R == 'C':  # 下一期：看分组；黄金组 3 盟 < 6 整组冻结，给其中一个 0 分验证照样降
        st = json.load(open(OUT + '.state.json'))
        mem = dict(rb + [(OURS, OUR_UID)])
        gold = st['gold']
        sc = [80000, 70000, 0]
        exp = ['stay', 'stay', 'down']
        plan = [(u, mem[u], s, e) for u, s, e in zip(gold, sc, exp)]
        run('C（黄金 3 盟，不满 6 冻结）', plan)

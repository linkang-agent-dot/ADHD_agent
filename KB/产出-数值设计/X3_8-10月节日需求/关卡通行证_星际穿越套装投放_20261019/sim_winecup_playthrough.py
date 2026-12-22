# -*- coding: utf-8 -*-
"""猜酒杯 100 关模拟玩家实录（用户 10-20：「跑个每一关的录屏，模拟一下一个玩家的整个游玩流程，包括这关用了多少代币，
对应多少钱可以在右侧说明，包括得到的奖励，结合 BP 和累充一起搞一轮」）。

打法（不看答案）：每轮给还没猜对的杯各倒一种「这杯没试过、也没被别的杯锁住」的酒；5 杯及以上的关有放大镜就先揭（最多揭到剩 1 杯）。
券不够就按顺序付费：已解锁未买的成就礼包档（便宜的先）→ 酒窖通行证高级+至尊 → 朗姆酒券补给礼包（$4.99→$99.99，$99.99 限 10 次）。
本地服购买直接到账并计入充值，所以万圣累充（100651）/ 星际挚礼（100662）/ 通行证 / 星际争霸积分档 都按真实进度每关领取。
免费来源：活动期挂机/补给站兑换按券经济模型 v1 口径（150 券 + 10 放大镜）开场一次性发放，其余全是游戏内真实产出。

usage: python sim_winecup_playthrough.py <raw.mp4> <out.mp4> <x> <y> <w> <h> <Unity 窗口标题> [最多关数]
前提：Unity 在 Play、已登录；先跑 reset（本脚本 --reset 只做 GM 重置不录屏）。
"""
import io, json, os, re, subprocess, sys, time
sys.path.insert(0, r'C:/ADHD_agent/KB/方法论/tools')
import x3_review_rec as rr
import x3_review_video as rv
from PIL import Image

B = r'C:/ADHD_agent/KB/方法论/tools/unity_bridge.py'
GM = r'C:/ADHD_agent/KB/方法论/tools/x3_gm.py'
TSV = r'C:/x3p-wt-rankcfg/gdconfig/tsv/'
UID, SID = 30978, 3080
WC, BP, RANK, CUM_HW, CUM_STAR = 109301, 109302, 106030, 100651, 100662
TICKET, MAG = 9201001, 9201002
FREE_T, FREE_M = 150, 10
LOG = []


# ---------------------------------------------------------------- 配置
def tsv(name):
    rows = io.open(TSV + name, encoding='utf-8').read().split('\n')
    return [r.rstrip('\r').split('\t') for r in rows]


ITEM = {c[0]: c[1] for c in tsv('Item__Item.tsv') if c and c[0].isdigit()}
REWARD = {}
for c in tsv('Reward__Reward.tsv'):
    if len(c) > 5 and c[0].isdigit() and c[1].isdigit():
        REWARD.setdefault(c[1], []).append((c[3], c[5]))
PRICE = {c[0]: float(c[6]) for c in tsv('Pack__Pack.tsv') if len(c) > 6 and c[0].isdigit() and re.match(r'^\d+(\.\d+)?$', c[6] or '')}
LEVEL_RG = {int(c[1]): c[4] for c in tsv('ActvWineCup__ActvWineCupLevel.tsv') if len(c) > 4 and c[0].isdigit()}
ANCHORS = ['920111', '920112', '920113', '920114'] + ['920115'] * 10
CUM_TASKS = [(c[0], int(c[4]), c[8]) for c in tsv('ActvTask__ActvTask.tsv') if len(c) > 8 and c[0].isdigit() and 64001 <= int(c[0]) <= 64010]
MILESTONES = [(c[0], int(c[2]), c[3]) for c in tsv('ActvScore__ActvScoreGroup.tsv') if len(c) > 3 and c[1] == '6030']


def items_text(rg):
    out = []
    for it, n in REWARD.get(rg, []):
        name = ITEM.get(it, it)
        out.append('%s×%s' % (name, n))
    return '、'.join(out)


# ---------------------------------------------------------------- Unity / GM
import unity_bridge
_BR = None


def call(code):
    """复用同一条 bridge 连接（每次起进程连桥要 1~2 秒，100 关累计几十分钟）。"""
    global _BR
    for attempt in range(3):
        try:
            if _BR is None:
                _BR = unity_bridge.Bridge()
            res = _BR.call('execute_code', {'action': 'execute', 'code': code, 'safety_checks': False}).get('result', {})
            d = res.get('data') or {}
            return d.get('result') if d.get('result') is not None else json.dumps(res, ensure_ascii=False)[:300]
        except Exception as e:  # noqa: BLE001
            _BR = None
            time.sleep(1)
            last = e
    return 'ERR %s' % last


def gm(cmd, wait=8):
    return subprocess.run([sys.executable, GM, '--sid', str(SID), '--wait', str(wait), '!gm @%d %s' % (UID, cmd)],
                          capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8')).stdout.decode('utf-8', 'replace')


def gm_raw(cmd, wait=8):
    return subprocess.run([sys.executable, GM, '--sid', str(SID), '--wait', str(wait), cmd],
                          capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8')).stdout.decode('utf-8', 'replace')


AID = ('long A(int c){foreach(var id in Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetActivityIdsByCfgID(c))return id;return 0;}'
       'var am=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var st=Logic.G.Player.GetMeta<Logic.StorageMeta>();'
       'var gmeta=Logic.G.Player.GetMeta<Logic.GiftMeta>();')
STATE = AID + ('var aid=A(%d);var d=am.GetWineCupData(aid);var lv=GameCommon.Cfg.CActvWineCupLevel.I(d.levelId);'
               'return Newtonsoft.Json.JsonConvert.SerializeObject(new{aid,d.levelId,level=lv?.Level??0,cups=lv?.BottleCount??0,d.colorPool,d.remainSlots,'
               'd.history,d.reveals,d.completedLevels,d.finish,tickets=st.GetItemNum(%d),mag=st.GetItemNum(%d),'
               'rank=am.GetActivityProgressScore(A(%d)),bp=am.GetActivityProgressScore(A(%d))});') % (WC, TICKET, MAG, RANK, BP)


def state():
    for _ in range(5):
        r = call(STATE)
        try:
            return json.loads(r)
        except Exception:
            time.sleep(1)
    raise RuntimeError('state failed: %s' % r)


UIGET = ('var BF=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public;'
         'var ui=UI.WndMgr.Get<UI.UIWineCup>();if(ui==null)return "noui";var t=typeof(UI.UIWineCup);')


def show_winecup(aid):
    call('UI.WndMgr.Show<UI.UIWineCup>(new UI.UIActivityData{ActivityId=%dL,CfgId=%d});return "ok";' % (aid, WC))


def pour(slot, color):
    return call(UIGET + 't.GetMethod("PourSauceAsync",BF).Invoke(ui,new object[]{%d,%d});return "p";' % (slot, color))


POUR_GAP = 0.85


def pour_round(plan):
    arr = ','.join('%d,%d' % (a, b) for a, b in plan)
    return call(UIGET + ('var mi=t.GetMethod("PourSauceAsync",BF);var arr=new int[]{%s};'
                         'Cysharp.Threading.Tasks.UniTask.Void(async()=>{for(int k=0;k<arr.Length;k+=2){mi.Invoke(ui,new object[]{arr[k],arr[k+1]});'
                         'await Cysharp.Threading.Tasks.UniTask.Delay(%d);}});return "r";') % (arr, int(POUR_GAP * 1000)))


def magnify(slot):
    return call(UIGET + 't.GetMethod("SetMagnifierMode",BF).Invoke(ui,new object[]{true});t.GetMethod("OnSlotClick",BF).Invoke(ui,new object[]{%d});return "m";' % slot)


KEEP = '"UIMain","UITopResource","UIGMButton","UIHUDMapWidgets","UIResourceFly","UIFloatTips","UIWineCup"'
CLOSE = ('var keep=new System.Collections.Generic.HashSet<string>{%s};var root=UnityEngine.GameObject.Find("UIRoot");string o="";'
         'for(int r=0;r<3;r++){for(int i=0;i<root.transform.childCount;i++){var c=root.transform.GetChild(i);if(!c.gameObject.activeSelf||!c.name.Contains("Shown"))continue;'
         'var n=c.name.Split(' ')[0];if(keep.Contains(n))continue;System.Type t=null;foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){t=a.GetType("UI."+n);if(t!=null)break;}'
         'if(t==null)continue;foreach(var m in typeof(UI.WndMgr).GetMethods())if(m.Name=="Hide"&&m.IsGenericMethodDefinition&&m.GetParameters().Length==0){m.MakeGenericMethod(t).Invoke(null,null);o+=n+" ";break;}}}'
         'return o;') % KEEP


def close_popups():
    return call(CLOSE)


# ---------------------------------------------------------------- 付费 / 领取
class Wallet:
    def __init__(self):
        self.spent = 0.0
        self.anchor_i = 0
        self.bp_bought = False
        self.cum_claimed = set()
        self.star_claimed = False
        self.ms_claimed = set()
        self.claim_spent = 0.0
        self.claim_bp_lv = 0


def buy(gift, extra=None):
    ex = 'new cspb.BuyGiftExtraInfo{achievementPackPackID=%d}' % extra if extra else 'null'
    call('Logic.G.Player.GetMeta<Logic.GiftMeta>().ReqBuyGift(%dL,%s,null);return "b";' % (gift, ex))
    time.sleep(1.5)
    close_popups()


def achievement_tiers():
    r = call(AID + 'var g=gmeta.GetFirstAchievementPackGiftByTarget(9201);if(g==null)return "[]";var ap=g.Value.giftInfo.extraInfo.achievementPackInfo;'
                   'var l=new System.Collections.Generic.List<object>();foreach(var s in ap.packStates)l.Add(new{gid=g.Value.giftID,s.packID,s.unlocked,s.purchaseNum});'
                   'return Newtonsoft.Json.JsonConvert.SerializeObject(l);')
    try:
        return json.loads(r)
    except Exception:
        return []


def bp_gifts():
    r = call(AID + 'var b=A(%d);return am.GetBattlePassScoreGiftIdByRewardType(b,(cspb.ActivityBattlePassScoreRewardType)2)+","+am.GetBattlePassScoreGiftIdByRewardType(b,(cspb.ActivityBattlePassScoreRewardType)4);' % BP)
    try:
        a, s = r.split(',')
        return int(a), int(s)
    except Exception:
        return 0, 0


def pay_once(w, rec):
    """券不够时付一次费；返回 False = 没东西可买了。"""
    for t in sorted(achievement_tiers(), key=lambda x: PRICE.get(str(x['packID']), 999)):
        if t['unlocked'] and t['purchaseNum'] == 0:
            p = PRICE.get(str(t['packID']), 0)
            buy(t['gid'], t['packID'])
            w.spent += p
            rec['buys'].append('成就礼包%d档 $%.2f' % (int(t['packID']) - 920100, p))
            return True
    if not w.bp_bought:
        adv, sup = bp_gifts()
        if adv and sup:
            buy(adv)
            buy(sup)
            w.bp_bought = True
            w.spent += PRICE.get('920116', 9.99) + PRICE.get('920117', 19.99)
            rec['buys'].append('酒窖通行证 高级+至尊 $%.2f' % (PRICE.get('920116', 9.99) + PRICE.get('920117', 19.99)))
            return True
    if w.anchor_i < len(ANCHORS):
        a = ANCHORS[w.anchor_i]
        w.anchor_i += 1
        buy(int(a))
        w.spent += PRICE.get(a, 0)
        rec['buys'].append('朗姆酒券补给 $%.2f' % PRICE.get(a, 0))
        return True
    return False


def claim_all(w, rec):
    s0 = state()
    aid_hw = call(AID + 'return A(%d).ToString();' % CUM_HW)
    aid_star = call(AID + 'return A(%d).ToString();' % CUM_STAR)
    aid_rank = call(AID + 'return A(%d).ToString();' % RANK)
    aid_bp = call(AID + 'return A(%d).ToString();' % BP)
    pay = w.spent
    got = []
    for tid, cnt, rg in CUM_TASKS:
        if tid not in w.cum_claimed and pay * 10 + 0.01 >= cnt:
            r = call('return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReceiveActivityReward(%sL,%s).ToString();' % (aid_hw, tid))
            w.cum_claimed.add(tid)
            got.append('万圣累充$%d档(%s)' % (cnt // 10, items_text(rg)))
    if not w.star_claimed and pay >= 800:
        call('return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReceiveActivityReward(%sL,65005).ToString();' % aid_star)
        w.star_claimed = True
        got.append('星际挚礼$800(星际穿越·能量环流)')
    for sid, need, rg in MILESTONES:
        if sid not in w.ms_claimed and s0['rank'] >= need:
            call('return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReceiveActivityReward(%sL,%s).ToString();' % (aid_rank, sid))
            w.ms_claimed.add(sid)
            got.append('星际争霸积分档%d(%s)' % (need, items_text(rg)))
    call('return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReqReceiveActivityAllBattlePassScoreReward(%sL).ToString();' % aid_bp)
    time.sleep(1.5)
    close_popups()
    s1 = state()
    dt, dm = s1['tickets'] - s0['tickets'], s1['mag'] - s0['mag']
    if dt or dm or got:
        got.append('（领取合计 券%+d 放大镜%+d）' % (dt, dm))
    rec['claims'] += got


# ---------------------------------------------------------------- 打法
def plan_round(s):
    pool = s['colorPool']
    hist = s['history'] or []
    remain = s['remainSlots']
    locked = {}
    for h in hist:
        for i, ok in enumerate(h.get('correctSlots') or []):
            if ok:
                locked[i] = h['colors'][i]
    tried = {i: set() for i in remain}
    for h in hist:
        for i in remain:
            if i < len(h['colors']):
                tried[i].add(h['colors'][i])
    revealed = {r['slotIndex']: r['colorId'] for r in (s.get('reveals') or [])}
    used = set(locked.values())
    plan = {}
    for i in remain:
        if i in revealed:
            plan[i] = revealed[i]
            used.add(revealed[i])
    free = [i for i in remain if i not in plan]

    def bt(k, used_now):
        if k == len(free):
            return True
        i = free[k]
        for c in pool:
            if c in used_now or c in tried[i]:
                continue
            plan[i] = c
            if bt(k + 1, used_now | {c}):
                return True
            del plan[i]
        return False

    if not bt(0, used):
        # 理论上不会：退回只排除已锁色
        for i in free:
            plan[i] = next(c for c in pool if c not in used)
            used.add(plan[i])
    return [(i, plan[i]) for i in remain]


def play(raw, out, x, y, w_, h, title, max_level=100):
    w = Wallet()
    s = state()
    show_winecup(s['aid'])
    time.sleep(2)
    close_popups()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'gdigrab', '-framerate', '30', '-i', 'title=' + title,
                           '-vf', 'crop=%s:%s:%s:%s' % (w_, h, x, y), '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '20', '-pix_fmt', 'yuv420p', raw],
                          stdin=subprocess.PIPE)
    time.sleep(0.8)
    m = rr.Marker()
    m.mark('开场', '免费来源按券经济模型 v1 口径开场一次性发放：%d 券 + %d 放大镜（活动期挂机/补给站兑换累计）' % (FREE_T, FREE_M))
    time.sleep(2)
    total_used = 0
    try:
        while True:
            s = state()
            if s['finish'] or s['level'] > max_level:
                break
            L, cups = s['level'], s['cups']
            rec = {'buys': [], 'claims': []}
            m.mark('第 %d 关（%d 杯）' % (L, cups), '')
            step = m.steps[-1]
            t0, used, rounds, mags = s['tickets'], 0, 0, 0
            # 放大镜：5 杯及以上，揭到剩 1 杯
            if cups >= 5 and not s['history'] and not s['reveals']:
                k = min(s['mag'], cups - 1)
                for slot in s['remainSlots'][:k]:
                    magnify(slot)
                    mags += 1
                    time.sleep(1.6)
            stuck = 0
            while True:
                s = state()
                if s['level'] != L or s['finish']:
                    break
                plan = plan_round(s)
                n_hist = len(s['history'] or [])
                tickets = s['tickets']
                while tickets < len(plan):
                    if not pay_once(w, rec):
                        raise StopIteration('券源耗尽')
                    claim_all(w, rec)
                    show_winecup(s['aid'])
                    tickets = state()['tickets']
                pour_round(plan)
                used += len(plan)
                rounds += 1
                time.sleep(len(plan) * POUR_GAP + 0.3)
                for _ in range(25):
                    s2 = state()
                    if s2['level'] != L or len(s2['history'] or []) > n_hist or s2['finish']:
                        break
                    time.sleep(0.4)
                else:
                    stuck += 1
                    close_popups()
                    show_winecup(s['aid'])
                    if stuck > 3:
                        raise RuntimeError('卡在第 %d 关' % L)
            time.sleep(1.8)
            close_popups()
            s = state()
            bp_lv = min(20, s['bp'] // 1500)
            next_ms = min([need for sid, need, _ in MILESTONES if sid not in w.ms_claimed] or [10 ** 9])
            if w.spent > w.claim_spent or bp_lv > w.claim_bp_lv or s['rank'] >= next_ms:
                claim_all(w, rec)
                w.claim_spent, w.claim_bp_lv = w.spent, bp_lv
            show_winecup(s['aid'])
            total_used += used
            s = state()
            lines = ['本关用券 %d 张（提交 %d 次%s）' % (used, rounds, '，放大镜揭 %d 杯' % mags if mags else ''),
                     '累计用券 %d 张 · 累计花费 $%.2f' % (total_used, w.spent),
                     '通关奖励：%s' % (items_text(LEVEL_RG.get(L, '')) or '—')]
            if rec['buys']:
                lines.append('本关购买：' + '；'.join(rec['buys']))
            if rec['claims']:
                lines.append('领取：' + '；'.join(rec['claims']))
            lines.append('现持有：券 %d · 放大镜 %d · 积分榜 %d 分 · 通行证 Lv%d（%d 分）' % (s['tickets'], s['mag'], s['rank'], min(20, s['bp'] // 1500), s['bp']))
            step['note'] = '\n'.join(lines)
            LOG.append({'level': L, 'cups': cups, 'used': used, 'rounds': rounds, 'mags': mags, 'total_used': total_used, 'spent': round(w.spent, 2),
                        'buys': rec['buys'], 'claims': rec['claims'], 'tickets': s['tickets'], 'mag': s['mag']})
            print('L%d cups%d used%d spent$%.2f' % (L, cups, used, w.spent), flush=True)
            json.dump(LOG, open(os.path.splitext(out)[0] + '_log.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    except StopIteration as e:
        m.mark('结束：%s' % e, '累计花费 $%.2f，停在第 %d 关' % (w.spent, state()['level']))
    finally:
        ff.stdin.write(b'q'); ff.stdin.flush(); ff.wait()
    compose_one_step(raw, m.steps, out, title='猜酒杯 100 关模拟实录')


def compose_one_step(raw, steps, out, title):
    """面板只画当前这一步（rr.compose 会把全部步骤列成时间线，100 关放不下）。"""
    import tempfile
    work = tempfile.mkdtemp()
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', raw], capture_output=True, text=True).stdout.strip() or 0)
    Image.new('RGB', (1080, 1920), rv.BG).save(os.path.join(work, 'blank.png'))
    lst = os.path.join(work, 'panels.txt')
    with open(lst, 'w', encoding='utf-8') as fp:
        for i, s in enumerate(steps):
            spec = {'title': title, 'rules': ['本地服 3080 · Unity Play 原速实录 · 2026-10-20', '打法不看答案：每轮给未对的杯换一种没试过的酒'],
                    'steps': [dict(s, shot='blank.png')]}
            p = os.path.join(work, 'p%03d.png' % i)
            rv.render(spec, work, 0, [s['t']]).save(p)
            end = steps[i + 1]['t'] if i + 1 < len(steps) else max(dur, s['t'] + 1)
            fp.write("file '%s'\nduration %.3f\n" % (os.path.basename(p), max(end - (s['t'] if i else 0), 0.05)))
        fp.write("file 'p%03d.png'\n" % (len(steps) - 1))
    vw = rv.LEFT_W
    vh = round(vw * 1920 / 1080)
    if vh > rv.H:
        vh = rv.H
        vw = round(vh * 1080 / 1920)
    x, y = (rv.LEFT_W - vw) // 2, (rv.H - vh) // 2
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'panels.txt', '-i', os.path.abspath(raw),
                    '-filter_complex', '[0:v]fps=30,format=yuv420p[bg];[1:v]scale=%d:%d[v];[bg][v]overlay=%d:%d:shortest=1,format=yuv420p' % (vw, vh, x, y),
                    '-threads', '4', '-c:v', 'libx264', '-crf', '26', '-preset', 'veryfast', os.path.abspath(out)], cwd=work, check=True)
    json.dump(steps, open(os.path.splitext(out)[0] + '_steps.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('composed', out, flush=True)


def reset():
    """重开五个活动 + 清道具 + 发免费量（不录屏）。"""
    for c in (WC, BP, RANK, CUM_STAR, CUM_HW):
        print(gm('GMRemoveServerActivityByCfgId %d' % c)[-120:])
    # 「player activities」型只删了玩家副本：按 GMPrint 查服务器实例再强删
    logdir = r'C:/x3-project/server/GameServer/bin/Debug/net8.0/logs'
    for c in (WC, BP, RANK, CUM_STAR, CUM_HW):
        log = sorted((os.path.join(logdir, f) for f in os.listdir(logdir) if f.startswith('game-%d' % SID)), key=os.path.getmtime)[-1]
        n0 = os.path.getsize(log)
        gm('GMPrintServerActivityByCfgId %d' % c)
        with open(log, 'rb') as fp:
            fp.seek(n0)
            tail = fp.read().decode('utf-8', 'replace')
        for aid in sorted(set(re.findall(r'id:(\d{15,}) cfg:%d' % c, tail))):
            print('force remove', c, aid, gm_raw('!gm GMForceRemoveServerActivity %s' % aid)[-60:])
    for c in (WC, BP, RANK, CUM_STAR, CUM_HW):
        print(gm('GMAddServerActivityByCfgId %d 7200' % c)[-120:])
    st = call('var st=Logic.G.Player.GetMeta<Logic.StorageMeta>();return st.GetItemNum(%d)+","+st.GetItemNum(%d)+","+st.GetItemNum(9201003);' % (TICKET, MAG))
    t, mg, cn = [int(v) for v in st.split(',')]
    parts = ['%d,%d' % (i, n) for i, n in ((TICKET, t), (MAG, mg), (9201003, cn)) if n > 0]
    if parts:
        print(gm('GMReduceItems ' + ';'.join(parts)))
    print(gm('GMRecycleCitySuit 1001'))


if __name__ == '__main__':
    if sys.argv[1] == '--reset':
        reset()
    elif sys.argv[1] == '--grant':
        print(gm('GMWineCupAddCostItem %d' % FREE_T))
        print(gm('GMWineCupAddMagnifier %d' % FREE_M))
    else:
        play(*sys.argv[1:8], max_level=int(sys.argv[8]) if len(sys.argv) > 8 else 100)

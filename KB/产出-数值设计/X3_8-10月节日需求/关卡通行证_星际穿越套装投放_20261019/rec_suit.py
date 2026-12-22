# -*- coding: utf-8 -*-
"""星际穿越套装投放实机录屏：① 万圣狂欢「星际挚礼」累充橱窗两态轮播 ② 猜酒杯第 35/45/60 关通关奖励（初级主城/启航之翼/巡航炮）。
gdigrab 30fps 录 GameView（不最大化，区域开录前现算），右侧标注面板走 x3_review_rec.compose。
前提：Unity 在 Play 且已进游戏；本地服 3080 已灌套装配置；累充 100662 已 GM 开出。
usage: python rec_suit.py <raw.mp4> <out.mp4> <x> <y> <w> <h>
"""
import json, os, re, subprocess, sys, time
sys.path.insert(0, r'C:/ADHD_agent/KB/方法论/tools')
import x3_review_rec as rr

B = r'C:/ADHD_agent/KB/方法论/tools/unity_bridge.py'
GM = r'C:/ADHD_agent/KB/方法论/tools/x3_gm.py'
UID, SID = 30978, 3080
CUM_AID, WC_AID, WC_CFG = 7698314745255821312, 7698068768183812096, 109301
LOGDIR = r'C:/x3-project/server/GameServer/bin/Debug/net8.0/logs'
FIND = ('System.Type FT(string n){foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){System.Type[] ts;try{ts=a.GetTypes();}catch{continue;}'
        'foreach(var t in ts){if(t.Name==n)return t;}}return null;}')
BF = 'var BF=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public;'
GETUI = FIND + BF + ('var wm=FT("WndMgr");var wt=FT("UIWineCup");object ui=null;foreach(var m in wm.GetMethods()){if(m.Name=="Get"&&m.IsGenericMethodDefinition&&m.GetParameters().Length==0){ui=m.MakeGenericMethod(wt).Invoke(null,null);break;}}'
                     'if(ui==null)return "no ui";')


def call(code):
    arg = json.dumps({'action': 'execute', 'code': code, 'safety_checks': False}, ensure_ascii=False)
    r = subprocess.run([sys.executable, B, 'call', 'execute_code', arg], capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    out = r.stdout.decode('utf-8', 'replace')
    try:
        res = json.loads(out[out.index('{'):]).get('result', {})
        d = res.get('data') or {}
        return d.get('result') if d.get('result') is not None else json.dumps(res, ensure_ascii=False)[:400]
    except Exception:
        return out[-400:]


JUMP = ('var t=typeof(UI.UIActvCumRecharge);var BF=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;object ui=null;'
        'foreach(var mm in typeof(UI.WndMgr).GetMethods())if(mm.Name=="Get"&&mm.IsGenericMethodDefinition&&mm.GetParameters().Length==0){ui=mm.MakeGenericMethod(t).Invoke(null,null);break;}'
        'if(ui==null)return "no ui";t.GetMethod("OnHeroBtnTrigger",BF).Invoke(ui,new object[]{null,null});return "jump";')


def gm(cmd):
    subprocess.run([sys.executable, GM, '--sid', str(SID), '--wait', '6', '!gm @%d %s' % (UID, cmd)], capture_output=True)


def latest_answer():
    logs = sorted((os.path.join(LOGDIR, f) for f in os.listdir(LOGDIR) if f.startswith('game-%d' % SID)), key=os.path.getmtime)
    txt = open(logs[-1], encoding='utf-8', errors='replace').read()[-400000:]
    m = re.findall(r'\[GMWineCupShowAnswer\] 关卡(\d+) 答案\[([\d,]+)\]', txt)
    return (int(m[-1][0]), [int(x) for x in m[-1][1].split(',')]) if m else (0, [])


def run_level(level, m):
    gm('GMWineCupSetLevel %d' % level)
    gm('GMWineCupAddCostItem 300')
    time.sleep(1.5)
    gm('GMWineCupShowAnswer')
    time.sleep(1)
    lv, ans = latest_answer()
    print('level', lv, 'answer', ans, flush=True)
    assert lv == level and ans, (lv, ans)
    call('UI.WndMgr.Hide<UI.UIWineCup>();return "hide";')  # GM 跳关后界面不会按新关重建杯位，必须先关再开（10-19 不重开导致提交非法）
    time.sleep(1)
    call('UI.WndMgr.Show<UI.UIWineCup>(new UI.UIActivityData{ActivityId=%dL,CfgId=%d});return "ok";' % (WC_AID, WC_CFG))
    time.sleep(2.5)
    names = {35: '初级主城·未来战舰', 45: '启航之翼', 60: '巡航炮'}
    m.mark('猜酒杯第 %d 关 → 通关' % level, '按 GM 查到的答案逐杯倒酒（%d 杯），满盘提交后通关；通关奖励含星际穿越 %s（永久）' % (len(ans), names[level]))
    for slot, color in enumerate(ans):
        print(call(GETUI + 'wt.GetMethod("PourSauceAsync",BF).Invoke(ui,new object[]{%d,%d});return "pour";' % (slot, color)), flush=True)
        time.sleep(2.2)
    time.sleep(10)


def main(raw, out, x, y, w, h):
    call('UI.UIHelper.OpenActivityPanel(%dL);return "open";' % CUM_AID)
    time.sleep(5)
    win = os.environ.get('REC_WINDOW_TITLE')
    if win:
        # 按窗口标题抓 Unity 自身画面（被别的窗口盖住也能抓到），x/y 为游戏画面在窗口内的偏移（10-20：桌面录屏总被用户的钉钉盖住）
        src = ['-f', 'gdigrab', '-framerate', '30', '-i', 'title=' + win, '-vf', 'crop=%s:%s:%s:%s' % (w, h, x, y)]
    else:
        src = ['-f', 'gdigrab', '-framerate', '30', '-offset_x', x, '-offset_y', y, '-video_size', '%sx%s' % (w, h), '-i', 'desktop']
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y'] + src + ['-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '18', '-pix_fmt', 'yuv420p', raw], stdin=subprocess.PIPE)
    time.sleep(0.8)
    m = rr.Marker()
    m.mark('万圣狂欢「星际挚礼」累充 $800', '大奖=星际穿越·能量环流（特效部件），进度框写明「立刻获得「能量环流」特效」；橱窗每 4 秒在「特效效果预览」与「套装完整形态」之间轮播（完整形态从待机动画第 7 秒起播，跳过船身溶解段），两行版名牌放标题+说明；科幻背景/名牌/文本框，海面 SoftMask 四边羽化')
    time.sleep(12)
    m.mark('点「套装预览」→ 主城套装界面', '左侧能量环流图标下「套装预览」按钮，点开装扮面板直接落到套装页、选中星际穿越并切完整形态（含补搬的 P2 集齐特效 Fx_ScienceSkin2025All_Root）')
    print(call(JUMP), flush=True)
    time.sleep(8)
    m.mark('返回累充页', '关掉套装界面回到累充：轮播恢复，仍从「能量环流·效果预览」开始（10-20 修：跳转时模型被套装页借走，回来后轮播停在完整形态、标题却写效果预览）')
    call('UI.WndMgr.Hide<UI.UIPlayerSkin>();return "back";')
    time.sleep(10)
    call('UI.WndMgr.Hide<UI.UIActvMainPanel>();return "close";')
    time.sleep(1)
    for lv in (() if os.environ.get('REC_PAGE_ONLY') else (35, 45, 60)):
        run_level(lv, m)
    ff.stdin.write(b'q'); ff.stdin.flush(); ff.wait()
    print(rr.compose(raw, m.steps, out, title='万圣 · 星际穿越主城套装投放', rules=[
        '本地服 3080 · Unity Play 原速实录 30fps · 2026-10-20',
        '猜酒杯 L35 初级主城 / L45 启航之翼 / L60 巡航炮',
        '累充橱窗「套装预览」跳主城套装界面',
        '星际挚礼累充 $800 能量环流（橱窗两态轮播）',
        '星际争霸跨服充值榜 满 $800 上榜，前 20 名至尊未来战舰']))


if __name__ == '__main__':
    main(*sys.argv[1:7])

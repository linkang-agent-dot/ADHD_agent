# -*- coding: utf-8 -*-
"""公会远航赛 升降段画面截图（10-16）：各段位横幅 + 本盟航道「即将升段/即将降段/本期不升降段」提示 + 段位说明页。
复用 升降段全链路_20261016.py 的 GM/分组函数；截图落 D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\实机测试_20261015\\升降段\\
前置同全链路脚本（本地服 + Unity Play 登录 30978）。
"""
import importlib.util, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('chain', os.path.join(HERE, '升降段全链路_20261016.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\实机测试_20261015\升降段'
os.makedirs(OUT, exist_ok=True)
RUNCS = m.RUNCS


def cs(code):
    p = os.path.join(os.path.dirname(RUNCS), '_shot_tmp.cs')
    open(p, 'w', encoding='utf-8').write(code)
    return subprocess.run([sys.executable, RUNCS, p], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip()


def wait_online(maxs=180):
    # 本地 Editor 会隔一阵 OnLoseClient 掉线；掉线时 G.Player 为空，界面代码全失败 ⇒ 先等它重新登录
    for _ in range(maxs // 5):
        if 'pid=30978' in cs('return "pid="+(Logic.G.Player==null?"null":Logic.G.Player.ID.ToString());'):
            return True
        time.sleep(5)
    raise RuntimeError('测试号不在线（G.Player 为空），请重进 Play')


def shot(name, open_code, wait=4.0):
    wait_online()
    path = os.path.join(OUT, name + '.png')
    if os.path.exists(path):
        os.remove(path)
    code = r'''var p=@"%s";int stage=0;float next=0;float t0=Time.realtimeSinceStartup;
EditorApplication.CallbackFunction cb=null;cb=()=>{if(!EditorApplication.isPlaying||Time.realtimeSinceStartup-t0>60){EditorApplication.update-=cb;return;}
if(Time.realtimeSinceStartup<next)return;next=Time.realtimeSinceStartup+%.1ff;
switch(stage){case 0:{%s} stage=1;return;case 1:ScreenCapture.CaptureScreenshot(p);stage=2;return;default:EditorApplication.update-=cb;return;}};
EditorApplication.update+=cb;return "started";''' % (path, wait, open_code)
    cs(code)
    for _ in range(40):
        if os.path.exists(path) and os.path.getsize(path) > 0:
            time.sleep(0.5)
            return path
        time.sleep(1)
    raise RuntimeError('no shot ' + name)


# 关掉远航赛自身窗口 + 登录弹窗等一切顶层弹窗（Play 重进会弹首月庆典/礼包，盖住画面），保留主城 HUD
CLOSE = ('var keep=new System.Collections.Generic.HashSet<string>{"UIMain","UIHUDMapWidgets","UIGMButton","UIMainRightListPart"};'
         'var names=new System.Collections.Generic.List<string>();foreach(var c in UnityEngine.Object.FindObjectsOfType<Canvas>()){if(c.isRootCanvas&&c.gameObject.activeInHierarchy&&c.name.Contains("Shown")){var n=c.name.Split(\' \')[0];if(!keep.Contains(n))names.Add(n);}}'
         'foreach(var n in names)UI.WndMgr.Hide(n,true);')


def scene(name, leagues, scores, league_page=False, scroll_bottom=False):
    us = m.unions()
    m.set_leagues(us, leagues)
    aid, match = m.new_period()
    m.add_many([(mm, s) for (u, mm), s in zip(us, scores)])
    time.sleep(2)
    print(name, aid, match, m.pick(m.gm(['!gm GMGuildRegattaGroups %d' % aid], csid=True), 'stage:')[:120], flush=True)
    shot(name, CLOSE + 'UI.UIHelper.OpenActivityPanel(%dL);' % aid, wait=4.5)
    print('  GameApp.Update 耗时:', cs('var sw=System.Diagnostics.Stopwatch.StartNew();Logic.GameApp.I.Update(0f);return sw.ElapsedMilliseconds+"ms frame="+UnityEngine.Time.frameCount;'), flush=True)
    if scroll_bottom:   # 本盟垫底时航道在屏幕外 ⇒ 航道列表滚到底再截一张
        shot(name + '_滚到底', 'var w=UI.WndMgr.Get<UI.UIActvGuildRegatta>();var sr=w.GameObject.FindByFullPath("Root/LaneList").GetComponent<UnityEngine.UI.ScrollRect>();sr.verticalNormalizedPosition=0f;', wait=2)
    if league_page:
        shot(name + '_段位说明', 'UI.WndMgr.Show<UI.UIActvGuildRegattaLeague>(new UI.UIActivityData{ActivityId=%dL,CfgId=109401});' % aid, wait=3)


R = [1] * 13
if __name__ == '__main__':
    only = sys.argv[1:]
    # 各段位：我方 + 6 个机器人同段（7 盟 ≥6 不冻结），我方第 1 且分够 ⇒ 即将升段（传说看最高段表现）
    for lv, name in [(1, '01_青铜_即将升段'), (2, '02_白银_即将升段'), (3, '03_黄金_即将升段'), (4, '04_史诗_即将升段'), (5, '05_传说_最高段')]:
        if only and name[:2] not in only:
            continue
        top = {1: 45000, 2: 90000, 3: 90000, 4: 90000, 5: 200000}[lv]
        scene(name, [lv] * 7 + [1 if lv != 1 else 2] * 6, [top, 40000, 35000, 30000, 26000, 21000, 16000] + [1000] * 6, league_page=(lv == 2))
    if not only or '06' in only:   # 白银 7 盟，我方垫底 1000 分 ⇒ 即将降段
        scene('06_白银_即将降段', [2] * 7 + [1] * 6, [1000, 70000, 60000, 50000, 40000, 30000, 20000] + [1000] * 6)
    if not only or '07' in only:   # 黄金只有 4 盟 < 6 ⇒ 本期不升降段
        scene('07_黄金4盟_本期不升降段', [3] * 4 + [1] * 9, [90000, 50000, 30000, 10000] + [1000] * 9)

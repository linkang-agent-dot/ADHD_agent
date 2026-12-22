# -*- coding: utf-8 -*-
"""R7 星辰命运轮（老虎机）第 3 轮：共享 Unity 连续录屏（真录屏，x3_game_rec），逐步记时间点。
流程：主界面(B1 背景) → ×1 抽 → 切 ×5 抽 → 切 ×10 抽 → 勾跳过动画再 ×10 抽（累计过 25）→ 领第 1 档累计 → 每日页 → 通行证页 → 回主页点「!」规则。
录前与每次切页后压掉在途检疫小游戏残留气泡 + GM 按钮（quiet）。
点击一律走 x3_ui_click（对节点派发 pointerDown/Up/Click，等同真点），不改数据、不跳过服务端。
用法: python record_r7.py <out_dir>
"""
import json, os, sys, time
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_game_rec as rec
import x3_ui_click as c
import x3_actv_shot as s

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
steps, t0 = [], None


def mark(text, extra=None):
    t = time.time() - t0
    steps.append({'t': round(t, 1), 'step': text, **(extra or {})})
    print(f'{t:6.1f}s  {text}  {extra or ""}', flush=True)


def ev(code):
    r = s.call(code)[0]
    return r


def coins():
    return ev('return Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(3791001).ToString();')


def open_cfg(cfg):
    return ev('var m=Logic.G.Player.GetMeta<Logic.ActivityMeta>();long id=0;foreach(var a in m.GetActivityIdsByCfgID(%d)){id=a;}'
              'UI.UIHelper.OpenActivityPanel(id);return id.ToString();' % cfg)


QUIET = ('UI.UIQuarantineDialog.Dismiss(true); '
         'try { UI.WndMgr.Hide<UI.UIQuarantineGameHud>(true); } catch {} '
         'try { UI.WndMgr.Hide<UI.UIGMButton>(true); } catch {} return "quiet";')


def quiet():
    try:
        return ev(QUIET)
    except Exception:
        return ev('foreach(var n in new[]{"UIQuarantineDialog","UIQuarantineGameHud","UIGMButton"}){var g=UnityEngine.GameObject.Find(n); if(g!=null) g.SetActive(false);} return "go-off";')


def spin(label):
    before = coins()
    mark('点大抽奖按钮 ' + label, {'coins_before': before, 'click': c.click('UISlotMachine', 'Root/SlotPanel/Spin')})
    time.sleep(4.5)
    mark('结算弹窗', {'top': c.top()})
    time.sleep(2.5)
    c.back('UIItemReceive')
    time.sleep(1.5)
    mark('关闭结算后余额', {'coins_after': coins()})


def bet():
    mark('点倍数圆钮（1→5→10 循环）', {'click': c.click('UISlotMachine', 'Root/SlotPanel/Bet')})
    time.sleep(2)


c.back('UINpcDialogue')
open_cfg(103791)
time.sleep(3)
c.back('UINpcDialogue')
print('quiet', quiet())
time.sleep(1)
rec.start(OUT, fps=24, width=540)
t0 = time.time()
mark('主界面待机（B1 背景）：标题星辰命运轮/切换钮在套装卡上方/顶部进度条/大按钮币图标×消耗/圆钮消耗倍数/跳过动画/底部福箱累计格', {'coins': coins()})
time.sleep(5)
spin('×1')
bet()
spin('×5')
bet()
spin('×10')
mark('勾选跳过动画', {'click': c.click('UISlotMachine', 'Root/SlotPanel/Jump/Btn')})
time.sleep(1.5)
spin('×10（跳过动画）')
mark('点底部累计第 1 档格子领取', {'click': c.click('UISlotMachine', 'Root/Animation/OtherReward/Detailed/BoxScroll/BoxGroup/Stage0/UIItemTemplate')})
time.sleep(3.5)
mark('领取后', {'top': c.top()})
c.back('UIItemReceive')
time.sleep(2.5)
mark('打开每日收集任务页（现役任务模板，老虎机底图）', {'id': open_cfg(103792)})
quiet()
time.sleep(6)
mark('打开通行证额外页（单位=已消耗）', {'id': open_cfg(103794)})
quiet()
time.sleep(6)
mark('回到主界面', {'id': open_cfg(103791)})
quiet()
time.sleep(3)
mark('点「!」规则（379212：3000/5000 皮肤、至尊榜前 20、倍数、回收）', {'click': c.click('UISlotMachine', 'Root/Animation/Top/Info')})
time.sleep(6)
mark('规则弹窗', {'top': c.top()})
time.sleep(1)
rec.stop()
mp4 = os.path.join(OUT, 'R7_星辰命运轮_第3轮_连续录屏.mp4')
rec.build(OUT, mp4)
json.dump(steps, open(os.path.join(OUT, 'steps.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done', mp4)

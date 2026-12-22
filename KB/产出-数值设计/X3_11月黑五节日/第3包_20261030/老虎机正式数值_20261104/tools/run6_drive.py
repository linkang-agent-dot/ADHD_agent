# -*- coding: utf-8 -*-
"""老虎机第6轮 !5766 实机录屏（共享 Unity，overlay6 叠加后）。一条连续录屏 + 步骤时间点 + 原尺寸关键帧。
python run6_drive.py run"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, r'D:\x3slot_overlay\run4\rec')
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import sd  # noqa: E402
from sd import rf  # noqa: E402
import sd as _sd  # noqa: E402
import re
_raw_ex = _sd.ex


def ex(code, check=True):
    for k in range(4):
        try:
            return _raw_ex(code, check=check)
        except (ConnectionError, OSError) as e:
            print('bridge retry', k, e, flush=True); time.sleep(2)
    raise RuntimeError('bridge down')


_sd.ex = ex
from sd import count, wnds, texts  # noqa: E402
import x3_review_rec as rr  # noqa: E402

OUT = Path(r'D:\x3slot_overlay\run6\rec\out')
SH = OUT / 'shots'
SH.mkdir(parents=True, exist_ok=True)
M = None
log = []


def shot(name):
    p = (SH / (name + '.png')).as_posix()
    ex(rf('run3_shot.cs.txt', KEY=p))
    from PIL import Image
    Image.open(p).transpose(Image.FLIP_TOP_BOTTOM).save(p)
    return p


def mark(state, note, ev='', verdict='ok', name=None):
    M.mark(state, note, verdict)
    rec = {'t': M.steps[-1]['t'], 'state': state, 'note': note, 'evidence': ev}
    if name:
        rec['shot'] = shot(name)
    log.append(rec)
    json.dump(log, open(OUT / 'steps_evidence.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(rec['t'], state, '|', str(ev)[:200], flush=True)


def S(code):
    return ex(code, check=False)


def close(w):
    S(rf('closewnd.cs.txt', W=w)); time.sleep(1.5)


def slot_page():
    S(rf('closeall.cs.txt')); time.sleep(2)
    S('return Click("Entrance/GroupActivity_168/Root");'); time.sleep(3)
    S('return ClickText("UIActvMainPanel","星辰命运轮");'); time.sleep(3)


def run():
    global M
    import x3_game_rec as rec
    rec.start(str(OUT / 'frames'), fps=30, width=540)
    M = rr.Marker()
    try:
        time.sleep(2)
        S(rf('closeall.cs.txt')); time.sleep(2)
        mark('0 主界面', '测试号 Player32693，本地服 3080；老虎机五个活动已用 GM 开启', count())
        S('return Click("Entrance/GroupActivity_168/Root");'); time.sleep(3)
        S('return ClickText("UIActvMainPanel","星辰任务");'); time.sleep(3)
        mark('1 活动改名', '103792 页签与标题显示「星辰任务」（原「命运轮」）', (texts('UIActvMainPanel', 200) or '')[-400:], name='01_星辰任务改名')
        time.sleep(2)
        S('return ClickText("UIActvMainPanel","星辰命运轮");'); time.sleep(3.5)
        mark('2 老虎机主页', '右上角连锁礼包入口（礼盒+红点，位置照福箱）；互动预览按钮；额外奖励格、页签带红点', wnds(), name='02_老虎机主页_连锁入口_红点')
        time.sleep(2.5)
        S('return Click("Top/UIBtnGift");'); time.sleep(3.5)
        ct = texts('UIChainPack', 80) or ''
        mark('3 点连锁入口', '打开 UIChainPack，标题「活动豪礼」，免费档/付费档交替', ct[:400], name='03_连锁礼包_活动豪礼')
        time.sleep(2)
        r = S(rf('free.cs.txt')); time.sleep(3)
        S(rf('closerecv.cs.txt')); time.sleep(2)
        mark('3b 领免费档', '免费领老虎机币（顺便给后面转动备币）', str(r) + ' | ' + count())
        pr = (re.findall(r'\$\d+\.\d\d', texts('UIChainPack', 80) or '') or ['$4.99'])[0]
        r = S(rf('buy_price.cs.txt', W='UIChainPack', P=pr)); time.sleep(4)
        S(rf('closerecv.cs.txt')); time.sleep(2)
        mark('3c 买当前付费档', 'Editor 走假支付下单，币增加，连锁推进', str(r) + ' | ' + count(), name='04_连锁买完推进')
        close('UIChainPack'); time.sleep(1.5)
        mark('3d 关闭连锁回老虎机', '连锁未买完，入口仍在', wnds())
        time.sleep(1.5)
        S('return Click("FeatureEntries/BtnInteractPreview");'); time.sleep(4)
        w = wnds() or ''
        mark('4 互动预览', '点「互动预览」弹出星璃互动预览', w, name='05_互动预览')
        time.sleep(3)
        for n in w.split(';'):
            if 'Preview' in n or 'Qte' in n:
                close(n.split('(')[0].strip())
        slot_page()
        S('return Click("Top/Prob");'); time.sleep(3)
        mark('5 概率公示', '一行一种组合：图案×3 → 奖励×数量 → 概率；三个相同 / 两个相同 / 全部不同分段', (texts('UISlotMachineRules', 120) or '')[:400], name='06_概率公示_上')
        time.sleep(2)
        S(rf('run3_scroll.cs.txt', KEY='0.0', WND='UISlotMachineRules', TAIL='')); time.sleep(2)
        mark('5b 概率公示下半', '滚到底：两个相同、全部不同', '', name='07_概率公示_下')
        time.sleep(1.5)
        close('UISlotMachineRules')
        slot_page()
        S('return Click("ActvRank/BtnRank");'); time.sleep(3)
        S('return ClickText("UIWorldTrendRank","奖励");'); time.sleep(3)
        mark('6 排名奖励', '照福箱：1/2/3/4~5/6~10/11~20/21~50/51~100；铭牌叠加+3h 加速；高级皮发到 11~20 名', (texts('UIWorldTrendRank', 150) or '')[:500], name='08_排名奖励_1到20')
        time.sleep(2)
        S(rf('run3_scroll.cs.txt', KEY='0.0', WND='UIWorldTrendRank', TAIL='')); time.sleep(2)
        mark('6b 排名奖励下半', '21~50 / 51~100 只有加速，无皮无铭牌', '', name='09_排名奖励_21到100')
        time.sleep(1.5)
        slot_page()
        r = S('return Click("BoxGroup/Stage1/UIItemTemplate");'); time.sleep(3)
        S(rf('closerecv.cs.txt')); time.sleep(2)
        mark('7 领额外奖励第2格(125)', '可领格子红点消失；其余可领格子仍有红点', str(r), name='10_领额外奖励后红点')
        time.sleep(1.5)
        for i in range(1, 13):
            r = S(rf('spin.cs.txt')); time.sleep(7)
            mark('8 转动 #%d' % i, '跳过动画已关；中三时三格同时播动效，结算弹窗前多停 0.6 秒', str(r) + ' | ' + count() + ' | ' + (wnds() or ''))
            S(rf('closerecv.cs.txt')); time.sleep(2)
            for n in (wnds() or '').split(';'):
                n = n.split('(')[0].strip()
                if n and n not in ('UIActvMainPanel', 'UISlotMachine', 'UIManufactureQueue', 'UIMainChangeTips_Main', 'UIChatSimplyPanel_Main', 'UITopResource', 'UIHUDMapWidgets', 'UIGMButton', 'UIMain', 'UIFloatTips', 'UIResourceFly'):
                    close(n)
        mark('9 结束', '回老虎机主页', count(), name='11_结束')
        time.sleep(2)
    finally:
        rec.stop()
    raw = OUT / 'r6_raw.mp4'
    rec.build(str(OUT / 'frames'), str(raw), fps=30)
    json.dump(M.steps, open(OUT / 'steps.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('RAW', raw)


if __name__ == '__main__':
    run()

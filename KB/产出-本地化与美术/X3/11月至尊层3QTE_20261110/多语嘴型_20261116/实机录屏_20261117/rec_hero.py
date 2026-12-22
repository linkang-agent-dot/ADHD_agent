# -*- coding: utf-8 -*-
"""一个英雄一条连续实机录屏：en→ru→de→fr 逐语种「切语言 → 回主界面 → 打开俱乐部至尊档 → 亲昵层 QTE 全程」，最后切回 cn。
画面 x3_game_rec（GameView 24fps 540 宽）+ 声音 x3_loopback_rec（系统 loopback），录完对齐合成。
用法: python rec_hero.py <hero> <tag>   例: python rec_hero.py 1044 星璃"""
import sys, time, json, os
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qte_drv as q, x3_game_rec as rec, x3_loopback_rec as L

hero, tag = int(sys.argv[1]), sys.argv[2]
D = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(D, 'frames_' + tag); WAV = os.path.join(D, 'audio_%s.wav' % tag)
log = []


def mark(x):
    e = (time.time(), x); log.append(e); print(round(e[0] - log[0][0], 2) if log else 0, x, flush=True)


q.call('UnityEditor.EditorUtility.audioMasterMute=false;'
       'foreach(var c in UnityEngine.Object.FindObjectsOfType<UnityEngine.MonoBehaviour>()){if(c.GetType().Name=="DevelopTools")c.enabled=false;}return "unmute+hide fps";')
q.close_club()
p = L.start(WAV)
sync = L.sync_unity()
mark(rec.start(FR, fps=24, width=540))
time.sleep(1.5)
try:
    for lg in ['en', 'ru', 'de', 'fr']:
        mark('【%s】切语言（设置页同入口 UIHelper.ChangeLanguageAsync）: %s' % (lg, q.set_lang(lg)))
        time.sleep(2)
        mark('回到主界面: ' + q.wait_main(want=lg))
        assert q.lang() == lg, q.lang()
        time.sleep(3.5)
        mark('打开俱乐部至尊档: ' + q.open_club(hero))
        time.sleep(4)
        mark('点亲昵层，QTE 开始')
        mark('【%s】QTE 结束: %s' % (lg, q.run_qte(mark, think=1.2)))
        time.sleep(2.5)
        q.close_club(); time.sleep(1)
    mark('切回 cn: ' + q.set_lang('cn')); time.sleep(2)
    mark('回到主界面: ' + q.wait_main(want='cn')); time.sleep(2)
finally:
    mark(rec.stop())
    meta = L.stop(p, WAV)
    json.dump({'log': log, 'sync': sync, 'audio': meta}, open(os.path.join(D, 'log_%s.json' % tag), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
v = os.path.join(D, 'video_%s_noaudio.mp4' % tag)
print(rec.build(FR, v, fps=24))
out = os.path.join(D, '星璃艾琳娜四语实机_%s.mp4' % tag)
print(L.mux(FR, v, WAV, sync, out))

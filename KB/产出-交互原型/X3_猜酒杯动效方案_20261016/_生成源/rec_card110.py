# -*- coding: utf-8 -*-
"""猜酒杯 · 赛米拉纪念卡「窖藏盛宴」v2 录屏（主界面本期大奖入口 → 预览窗 → 6 级解锁滑过）。
gdigrab 30fps 实录 GameView（前提：Unity 在 Play、GameView 已最大化、坐标同 OFF/SIZE），右侧标注面板走 x3_review_rec.compose。
usage: python rec_card110.py <raw.mp4> <out.mp4>
"""
import json, os, subprocess, sys, time
sys.path.insert(0, r'C:/ADHD_agent/KB/方法论/tools')
import x3_review_rec as rr

B = r'C:/ADHD_agent/KB/方法论/tools/unity_bridge.py'
AID, CFG, CID = 7698068768183812096, 109301, 110
OFF, SIZE = ('4546', '647'), '508x880'
FIND = ('System.Type FT(string n){foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){System.Type[] ts;try{ts=a.GetTypes();}catch{continue;}'
        'foreach(var t in ts){if(t.Name==n)return t;}}return null;}')
BF = 'var BF=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public;'


def call(code):
    arg = json.dumps({'action': 'execute', 'code': code, 'safety_checks': False}, ensure_ascii=False)
    r = subprocess.run([sys.executable, B, 'call', 'execute_code', arg], capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    out = r.stdout.decode('utf-8', 'replace')
    try:
        res = json.loads(out[out.index('{'):]).get('result', {})
        d = res.get('data') or {}
        return d.get('result') if d.get('result') is not None else json.dumps(res, ensure_ascii=False)[:600]
    except Exception:
        return out[-600:]


def setup():
    return call('UI.WndMgr.Hide<UI.UIMemorialCardPreview>();'
                'UnityEngine.PlayerPrefs.DeleteKey("WineCupGrandPrizeViewed_"+Logic.G.Player?.ID+"_%d_%d");'
                'UI.WndMgr.Show<UI.UIWineCup>(new UI.UIActivityData{ActivityId=%dL,CfgId=%d});return "ok";' % (AID, CID, AID, CFG))


def click_entry():
    return call(FIND + BF + 'var wm=FT("WndMgr");var wt=FT("UIWineCup");object ui=null;foreach(var m in wm.GetMethods()){if(m.Name=="Get"&&m.IsGenericMethodDefinition&&m.GetParameters().Length==0){ui=m.MakeGenericMethod(wt).Invoke(null,null);break;}}'
                'if(ui==null)return "no ui";wt.GetMethod("OnGrandPrizeClick",BF).Invoke(ui,new object[]{null,null});return "clicked";')


def scroll_to(pos, dur):
    return call('foreach(var sr in UnityEngine.Object.FindObjectsOfType<UnityEngine.UI.ScrollRect>()){if(sr.name!="LevelFlowList")continue;var s=sr;'
                'DG.Tweening.DOTween.To(()=>s.horizontalNormalizedPosition,x=>s.horizontalNormalizedPosition=x,%ff,%ff).SetEase(DG.Tweening.Ease.InOutSine);return "tween";}return "no sr";' % (pos, dur))


def main(raw, out):
    print(setup()); time.sleep(4)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'gdigrab', '-framerate', '30', '-offset_x', OFF[0], '-offset_y', OFF[1], '-video_size', SIZE,
                           '-i', 'desktop', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '18', '-pix_fmt', 'yuv420p', raw], stdin=subprocess.PIPE)
    time.sleep(0.8)
    m = rr.Marker()
    m.mark('主界面「本期大奖」入口', '右上角展台立着新纪念卡「窖藏盛宴」，带「本期大奖」字样和未看红点；看板右栏已是「下一关奖励」')
    time.sleep(3.5)
    m.mark('点开 → 纪念卡预览', '通用纪念卡预览窗：顶部播二阶动态卡面；满级属性 射手攻击 +60%、战力 +24,000')
    print(click_entry()); time.sleep(4.5)
    m.mark('Lv1 获得卡 · Lv2 回忆一', 'Lv1 一阶卡面（倒酒动态，Lv5 解锁）+5%；Lv2 需 3 张，解锁回忆一「第一杯」+12%')
    print(scroll_to(0.2, 2.0)); time.sleep(3.5)
    m.mark('Lv3 二阶卡面 · Lv4 回忆二', 'Lv3 需 6 张，解锁二阶私密卡面 +22%；Lv4 需 12 张，解锁回忆二「为你留的那瓶」+34%')
    print(scroll_to(0.6, 2.5)); time.sleep(4)
    m.mark('Lv5 一阶动态 · Lv6 二阶动态', 'Lv5 需 20 张，一阶卡面动起来 +47%；Lv6 再 20 张，二阶动态卡面 +60%（累计 62 张满级）')
    print(scroll_to(1.0, 2.5)); time.sleep(4.5)
    ff.stdin.write(b'q'); ff.stdin.flush(); ff.wait()
    print(rr.compose(raw, m.steps, out, title='猜酒杯 · 赛米拉纪念卡「窖藏盛宴」v2', rules=[
        '本地服 3080 · Unity Play 原速实录 30fps · 2026-10-19',
        '纪念卡 110（卡号待定）· 本地配置未提交',
        '投放照挖孔卡 92：关卡 5~50 关 23 张 + 成就礼包 39 张 = 62 张满级',
        '属性照卡 93（射手）：射手攻击 +5% → +60%']))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

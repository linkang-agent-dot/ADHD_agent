# -*- coding: utf-8 -*-
"""猜酒杯独立 HUD 一轮回看录屏（10-20）：主界面入口 → 猜酒杯（顶栏 +）→ 锚点礼包 → 星际挚礼 → 星际争霸 → 酒窖通行证 → 成就礼包 → 套装页 → 船只装扮。
按窗口标题抓 Unity 画面（被别的窗口盖住也能抓），右侧标注面板走 x3_review_rec.compose。
前提：Unity 在 Play 且已进游戏；本地服 3080 四个活动已开。实例 ID 用 GM 查到的填在 IDS。
usage: python rec_winecup_hud.py <raw.mp4> <out.mp4> <x> <y> <w> <h> <窗口标题>
"""
import json, os, subprocess, sys, time
sys.path.insert(0, r'C:/ADHD_agent/KB/方法论/tools')
import x3_review_rec as rr

B = r'C:/ADHD_agent/KB/方法论/tools/unity_bridge.py'
IDS = {'winecup': 7698683180435374080, 'cum': 7698679108806377472, 'rank': 7698679070151671808, 'bp': 7698679349324546048}


def call(code):
    arg = json.dumps({'action': 'execute', 'code': code, 'safety_checks': False}, ensure_ascii=False)
    r = subprocess.run([sys.executable, B, 'call', 'execute_code', arg], capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    return r.stdout.decode('utf-8', 'replace')[-200:]


CLOSE_ALL = ('var keep=new System.Collections.Generic.HashSet<string>{"UIMain","UITopResource","UIGMButton","UIHUDMapWidgets","UIResourceFly","UIFloatTips"};'
             'var root=UnityEngine.GameObject.Find("UIRoot");string o="";'
             'for(int r=0;r<3;r++){for(int i=0;i<root.transform.childCount;i++){var c=root.transform.GetChild(i);if(!c.gameObject.activeSelf||!c.name.Contains("Shown"))continue;var n=c.name.Split(' ')[0];if(keep.Contains(n))continue;'
             'System.Type t=null;foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){t=a.GetType("UI."+n);if(t!=null)break;}if(t==null)continue;'
             'foreach(var m in typeof(UI.WndMgr).GetMethods())if(m.Name=="Hide"&&m.IsGenericMethodDefinition&&m.GetParameters().Length==0){m.MakeGenericMethod(t).Invoke(null,null);o+=n+" ";break;}}}'
             'return "closed:"+o;')


def open_actv(key):
    call('UI.UIHelper.OpenActivityPanel(%dL);return "o";' % IDS[key])


def main(raw, out, x, y, w, h, title):
    call(CLOSE_ALL)
    call('UI.WndMgr.Hide<UI.UIHeroExchangePack>();return "h";')
    time.sleep(2)
    call(CLOSE_ALL)
    time.sleep(1)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'gdigrab', '-framerate', '30', '-i', 'title=' + title,
                           '-vf', 'crop=%s:%s:%s:%s' % (w, h, x, y), '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '18', '-pix_fmt', 'yuv420p', raw],
                          stdin=subprocess.PIPE)
    time.sleep(0.8)
    m = rr.Marker()
    m.mark('主界面「船长的酒窖」独立入口', '新活动组 174：猜酒杯 + 星际挚礼 + 星际争霸 + 酒窖通行证')
    time.sleep(3)
    m.mark('猜酒杯：顶栏朗姆酒券带「+」', 'Item 9201001 配了获取途径 100990 ⇒ 顶栏自动出「+」；券不足倒酒也弹同一个礼包窗')
    open_actv('winecup')
    time.sleep(5)
    m.mark('点「+」→ 朗姆酒券补给锚点礼包', '920111-920115：$4.99/9.99/19.99/49.99/99.99 → 券 3/5/10/25/50 + 钻石 + VIP 点，限购 1/1/1/1/10，只在活动窗内')
    call('UI.UIHelper.ShowItemObtain(9201001L, 1);return "s";')
    time.sleep(6)
    # ☠ 类型 10 获取途径（礼包列表）打开的是 UIHeroExchangePack，不是 UIItemObtain；CLOSE_ALL 按类型名反射关不掉它
    call('UI.WndMgr.Hide<UI.UIHeroExchangePack>();return "h";')
    time.sleep(1)
    m.mark('星际挚礼（累充 $800 能量环流）', '橱窗上沿扩到进度框下方，模型顶部不再被遮；两态轮播')
    open_actv('cum')
    time.sleep(10)
    m.mark('星际争霸（猜酒杯耗券积分榜）', '头图=高级主城实机渲染；积分档 250/350/450 券分别送初级主城/启航之翼/巡航炮；满 430 上榜，前 20 名至尊未来战舰')
    open_actv('rank')
    time.sleep(7)
    m.mark('酒窖通行证', '1 张券=100 分，20 级×1500 分；页签图标换万圣南瓜徽章')
    open_actv('bp')
    time.sleep(6)
    call(CLOSE_ALL)
    m.mark('成就礼包（猜酒杯）', '顶栏「再前进 N 关」+ 酒窖横幅（修了安全区 Root 层路径）；新一期档位全锁，不沿用上一期')
    call('UI.WndMgr.Show<UI.UIMonopolyAchievementPkg>(new UI.UIMonopolyAchievementPkgData{ActivityId=%dL,ContentId=9201});return "a";' % IDS['winecup'])
    time.sleep(5)
    call('UI.WndMgr.Hide<UI.UIMonopolyAchievementPkg>();return "h";')
    m.mark('主城套装页', '只剩星际穿越（苍龙引雷 1002 已下掉）')
    call('UI.UIPlayerSkin.OpenSuitPreview(1001);return "s";')
    time.sleep(5)
    call('UI.WndMgr.Hide<UI.UIPlayerSkin>();return "h";')
    m.mark('船只装扮', '皮肤套装页签已隐藏，只剩装扮 / 航行特效')
    call('UI.WndMgr.Show<UI.UIShipPersonalization>();return "p";')
    time.sleep(4)
    call('UI.WndMgr.Hide<UI.UIShipPersonalization>();return "h";')
    time.sleep(1)
    ff.stdin.write(b'q'); ff.stdin.flush(); ff.wait()
    print(rr.compose(raw, m.steps, out, title='万圣 · 猜酒杯独立 HUD 一轮回看', rules=[
        '本地服 3080 · Unity Play 原速实录 30fps · 2026-10-20',
        '配置 !4042/!4043/!4044/!4046/!4049 已合 dev_festival',
        '星际穿越：初级主城/翼/炮=积分档 250/350/450；高级主城=榜前 20；能量环流=星际挚礼 $800',
        '关卡 L40/L50/L60 原位改万能传奇信物 52003']))


if __name__ == '__main__':
    main(*sys.argv[1:8])

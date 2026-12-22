"""海妖阶段奖改版 !5024 + 挖孔入口居中 — 最终连续录屏（30978/本地3080）。
前置（录屏外、已存档）：服务端已清 30978@106031 allSubActivityFinished；GM 仅把 106031 积分造到 2399。
内容：阶段页(视频/榜奖条下移只2个/7d角标/7档) → 普通版详情弹窗(普通海兽模型) → 挖孔主界面(入口居中) → 真实挖1格跨2400 → 原生领取2400档(纪念卡x4) → 弹窗+背包 → 重登 → 服务端拒绝重放。"""
from pathlib import Path
import sys, json, time, datetime, traceback, re
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as shot, x3_game_rec as rec, x3_review_rec as rr

ROOT = Path(r'D:\X3SirenStageV2_20261104')
RUN = ROOT / ('final_' + datetime.datetime.now().strftime('%H%M%S')); RUN.mkdir()
OUT = Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\普通紫色_高级橙色_20261030\阶段奖改版_20261104')
STAGE = 7702295024593010688
LOG = Path(r'C:\x3-project\server\GameServer\bin\Debug\net8.0\logs\game-3080.20261104.log')
PAGE = 'var r=System.Array.Find(UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>(),t=>t.name.StartsWith("UIActvScoreTemplate [state: Shown"));if(r==null)throw new System.Exception("no visible score page");'
PROBE = 'return System.Array.Find(UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>(),t=>t.name.StartsWith("%s [state: Shown"))!=null;'

def call(c):
    v, raw = shot.call(c)
    if v is None and '"success":false' in raw.replace(' ', ''):
        raise RuntimeError(raw[:500])
    return v

def save(n, d): (RUN / (n + '.json')).write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
def shotp(n): shot.shot(str(RUN / (n + '.png')))

STATE = ('if(Logic.G.PlayerID==0)return new{uid=0L,score=0L,shovels=0L,card=0L,s107=""};'
         'var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var x=a.GetActivityData(%dL);var s=Logic.G.Player.GetMeta<Logic.StorageMeta>();'
         'System.Func<int,string> st=id=>x.finishSubItems.TryGetValue(id,out var f)?(f.received?"received":(f.finished?"finished":"none")):"none";'
         'return new{uid=Logic.G.PlayerID,sid=Logic.G.ServerID,score=x.progressScore,shovels=s.GetItemNum(8501001),card=s.GetItemNum(180092),flag=x.allSubActivityFinished,s103=st(603103),s106=st(603106),s107=st(603107)};') % STAGE

def state(n=None):
    s = call(STATE)
    if n: save(n, s)
    return s

def until(pred, limit=20):
    end = time.monotonic() + limit; s = None
    while time.monotonic() < end:
        try:
            s = state()
            if pred(s): return s
        except Exception:
            pass
        time.sleep(.7)
    raise AssertionError(f'until timeout: {s}')

def register_dk():
    code = ('var f=typeof(TFW.DisplayKeyExtension).GetField("sDisplayKeyAsset",System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.NonPublic);TFW.DisplayKeyExtension.HasDisplayKeyAsset("DK_x");'
            'var d=(System.Collections.Generic.Dictionary<string,TFW.H1DisplayPath>)f.GetValue(null);'
            'var m=new System.Collections.Generic.Dictionary<string,string>{{"DK_video_siren_gold_tiamat_coronation_idle_v5","Assets/Res/Video/VideoRes/video_siren_gold_tiamat_coronation_idle_v5.mp4"},{"DK_Mecha_SeaDragon_Ordinary","Assets/Res/Unit/WorldMap/Kraken/SeaDragon/Mecha_SeaDragon_Ordinary.prefab"}};'
            'foreach(var kv in m){if(!d.ContainsKey(kv.Key))d[kv.Key]=new TFW.H1DisplayPath{key=kv.Key,objPath=kv.Value};TFW.DisplayKeyExtension.MarkDisplayKeyAsValid(kv.Key);}'
            'return TFW.DisplayKeyExtension.HasDisplayKeyAsset("DK_video_siren_gold_tiamat_coronation_idle_v5")&&TFW.DisplayKeyExtension.HasDisplayKeyAsset("DK_Mecha_SeaDragon_Ordinary");')
    return call(code)

def wait_shown(name, limit=8):
    end = time.monotonic() + limit
    while time.monotonic() < end:
        if call(PROBE % name) is True: return True
        time.sleep(0.5)
    return False

def open_activity(aid, page):
    for _ in range(4):
        call(f'UI.WndMgr.ClearPushes();UI.WndMgr.Hide("UINpcDialogue");UI.WndMgr.Hide("UIItemReceive");UI.WndMgr.Hide("UIPackCommonPop");UI.WndMgr.Hide("UIMechaSkinPreview");UI.UIHelper.OpenActivityPanel({aid}L,false);return 1;')
        if wait_shown(page):
            time.sleep(1.2); return
    raise RuntimeError(page + ' never shown')

def scroll_to(i, t=0.6):
    call(PAGE + f'var s=r.Find("Root/Animation/Page/List").GetComponent<UnityEngine.UI.LoopVerticalScrollRect>();s.ScrollToCellWithinTime({i},{t}f);return 1;'); time.sleep(t + 0.6)

def press(go_expr):
    # EventTriggerListener 要先收到 PointerDown 才认 Click（11-04 实测：只发 Click 不触发）
    return call(go_expr + 'var e=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current){button=UnityEngine.EventSystems.PointerEventData.InputButton.Left,pointerPress=b.gameObject,pointerEnter=b.gameObject,eligibleForClick=true};'
                'UnityEngine.EventSystems.ExecuteEvents.Execute(b.gameObject,e,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);'
                'UnityEngine.EventSystems.ExecuteEvents.Execute(b.gameObject,e,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);'
                'UnityEngine.EventSystems.ExecuteEvents.Execute(b.gameObject,e,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);return b.name;')

def layout():
    return call(PAGE + 'var v=r.Find("Root/ShowcaseVideoRoot");var top=r.Find("Root/Animation/Top") as UnityEngine.RectTransform;var rank=r.Find("Root/Animation/Top/ActvRank") as UnityEngine.RectTransform;'
                'var cells=0;foreach(UnityEngine.Transform c in rank.Find("RewardList/View/Content"))if(c.gameObject.activeSelf)cells++;'
                'return new{video=v.gameObject.activeSelf,topH=top.rect.height,rankPos=rank.anchoredPosition.ToString(),rankW=rank.rect.width,rankCells=cells,btnRank=rank.Find("BtnRank").gameObject.activeInHierarchy};')

def hud_layout():
    return call('var r=System.Array.Find(UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>(),t=>t.name.StartsWith("UIDigKeys [state: Shown"));var row=r.Find("Root/HudRow");var sb=new System.Text.StringBuilder();'
                'foreach(UnityEngine.RectTransform c in row){if(!c.gameObject.activeSelf){sb.Append(c.name+"(off) ");continue;}sb.Append(c.name+"@"+c.anchoredPosition.x.ToString("F0")+" ");}'
                'float minx=float.MaxValue,maxx=float.MinValue;foreach(UnityEngine.RectTransform c in row){if(!c.gameObject.activeSelf)continue;minx=System.Math.Min(minx,c.anchoredPosition.x-c.rect.width/2);maxx=System.Math.Max(maxx,c.anchoredPosition.x+c.rect.width/2);}'
                'return new{kids=sb.ToString(),left=minx,right=1080-maxx};')

def real_dig():
    did = int(call('var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();foreach(var i in a.GetActivityIdsByCfgID(108502))return i.ToString();return "0";'))
    cell = call(f'var d=Logic.G.Player.GetMeta<Logic.ActivityMeta>().GetActivityData({did}L).digKeysData;var lv=GameCommon.Cfg.CActvDigKeysLevel.Instance;'
                'int rows=0,cols=0;foreach(var kv in lv.Configs){if(kv.Value.Level==d.levelId&&kv.Value.LevelType==1){rows=kv.Value.BoardRows;cols=kv.Value.BoardCols;break;}}'
                'if(rows==0){rows=5;cols=5;}var used=new System.Collections.Generic.HashSet<int>();foreach(var p in d.dugPoints)used.Add(p.row*100+p.col);foreach(var p in d.blocksPoints)used.Add(p.row*100+p.col);'
                'for(int rr=0;rr<rows;rr++)for(int cc=0;cc<cols;cc++)if(!used.Contains(rr*100+cc))return new{level=d.levelId,row=rr,col=cc};return new{level=d.levelId,row=-1,col=-1};')
    save('dig_cell', cell); assert cell['row'] >= 0, cell
    call(f'return Logic.G.Player.GetMeta<Logic.ActivityMeta>().ReqDoDigKeysDig({did}L,{cell["row"]},{cell["col"]}).ToString();')
    return did, cell

offset = LOG.stat().st_size
marker = None; started = False; failure = None
try:
    print('dk', register_dk(), flush=True)
    before = state('before'); print(before, flush=True)
    assert before['uid'] == 30978 and before['score'] == 2399 and before['s107'] == 'none' and before['flag'] is False, before
    did = int(call('var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();foreach(var i in a.GetActivityIdsByCfgID(108502))return i.ToString();return "0";'))
    open_activity(STAGE, 'UIActvScoreTemplate'); scroll_to(0, 0.2)
    save('brief', {'account': '30978/本地3080', 'log_offset': offset, 'before': before})
    assert 'rec started' in str(rec.start(str(RUN / 'frames'), fps=24, width=720)); started = True
    marker = rr.Marker()
    lay = layout(); save('layout_stage', lay)
    marker.mark('阶段页：顶部至尊加冕视频', f'顶部区加高380；榜奖条下移紧贴积分行，只显示前{lay["rankCells"]}个奖励（世界排名入口保留）。', verdict='ok'); time.sleep(5); shotp('01_stage_top')
    marker.mark('阶段列表：7档按门槛排序', '2400档(卡x4)待达成在前，已领100/300/650/1000/1200/1800沉底。', verdict='ok'); scroll_to(3); time.sleep(2)
    scroll_to(5); time.sleep(1.5); shotp('02_stage_7d')
    marker.mark('7天普通版「7d」角标', '650档奖励里的普通版7天(54008)显示7d角标，同VIP7天/外观7d现有样式（Item.Subtitle）。', verdict='ok'); time.sleep(4)
    marker.mark('普通版皮肤详情', '打开普通版(永久)详情：小窗为普通版独立海兽模型SeaDragon_Ordinary（df11资源）。', verdict='warn')
    call('UI.WndMgr.Show<UI.UIMechaSkinPreview>(new UI.UIMechaSkinPreviewData{itemCfgID=54007});return 1;'); wait_shown('UIMechaSkinPreview'); time.sleep(4); shotp('03_popup_ordinary')
    marker.mark('普通版小窗完整显示', '海兽完整在框内，不再是本体红龙被裁切（共享主仓缺df11资源导致，已叠加验证）。', verdict='ok'); time.sleep(3)
    call('UI.WndMgr.Hide("UIMechaSkinPreview");return 1;'); time.sleep(1)
    marker.mark('进入深渊探宝主界面', '原生活动入口。', verdict='warn')
    open_activity(did, 'UIDigKeys'); time.sleep(1)
    hud = hud_layout(); save('hud_layout', hud); shotp('04_dig_hud')
    marker.mark('入口一排已居中', f'无榜(RankID=0)时RankHud整格关闭；存钱罐/礼包/成就礼包/本期大奖左右留白 {hud["left"]:.0f}/{hud["right"]:.0f}。', verdict='ok'); time.sleep(4)
    marker.mark('真实挖一格', '2399分，挖当前关一个空格，消耗1铲，跨过2400。', verdict='warn')
    _, cell = real_dig()
    s = until(lambda x: x['score'] == 2400 and x['s107'] == 'finished'); save('after_dig', s)
    open_activity(STAGE, 'UIActvScoreTemplate'); scroll_to(0, 0.2)
    marker.mark('2400档可领取', f'2400分、铲{before["shovels"]}→{s["shovels"]}；2400档变为领取。', verdict='ok'); time.sleep(3); shotp('05_2400_ready')
    marker.mark('原生按钮领取2400档', '点2400档「领取」（本活动为一键领取）。', verdict='warn')
    print(press(PAGE + 'var b=System.Array.Find(r.Find("Root/Animation/Page/List/View").GetComponentsInChildren<UnityEngine.Transform>(false),t=>t.name=="btn_Claim");if(b==null)throw new System.Exception("no btn_Claim");'), flush=True)
    s = until(lambda x: x['s107'] == 'received' and x['card'] == before['card'] + 4); save('after_claim', s)
    time.sleep(1); shotp('06_claim_popup')
    marker.mark('2400档到账', f'奖励弹窗；背包纪念卡180092 {before["card"]}→{s["card"]}(+4)；603107已领。', verdict='ok'); time.sleep(4)
    call('UI.WndMgr.Hide("UIItemReceive");return 1;')
    marker.mark('真实断线重登', '原生 Disconnect + StartupAsync，同一账号。', verdict='warn')
    call('Network.ReconnectedManager.Instance.NeedAutoReconnect=false;Network.NetManager.Instance.Disconnect("SirenStageV2Relogin");Cysharp.Threading.Tasks.UniTaskExtensions.Forget(Logic.GameApp.I.StartupAsync());return 1;')
    time.sleep(6)
    s2 = until(lambda x: x.get('uid') == 30978 and x.get('s107') == 'received', 90); save('after_relogin', s2)
    register_dk(); open_activity(STAGE, 'UIActvScoreTemplate'); scroll_to(0, 0.2)
    marker.mark('重登持久化通过', f'2400分；7档全部已领、纪念卡{s2["card"]}保留；顶部视频仍播放。', verdict='ok'); time.sleep(4); shotp('07_after_relogin')
    marker.mark('服务端重复领奖探针', '直发603107领取协议一次，绕过客户端已领校验。', verdict='warn')
    call(f'Logic.G.Player.SendGameMsg(new cspb.ReceiveActivityRewardReq{{activityId={STAGE}L,subId=603107}});return 1;'); time.sleep(3)
    rep = state('after_replay'); assert rep['card'] == s2['card'] and rep['s107'] == 'received', rep
    with LOG.open('rb') as f:
        f.seek(offset); lines = f.read().decode('utf-8', 'replace').splitlines()
    rel = [l for l in lines if '30978' in l and any(t in l for t in ['ReceiveActivityReward', 'ReceiveAllBattlePassActivityReward', 'DoDigKeysDig', 'LoginAck'])]
    (RUN / 'server_evidence.log').write_text('\n'.join(rel), encoding='utf-8')
    rej = [l for l in rel if 'ReceiveActivityRewardAck' in l]
    errs = [re.search(r'"errCode":(\d+)', l).group(1) for l in rej if re.search(r'"errCode":(\d+)', l)]
    save('replay_acks', {'errs': errs, 'lines': rej})
    assert errs and errs[-1] != '0', ('replay not rejected', errs)
    marker.mark('服务端拒绝重放', f'领取Ack errCode={errs[-1]}；纪念卡数量不变={rep["card"]}。', verdict='ok'); time.sleep(3)
except Exception as exc:
    failure = repr(exc); save('failure', {'error': failure, 'traceback': traceback.format_exc()}); print(traceback.format_exc(), flush=True)
    if marker: marker.mark('本轮未通过', str(exc)[:160], verdict='bug')
finally:
    if started: print(rec.stop(), flush=True)
    if marker: save('markers', marker.steps)
if marker:
    print(rec.build(str(RUN / 'frames'), str(RUN / 'raw.mp4')), flush=True)
    video = OUT / ('海妖阶段奖改版_FINAL候选_阶段页弹窗挖孔居中真领2400_' + RUN.name + '.mp4')
    print(rr.compose(str(RUN / 'raw.mp4'), marker.steps, str(video), title='海妖阶段奖改版｜阶段页＋普通版弹窗＋挖孔居中＋真领2400',
                     rules=['!5024 b384c1f5 + 挖孔居中分支 临时叠加；30978/本地3080', 'GM仅造2399；挖格/领取走真实业务', '服务端仅清该号 allSubActivityFinished（leader批准）']), flush=True)
    save('final', {'video': str(video), 'failure': failure, 'run': str(RUN)})
print('RESULT', RUN, failure, flush=True)
if failure: raise SystemExit(1)

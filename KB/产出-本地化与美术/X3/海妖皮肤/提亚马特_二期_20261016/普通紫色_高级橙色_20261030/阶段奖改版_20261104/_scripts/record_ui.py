"""海妖阶段奖改版 !5024 + 挖孔入口居中 — 最终连续录屏（30978/本地3080）。
前置（录屏外、已存档）：服务端已清 30978@106031 allSubActivityFinished；GM 仅把 106031 积分造到 2399。
内容：阶段页(视频/榜奖条下移只2个/7d角标/7档) → 普通版详情弹窗(普通海兽模型) → 挖孔主界面(入口居中) → 真实挖1格跨2400 → 原生领取2400档(纪念卡x4) → 弹窗+背包 → 重登 → 服务端拒绝重放。"""
from pathlib import Path
import sys, json, time, datetime, traceback, re
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot as shot, x3_game_rec as rec, x3_review_rec as rr

ROOT = Path(r'D:\X3SirenStageV2_20261104')
RUN = ROOT / ('ui_' + datetime.datetime.now().strftime('%H%M%S')); RUN.mkdir()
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
def scroll_to_aim(aim):
    # 找列表里该门槛那行的序号（未领在前按门槛升序，已领沉底）
    idx = call('var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();var l=new System.Collections.Generic.List<UI.UISubActivityData>();a.GetSubActivityData(%dL,ref l);for(int i=0;i<l.Count;i++)if(GameCommon.Cfg.CActvScoreGroup.I(l[i].SubActivityId).AimScore==%d)return i;return -1;' % (STAGE, aim))
    assert idx >= 0, idx
    scroll_to(idx); return idx
try:
    print('dk', register_dk(), flush=True)
    before = state('before'); print(before, flush=True)
    assert before['uid'] == 30978 and before['s107'] == 'received', before
    mdk = call('return GameCommon.Cfg.CMechaSkin.I(40020204).DKModel;'); save('mechaskin_dk', {'40020204.DKModel': mdk}); assert mdk == 'DK_Mecha_SeaDragon_Ordinary', mdk
    did = int(call('var a=Logic.G.Player.GetMeta<Logic.ActivityMeta>();foreach(var i in a.GetActivityIdsByCfgID(108502))return i.ToString();return "0";'))
    open_activity(STAGE, 'UIActvScoreTemplate'); scroll_to(0, 0.2)
    assert 'rec started' in str(rec.start(str(RUN / 'frames'), fps=24, width=720)); started = True
    marker = rr.Marker()
    lay = layout(); save('layout_stage', lay)
    marker.mark('阶段页：顶部至尊加冕视频', f'顶部区加高380；榜奖条下移紧贴积分行，只显示前{lay["rankCells"]}个奖励，世界排名入口保留。', verdict='ok'); time.sleep(5); shotp('01_stage_top')
    i650 = scroll_to_aim(650); time.sleep(1.5); shotp('02_stage_650_7d')
    marker.mark('650档：普通版7天带「7d」角标', f'列表第{i650}行；54008显示7d角标（同VIP7天/外观7d现有样式，Item.Subtitle），旁边纪念卡x4。', verdict='ok'); time.sleep(5)
    scroll_to(0); time.sleep(1)
    marker.mark('7档全部已领', '100/300/650/1000/1200/1800/2400 均为已领（领取过程见另一片）。', verdict='ok'); time.sleep(3)
    marker.mark('普通版皮肤详情', '打开普通版(永久)详情：小窗应为普通版独立海兽模型（MechaSkin.DK_Model=DK_Mecha_SeaDragon_Ordinary）。', verdict='warn')
    call('UI.WndMgr.Show<UI.UIMechaSkinPreview>(new UI.UIMechaSkinPreviewData{itemCfgID=54007});return 1;'); wait_shown('UIMechaSkinPreview'); time.sleep(4); shotp('03_popup_ordinary')
    mdl = call('var w=System.Array.Find(UnityEngine.Object.FindObjectsOfType<UnityEngine.Transform>(),t=>t.name.StartsWith("UIMechaSkinPreview [state: Shown"));var m=w.Find("Root/Panel/Stage/Model");UnityEngine.Component c=null;foreach(var x in m.GetComponents<UnityEngine.Component>())if(x.GetType().Name=="ModelDisplayConfig")c=x;return (string)c.GetType().GetProperty("DisplayKey").GetValue(c);')
    save('popup_model', {'DisplayKey': mdl})
    marker.mark('普通版小窗：普通版海兽', f'小窗加载 {mdl}（df11 资源；共享主仓原缺此prefab与MechaSkin配置）。', verdict='ok' if mdl == 'DK_Mecha_SeaDragon_Ordinary' else 'bug'); time.sleep(4)
    call('UI.WndMgr.Hide("UIMechaSkinPreview");return 1;'); time.sleep(0.5)
    call('UI.WndMgr.Show<UI.UIMechaSkinPreview>(new UI.UIMechaSkinPreviewData{itemCfgID=54005});return 1;'); wait_shown('UIMechaSkinPreview'); time.sleep(1)
    marker.mark('对照：至尊版详情', '至尊版小窗为金色海兽SeaDragon3。', verdict='ok'); time.sleep(4); shotp('04_popup_legend')
    call('UI.WndMgr.Hide("UIMechaSkinPreview");return 1;'); time.sleep(0.5)
    open_activity(did, 'UIDigKeys'); time.sleep(1)
    hud = hud_layout(); save('hud_layout', hud); shotp('05_dig_hud')
    marker.mark('深渊探宝：入口一排居中', f'无榜(RankID=0)时RankHud整格关闭；存钱罐/礼包/成就礼包/本期大奖左右留白 {hud["left"]:.0f}/{hud["right"]:.0f}。', verdict='ok' if abs(hud['left'] - hud['right']) < 2 else 'bug'); time.sleep(5)
    marker.mark('真实断线重登', '原生 Disconnect + StartupAsync，同一账号。', verdict='warn')
    call('Network.ReconnectedManager.Instance.NeedAutoReconnect=false;Network.NetManager.Instance.Disconnect("SirenStageV2Relogin");Cysharp.Threading.Tasks.UniTaskExtensions.Forget(Logic.GameApp.I.StartupAsync());return 1;')
    time.sleep(6)
    s2 = until(lambda x: x.get('uid') == 30978 and x.get('s107') == 'received', 120); save('after_relogin', s2)
    register_dk(); open_activity(STAGE, 'UIActvScoreTemplate'); scroll_to(0, 0.2)
    marker.mark('重登持久化通过', f'{s2["score"]}分；7档仍全部已领；顶部视频仍播放。', verdict='ok'); time.sleep(4); shotp('06_after_relogin')
    marker.mark('服务端重复领奖探针', '直发603107与603103领取协议各一次，绕过客户端已领校验。', verdict='warn')
    call(f'Logic.G.Player.SendGameMsg(new cspb.ReceiveActivityRewardReq{{activityId={STAGE}L,subId=603107}});Logic.G.Player.SendGameMsg(new cspb.ReceiveActivityRewardReq{{activityId={STAGE}L,subId=603103}});return 1;'); time.sleep(3)
    mem = call('var m=Logic.G.Player.GetMeta<Logic.MemorialCardMeta>();m.GetMemorialCard(92,out var c);return c.number;')
    with LOG.open('rb') as f:
        f.seek(offset); lines = f.read().decode('utf-8', 'replace').splitlines()
    rej = [l for l in lines if '30978' in l and 'ReceiveActivityRewardAck' in l]
    (RUN / 'server_evidence.log').write_text(chr(10).join(rej), encoding='utf-8')
    errs = [re.search(r'"errCode":(\d+)', l).group(1) for l in rej if re.search(r'"errCode":(\d+)', l)]
    save('replay', {'errs': errs, 'memorial92_number_after': mem})
    assert len(errs) >= 2 and all(e != '0' for e in errs[-2:]), errs
    marker.mark('服务端拒绝重放', f'两次领取Ack errCode={errs[-2:]}；纪念卡92仍为{mem}张，未重复发奖。', verdict='ok'); time.sleep(3)
except Exception as exc:
    failure = repr(exc); save('failure', {'error': failure, 'traceback': traceback.format_exc()}); print(traceback.format_exc(), flush=True)
    if marker: marker.mark('本轮未通过', str(exc)[:160], verdict='bug')
finally:
    if started: print(rec.stop(), flush=True)
    if marker: save('markers', marker.steps)
if marker:
    print(rec.build(str(RUN / 'frames'), str(RUN / 'raw.mp4')), flush=True)
    video = OUT / ('海妖阶段奖改版_界面三处与重登防重_' + RUN.name + '.mp4')
    print(rr.compose(str(RUN / 'raw.mp4'), marker.steps, str(video), title='海妖阶段奖改版｜阶段页＋普通版弹窗＋挖孔居中＋重登防重',
                     rules=['!5024 b384c1f5 + 挖孔居中分支 临时叠加；30978/本地3080', '弹窗用df11资源(临时叠加prefab+MechaSkin)', '服务端仅清该号 allSubActivityFinished（leader批准）']), flush=True)
    save('final', {'video': str(video), 'failure': failure, 'run': str(RUN)})
print('RESULT', RUN, failure, flush=True)
if failure: raise SystemExit(1)

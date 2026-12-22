"""Continuous real Unity pointer-event checks through the existing HTTP bridge."""
import json
from pathlib import Path
import sys,time
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent))
import runtime as rt
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
import x3_game_rec as rec
import x3_review_rec as rr


def run(code,name):
    r=rt.call(code,name)
    assert r.get('ok') and r.get('result',{}).get('success'), r
    value=r['result']['data'].get('result')
    assert not isinstance(value,str) or not value.startswith('ERROR'),value
    return value


def recorder_call(code):
    r=rt.call(code,'recorder-last')
    return r.get('result',{}).get('data',{}).get('result'),json.dumps(r)


def shot(name):
    p=ROOT/(name+'-prefab-v4.png')
    run('UnityEngine.ScreenCapture.CaptureScreenshot(@"'+str(p)+'");return "capture queued";',name+'-shot')
    for _ in range(25):
        if p.exists() and p.stat().st_size>0:return p
        time.sleep(.2)
    raise RuntimeError('Screenshot did not arrive: '+str(p))


CLICK='var clickTarget={target};if(!clickTarget.activeInHierarchy)return "ERROR inactive target";var pointer=new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);UnityEngine.EventSystems.ExecuteEvents.Execute(clickTarget,pointer,UnityEngine.EventSystems.ExecuteEvents.pointerDownHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(clickTarget,pointer,UnityEngine.EventSystems.ExecuteEvents.pointerUpHandler);UnityEngine.EventSystems.ExecuteEvents.Execute(clickTarget,pointer,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);'
W='var w=UI.WndMgr.Get<UI.UICardBookHandbook>();if(w==null)return "ERROR no handbook";var wgo=(UnityEngine.GameObject)w.GetType().GetProperty("GameObject",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic).GetValue(w);'
GRID='var grid=wgo.transform.Find("Content/Page/GridViewport/Grid");'
RESULT='var d=UI.WndMgr.Get<UI.UIFirstGetCard>();return d==null?"ERROR no detail":("detail="+d.Data.Data.CfgID+" num="+d.Data.Data.Num);'


def click_slot(name,index=0):
    code=W+GRID+'int wanted='+str(index)+';int current=0;UnityEngine.GameObject target=null;foreach(UnityEngine.Transform s in grid){if(s.gameObject.activeInHierarchy){var c=s.Find("Card");if(c!=null){if(current++==wanted){target=c.gameObject;break;}}}}if(target==null)return "ERROR no card";'+CLICK.format(target='target')+'return "card pointerClick sent";'
    run(code,name+'-click')
    time.sleep(1.5)
    result=run(RESULT,name+'-result')
    assert result.startswith('detail='),result
    shot(name)
    return result


def close_detail():
    run('UI.WndMgr.Hide(typeof(UI.UIFirstGetCard));return "closed detail";','close-detail')
    time.sleep(.4)


if __name__=='__main__':
    # Confirm real login and the precise loaded repair before recording.
    print(run('return "uid="+Logic.G.PlayerID+" book="+CardBook.CardMgr.Instance.GetCardBookIdAuto()+" mvid="+typeof(UI.UICardBookHandbook).Assembly.ManifestModule.ModuleVersionId;','login-version'))
    opened=run('if(Logic.G.PlayerID<=0)return "ERROR not logged in";UI.WndMgr.ClearPushes();var group=CardBook.CardMgr.Instance.GetCardBookGroup(1081002,0);UI.WndMgr.Show<UI.UICardBookHandbook>(new UI.UICardBookHandbookData{BookId=1081002,GroupId=group});return "opened handbook with actual book/group data";','open-handbook')
    assert opened.startswith('opened'),opened
    time.sleep(2)
    info=run(W+GRID+'var sb=new System.Text.StringBuilder();foreach(UnityEngine.Transform s in grid){var v=s.GetComponentInChildren<UI.MiniGameCardItem>(true);if(v!=null)sb.AppendLine(s.name+" active="+s.gameObject.activeInHierarchy+" bound="+(v.TriggerListener!=null));}return sb.ToString();','slot-bindings')
    assert 'bound=True' in info and 'bound=False' not in info,info
    rec.s.call=recorder_call
    raw=ROOT/'frames-prefab-v4'
    assert not raw.exists(),'Use a new frame directory; do not delete historical frames'
    results={}
    started=False
    try:
        result=rec.start(str(raw),fps=24,width=540)
        assert 'rec started' in str(result),result
        started=True
        marker=rr.Marker()
        marker.mark('普通手册','原生卡位点击打开详情，数据来自当前登录玩家',verdict='warn',issue='检查中')
        shot('normal-handbook')
        results['normal']=click_slot('normal-detail')
        marker.mark('普通页详情打开',results['normal'])
        close_detail()
        run(W+CLICK.format(target='wgo.transform.Find("Content/Page/BookTabs/TabBlack").gameObject')+'return "black tab pointerClick sent";','black-tab')
        time.sleep(.8)
        marker.mark('黑金手册','通过现有页签按钮切换后，再点卡位',verdict='warn',issue='检查中')
        shot('black-handbook')
        results['black']=click_slot('black-detail')
        marker.mark('黑金页详情打开',results['black'])
        close_detail()
        run(W+CLICK.format(target='wgo.transform.Find("Content/Chapters").GetChild(1).gameObject')+'return "chapter 2 bookmark pointerClick sent";','next-chapter')
        time.sleep(1)
        marker.mark('切换章节','复用卡位后验证详情跟随新的卡片')
        results['next']=click_slot('next-detail')
        assert results['next']!=results['black'],'Next chapter still showing old card'
        marker.mark('新章节详情打开',results['next'])
        close_detail()
        run(W+CLICK.format(target='wgo.transform.Find("Content/Page/BookTabs/TabNormal").gameObject')+'return "normal tab pointerClick sent";','normal-again')
        time.sleep(.5)
        results['normal_again']=click_slot('normal-again-detail')
        marker.mark('切回普通页',results['normal_again'])
        close_detail()
        run(W+CLICK.format(target='wgo.transform.Find("Content/Chapters").GetChild(0).gameObject')+'return "chapter 1 bookmark";','prev-for-all-nine')
        time.sleep(.8)
        coverage=[]
        for index in range(9):
            run(W+'w.GetType().GetMethod("ScrollToSlot",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).Invoke(w,new object[]{'+str(index)+'});return "scrolled to slot";','scroll-'+str(index))
            time.sleep(.25)
            marker.mark('逐格点击 '+str(index+1)+'/9','验证原模板首格及所有克隆格',verdict='warn',issue='检查中')
            result=click_slot('slot-'+str(index+1),index)
            coverage.append({'slot':index+1,'detail':result})
            marker.mark('第'+str(index+1)+'格通过',result)
            close_detail()
        assert len({x['detail'].split()[0] for x in coverage})==9,coverage
        (ROOT/'coverage.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2),encoding='utf-8')
        time.sleep(1)
    finally:
        rec.stop()
    (ROOT/'smoke-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'steps-raw.json').write_text(json.dumps(marker.steps,ensure_ascii=False,indent=2),encoding='utf-8')
    print(rec.build(str(raw),str(ROOT/'handbook-raw.mp4')))
    print(rr.compose(str(ROOT/'handbook-raw.mp4'),marker.steps,str(ROOT/'鉴赏家手册_卡位点击验证.mp4'),title='鉴赏家手册卡位点击验证',rules=['手册prefab预绑定；旧3行C#已撤','原生按下/抬起/点击；两页签及逐格验证','不执行支付、领奖或聊天发送']))

"""Prepare one read-only dry-run per AO; production submission is not supported."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
from collect_w3 import ROOT,save

SESSION='01a1f1a8-9113-7120-acd3-c9bf2246cb81'
SCRIPT=Path.home()/'.claude/skills/igame-x3-activity-deploy/submit-cross-server.js'
snap=json.loads((ROOT/'source_snapshot.json').read_text(encoding='utf-8'))
cfg=json.loads((ROOT/'configuration_verification.json').read_text(encoding='utf-8'))
orders=json.loads((ROOT/'orders_all.json').read_text(encoding='utf-8'))
groups=json.loads((ROOT/'tables.json').read_text(encoding='utf-8'))['master']['ActvOnline__ActvGroupSchedule']
servers=snap['servers']
assert len(servers)==len(set(servers))==82
plans=[
 (105609,'黑五之约·拜访','11-30','12-06',0,0,'11-29','main','TC1519已对齐11-30起7天；AO105609仍需独立提单。df/master已为阶段8币/拜访1币；11-30前加载!5905包含的新配置和门头资源，audit旧快照不含换币改动'),
 (101412,'黑五签到','11-30','12-06',0,0,'11-29','main','与103791同窗；签到奖励老虎机币和第7天表情及ItemRecycle需正式配置生效；11-26计划DLC的实际发布状态待确认'),
 (103791,'星辰命运轮·老虎机','11-30','12-06',1,1,'11-29','main','CrossServerRank=1、RankID103791，82服同一跨服组；自动带开103792/103793，不另提。v2及第6轮代码/配置与视频资源DLC在11-30前实际部署；audit基础440回收不计分修复须11-23前部署/热更'),
 (102818,'航海P4','11-30','12-06',0,0,'11-29','main','自动带开101361/101844/100656/103911；与独立BP102276及每日礼包103017同窗。P3结束后接续，P4为独立AO可提前提未来窗，无需等P3结束；1057/1058/1202回收链须正式服加载'),
 (102276,'航海P4巡航通行证【补漏】','11-30','12-06',0,0,'11-29','added','原派单遗漏；现查AO备注明确P4、ContentID2277；不在102818的GroupSchedule中，须独立同窗同82服提单；对应配置及DLC正式服生效'),
 (106151,'3735英雄期','11-30','12-02',0,0,'11-29','main','沿已定4/3/4轮换，衔接海妖106150（11-29结束）、船只106152（12-03开）；3735专页代码/配置/DLC实际生效；不挂两类券'),
 (103017,'W3每日礼包','11-30','12-06',0,0,'11-29','main','本轮新鲜核对df/master为日包罗盘10+老虎机币25+钻2500+VIP道具25，满购大奖仅币125；11-30前加载!5905最新配置及配套资源；dev/audit仍旧奖励，不能仅部署audit；须与102818及103791同窗'),
 (103746,'折扣券第2期','12-02','12-04',0,0,'12-01','main','独立AO103746、CouponRebate=1,10；与一期103745不重叠，双倍券12-01结束后二期12-02开。依赖11-23前audit基础服务端部署重启+配套DLC（列变更不能只热更），开启前确认新配置实际加载及券价位SKU'),
 (106152,'3735船只期','12-03','12-06',0,0,'12-02','main','沿已定3735轮换，与106151首尾相接不重叠；3735专页资源/配置正式生效，不挂两类券'),
 (101051,'限时抢购第2期【补漏·运营控制】','12-05','12-06',0,0,'12-04','operator','现役排期列有此项，原派单遗漏；AO101051/ContentID8212。仅列待运营确认：总窗12-05~06；每天UTC02/10/18各2小时，每场每档限1。ac/rk沿首期101049现单15464为0/0；货架/阶段奖励正式配置加载后才可提交'),
]

def ms(s,end=False):
    return int(dt.datetime.fromisoformat('2026-'+s+('T23:59:59+00:00' if end else 'T00:00:00+00:00')).timestamp()*1000)
def fmt(m,offset=0):return (dt.datetime.fromtimestamp(m/1000,dt.UTC)+dt.timedelta(hours=offset)).strftime('%m-%d %H:%M:%S')

if __name__=='__main__':
    results=[]
    for i,(ao,name,start,end,ac,rk,deadline,category,prereq) in enumerate(plans,1):
        source=cfg['branches']['master']['ao'][str(ao)]
        assert source['IsOn']=='1' and source['TimeController']=='0' and not source.get('PreviewTime')
        p={'activityConfigId':str(ao),'previewTime':0,'endShowTime':0,'startTime':ms(start),'endTime':ms(end,True),'acrossServer':ac,'acrossServerRank':rk,'name':f'26黑五节-W3-{name}-{ao}','servers':[servers]}
        key=f'{i:02d}_{ao}'
        file=ROOT/(key+'_payload.json')
        save(file.name,[p])
        related=[r for r in orders if str(r.get('activityConfigId'))==str(ao)]
        matches=[]
        for r in related:
            shared=set(servers)&{str(s) for group in r.get('servers') or [] for s in group}
            overlap=p['startTime']<=r.get('endTime',0) and r.get('startTime',0)<=p['endTime']
            matches.append({'id':r['id'],'status':r.get('status'),'startTime':r.get('startTime'),'endTime':r.get('endTime'),'server_overlap':len(shared),'time_overlap':overlap,'blocking':bool(shared) and (overlap and r.get('status') in (2,4,5,7,9) or r.get('status') in (8,11,14))})
        run=subprocess.run(['node',str(SCRIPT),'--env','prod','--file',str(file),'--dry-run'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=90)
        (ROOT/(key+'_dryrun.log')).write_text(run.stdout+run.stderr,encoding='utf-8')
        assert run.returncode==0 and '[DRY-RUN] 仅预览, 不发送' in run.stdout
        state='查重阻塞' if any(r['blocking'] for r in matches) else 'PASS（参数预演，未提交）'
        if category=='operator':state+='；待运营确认'
        result={'key':key,'ao':ao,'activity':name,'category':category,'payload':p,'deadline':deadline,'prerequisite':prereq,'dryrun_exit':run.returncode,'result':state,'existing':matches,'children':[r for r in groups if r['MainActvID']==str(ao) and r['IsOn']=='1'],
                'source_branch':'master','source_sha':snap['refs']['master'],'configuration_reference':source,'not_submitted':True,'validated_utc':dt.datetime.now(dt.UTC).isoformat()}
        save(key+'_validation.json',result)
        results.append(result)
        save('plan_validations.json',results)
        msg=f'{name} / AO{ao} / 北京{fmt(p["startTime"],8)}→{fmt(p["endTime"],8)}（UTC{start}~{end}） / 82服1组ac{ac}/rk{rk} / dry-run exit0 {state}，全量{len(orders)}单现查该AO{len(matches)}条 / 前提：{prereq} / 证据={ROOT/(key+"_dryrun.log")}；仅准备不提交。'
        subprocess.run(['python','-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session',SESSION,'--status','已改未验','--msg',msg],check=True,capture_output=True)
        print(f'{key} {state}',flush=True)
    assert len(results)==10
    save('W3_全部预演10单_未授权提交.json',[r['payload'] for r in results])

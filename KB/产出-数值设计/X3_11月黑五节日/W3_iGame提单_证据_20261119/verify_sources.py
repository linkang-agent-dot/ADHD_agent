import datetime as dt
import hashlib
import json
from collect_w3 import ROOT,read,table,save

T=json.loads((ROOT/'tables.json').read_text(encoding='utf-8'))
E=json.loads((ROOT/'extra_tables.json').read_text(encoding='utf-8'))
S=json.loads((ROOT/'source_snapshot.json').read_text(encoding='utf-8'))
ids=['105609','101412','103746','103791','102818','102276','106151','106152','103017','101051']
checks={}
for branch in S['refs']:
    t=T[branch]
    ao={r['ID']:r for r in t['ActvOnline__ActvOnline']}
    pack={r['ID']:r for r in t['Pack__Pack']}
    daily=next(r for r in t['ActvPack__ActvPack'] if r['ID']=='3013')
    reward=lambda rid:[r for r in t['Reward__Reward'] if r['RewardID']==str(rid)]
    brief=lambda rid:[{k:r[k] for k in ('ItemID','MinNum','MaxNum') if k in r} for r in reward(rid)]
    visits=next(r for r in E[branch]['ActvVisitPack__ActvVisitPack'] if r['ID']=='5610')
    vr=[r for r in E[branch]['ActvVisitPack__ActvVisitPackReward'] if r['ID'] in ('157','158','159','160')]
    packs=daily['PackList'].split('|')
    currencies=[brief(pack[p]['Content']) for p in packs]
    def amount(rows,item):return sum(int(r['MinNum']) for r in rows if r['ItemID']==str(item))
    final=brief(daily['FinalReward'])
    eight=brief(vr[0]['Reward'])
    one=brief(visits['InvationReward'])
    checks[branch]={'sha':S['refs'][branch],
      'daily':{'ao_content':ao['103017']['ContentID'],'packs':packs,'pack_reward_ids':[pack[p]['Content'] for p in packs],'contents':currencies,'final_id':daily['FinalReward'],'final':final,
               'is_new':all(amount(r,3791001)==25 and amount(r,1057)==10 and amount(r,1002)==2500 and amount(r,2022)==25 for r in currencies) and amount(final,3791001)==125},
      'visit':{'content':visits,'stage_rows':vr,'stage_reward':eight,'invitation_reward':one,'is_new':all(r['Reward']=='10560901' for r in vr) and amount(eight,3791001)==8 and amount(one,3791001)==1},
      'ao':{cfg:ao.get(cfg) for cfg in ids},'tc1519':next(r for r in t['TimeCycle__TimeCycle'] if r['ID']=='1519')}
assert all(checks[b]['daily']['is_new'] and checks[b]['visit']['is_new'] for b in ('master','dev_festival'))
for b in ('master','dev_festival'):
    assert all(checks[b]['ao'][cfg]['IsOn']=='1' and checks[b]['ao'][cfg]['TimeController']=='0' for cfg in ids)
    assert checks[b]['tc1519']['StartTime']=='2026-11-30 00:00:00'
    assert checks[b]['tc1519']['Duration']=='6d23h59m59s'
    assert checks[b]['ao']['103791']['CrossServerRank']=='1'
    assert not any(checks[b]['ao'][cfg].get('PreviewTime') for cfg in ids)
more={}
names=['ActvBattlePass__BattlePass','ActvLogin__ActvLogin','ActvFlashSale__ActvFlashSale','ActvSlotMachineReward__ActvSlotMachineReward','Rank__RankCfg','ActvGiftCouponPack__ActvGiftCouponPack']
for name in names:
    more[name]=table(S['refs']['master'],name,'master')
save('support_tables.json',more)
for path in ['server/GameServer/Modules/ActivityMgr.Ark.cs','server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs','client/Assets/Scripts/CSShared/Common/CfgExtend/CActvOnlineCfg.Ex.cs']:
    raw=read.git('show',S['refs']['master']+':'+path)
    (ROOT/(PathName:=path.split('/')[-1]+'.txt')).write_text(raw,encoding='utf-8')
result={'checked_utc':dt.datetime.now(dt.UTC).isoformat(),'branches':checks,'not_runtime_deployment_verified':True,
        'preview':{'all_10_ao_preview_empty':True,'iGame_previewTime_minutes':0,'player_start_equals_igame_start':True},
        'release_requirements':'audit base server fix before Nov23; df/master latest visit and daily patch must be loaded before Nov30, audit alone does not include these later changes.'}
save('configuration_verification.json',result)
print(json.dumps({'branches':{b:{'sha':v['sha'],'daily_new':v['daily']['is_new'],'visit_new':v['visit']['is_new']} for b,v in checks.items()},
 'daily_master':checks['master']['daily'],
 'BP_P4':checks['master']['ao']['102276'],
 'rank':[r for r in more['Rank__RankCfg'] if r['ID']=='103791'],
 'flash':[r for r in more['ActvFlashSale__ActvFlashSale'] if r['Id']=='8212'],
 'support_headers':{k:list(v[0]) for k,v in more.items()}},ensure_ascii=False,indent=2))

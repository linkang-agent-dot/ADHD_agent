from primary_verify import *
keys=['TXT_Pack_Tag_208561','TXT_Pack_Tag_208562','Text_ErrCodeActivityAlreadyGetReward','Text_ErrCodeActivityCfgNotFound','Text_ErrCodeActivityIsNotOpened','Text_ErrorCodeGiftNotBuy']
rows=list(csv.reader(io.StringIO(show('gdconfig/tsv/i18n/Text__Text.tsv')),delimiter='\t'))
hits={k:[r[:6] for r in rows if any(k in r[ci].split('|') for ci in (0,2) if len(r)>ci)] for k in keys}
print('TEXT_HEADER',rows[:3])
print('TEXT_HITS',json.dumps(hits,ensure_ascii=False))
print('TEXT_LOCALES', {k:[sum(bool(x.strip()) for x in r[3:19]) for r in rows if any(k in r[ci].split('|') for ci in (0,2) if len(r)>ci)] for k in keys})
print('BIND',json.dumps(table('ActvOnline__ActvGroupSchedule.tsv',{'10806','10807','10808'}),ensure_ascii=False))
print('RECYCLE',json.dumps(table('Reward__Reward.tsv',{'16007099'}),ensure_ascii=False))
for p,lo,hi in [
 ('client/Assets/Scripts/CSShared/Common/Cfg/CfgHelper.cs',112,128),
 ('client/Assets/Scripts/UI/Actv/UIActvBattlePassPop.cs',145,186),
 ('client/Assets/Scripts/CSShared/Common/Utils/ActivityUtils.cs',1102,1175),
 ('client/Assets/TFWCore/Localization/LocalizationMgr.cs',1,280)]:
    print('SOURCE',p,'\n'+snippet(p,lo,hi))
(ROOT/'text_key_presence.json').write_text(json.dumps(hits,ensure_ascii=False,indent=2),encoding='utf-8')

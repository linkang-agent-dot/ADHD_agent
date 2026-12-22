"""Resolve only individually reviewed overlapping W/M source hunks in the overlay."""
from pathlib import Path
import hashlib, json, re
ROOT=Path(__file__).parent
d=json.loads((ROOT/'W_source_intents.json').read_text(encoding='utf-8'))
OVERLAY=Path(d['overlay_root'])
reasons={
 'client/Assets/Scripts/CSShared/Game/Const/GiftConst.cs':'formal T has hero-chat-background UI type6 and KVK type7; black-gold already migrated to8 with both mappings, W type6 is obsolete and collides',
 'client/Assets/Scripts/CSSharedHotfix/Game/Gift/GiftUtils.cs':'preserve formal TierPricePreference.IsSwitchable parallel-tier support required by3735; W ps[4]-only is old subset',
 'client/Assets/Scripts/UI/Actv/UIActvCumRecharge.cs':'same TryGotoWineCupTickets call, overlap is explanatory comment only; preserve formal partial binding',
 'client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs':'preserve formal activity/KVK tab trace additions; W older block contains no replacement behavior',
 'client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegatta.cs':'preserve formal complete-task claim prompt and captain-score helper; remaining overlaps are same control-flow/formatting, nonconflicting W edits remain',
 'client/Assets/Scripts/UI/Player/UIPlayerSkin.cs':'keep formal suit-release guard and the already present single CitySkinShieldList guard; do not append duplicate shieldList local from old W',
 'client/Assets/Scripts/UI/Shop/UIItemShopUnit.cs':'preserve formal FixedCapacity sold-out discount suppression and lifetime purchase-limit copy; retain nonoverlapping festival overrides',
 'server/CenterServer.Hotfix/CrossServerActivityMeta/CrossServerActivityGuildRegattaMeta.cs':'formal11-04 group-wide personal ranking and backfill replace old W per-union rank; preserve groupId identity/deletion guards',
 'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs':'formal SyncGuildRegattaPersonalRank routes group-wide rank; old W direct delta against per-union rank must not be resurrected',
 'server/GameServer/Entity/Player/MessageMeta.cs':'overlap is blank lines after excluding coupon-only W partial handler scaffolding',
 'client/Assets/Scripts/UI/CardBook/FestivalAlbumNavigation.cs':'formal GetComponentInParent(...,true) covers inactive resource parents; W false/default is obsolete subset',
}
assert set(d['conflicts'])==set(reasons), 'new conflict requires review'
pattern=re.compile(r'^<<<<<<<[^\n]*\n(.*?)^=======\n(.*?)^>>>>>>>[^\n]*(?:\n|$)',re.M|re.S)
decisions=[]
for path in d['conflicts']:
    file=OVERLAY/path
    source=file.read_text(encoding='utf-8')
    blocks=list(pattern.finditer(source));assert blocks
    for n,block in enumerate(blocks):
        m,w=block.group(1),block.group(2)
        if path.endswith('GiftConst.cs') and n==0:
            assert 'PACK_TABLE_UI_TYPE_BLACK_GOLD_SKIN = 8' in m and 'PACK_TABLE_UI_TYPE_BLACK_GOLD_SKIN = 6' in w
        if path.endswith('GiftUtils.cs'):
            assert 'TierPricePreference.IsSwitchable' in m and 'TierPricePreference.IsSwitchable' not in w
        if path.endswith('UIActvCumRecharge.cs'):
            strip=lambda s:re.sub(r'//[^\n]*','',s).strip()
            assert strip(m)==strip(w)
        if path.endswith('FestivalAlbumNavigation.cs'):
            assert 'GetComponentInParent<UITopResourceActiveConfig>(true)' in m
        decisions.append({'path':path,'hunk':n,'merged_H_T_segment':m,'old_W_segment':w,'decision':'preserve formal update in this specific hunk; retain all nonoverlapping W changes','reason':reasons[path]})
    result=pattern.sub(lambda match:match.group(1),source)
    assert '<<<<<<<' not in result and '>>>>>>>' not in result
    if path.endswith('UIPlayerSkin.cs'):
        assert result.count('CConstCfg.Instance.CitySkinShieldList')==1, 'shield guard duplicated or lost'
        assert 'IsCitySuitReleased' in result
    file.write_text(result,encoding='utf-8')
    for row in d['rows']:
        if row['path']==path:
            row['disposition']='reviewed_threeway_formal_update_plus_nonoverlapping_W'
            row['candidate_sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
d['resolved_conflicts']=d.pop('conflicts')
d['conflicts']=[]
d['manual_hunk_decisions']=decisions
(ROOT/'W_source_intents_resolved.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'files':len(reasons),'reviewed_hunks':len(decisions),'unresolved':0}))

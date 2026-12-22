from snapshot import Snapshot,ROOT
import json
s=Snapshot('df');j=json.loads((ROOT/'scan_df.json').read_text(encoding='utf-8'))
for n in ['Rank__RankCfg','Rank__RankRewardSlotCfg','Pack__AchievePack','ActvFishingGameRank__ActvFishingGameRank','ActvFishingGameCfg__ActvFishingGameCfg','MemorialCard__MemorialCardLevel']:
 rs=s.table(n);print(n,[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in rs if r['_id'] in {'2086','21790001','21219100','101','82062182'}][:2] or str([{k:v for k,v in rs[0].items() if v and not k.startswith('列')}])[:1800])
for k in ['TXT_Item_Name_5302004','TXT_Dialogue_DialogueTxt_1010101']:
 t=s.text('gdconfig/tsv/i18n/Text__Text.tsv');print(k,[(i,l[:700]) for i,l in enumerate(t.splitlines(),1) if k+'\t' in l or k+'|' in l][:3])
print('named files',[p for p in s.tree if any(x in p for x in ['RoleF1020_102004','HeroClubQte/102004/voice','heroclub_amina_102004_interact_frame_bg','heroclub_amina_102004_interact_whisper_locked']) and not p.endswith('.meta')][:70])
s.close()

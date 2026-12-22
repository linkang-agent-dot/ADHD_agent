from pathlib import Path
p=Path(__file__).parent/'audit_resources.py'
s=p.read_text(encoding='utf-8-sig').replace("r'^  - key: (.+)\\n(.*?)(?=^  - key:|\\Z)'","r'^  - key: ([^\\n]+)\\n(.*?)(?=^  - key:|\\Z)'")
s=s.replace("if k and k.startswith('DK_') and why not in self.dks[k]:", "if k and k.startswith('DK_') and k not in {'DK_Background','DK_CollectIcon','DK_HeadIcon','DK_Model','DK_Spine','DK_Video','DK_SkinBg','DK_Role','DK_HalfIcon','DK_DrinkLocked','DK_WhisperLocked','DK_ClubBackground','DK_DrinkVideo','DK_WhisperVideo'} and why not in self.dks[k]:")
s=s.replace("if n.endswith('Rank'):rankids|=nums(r.get('RankID'))", "if n.endswith('Rank'):\n     rankids.add(r['_id'])\n     for rr in self.one('Rank__RankRewardSlotCfg',nums(r.get('RewardSlotIDs'))):rewardids|=nums(rr.get('RewardID'))")
s=s.replace("lambda r:'10072106' in str(r.get('TriggerParameter',''))", "lambda r:any(x in str(r.get('TriggerParameter','')) for x in ['10072106','21219100'])")
s=s.replace("prefix=n.split('__')[0]", "prefix=n.split('__')[-1]")
# Named skin resources use loaders instead of DK: enumerate exact target files including all voices and touch variants.
s=s.replace("checks={k:self.checkdk(k) for k in sorted(self.dks)}", """for p in self.s.tree:
   if not p.endswith('.meta') and any(x in p for x in ['/HeroClubQte/102004/','/RoleF1020_102004_']):self.direct[p].append('102004命名加载资源')
  checks={k:self.checkdk(k) for k in sorted(self.dks)}""")
s=s.replace("print('BAD DKS',[(k,v['issues']) for k,v in checks.items() if not v['ok']])", "print('BAD DKS',[(k,v['issues']) for k,v in checks.items() if not v['ok']][:20])")
p.write_text(s,encoding='utf-8')

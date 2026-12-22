from pathlib import Path
p=Path(__file__).parent/'audit_resources.py';s=p.read_text(encoding='utf-8')
s=s.replace("r'\\bText_[\\w]+'", "r'\\b(?:Text|TXT)_[\\w]+'").replace("r'\\bText_\\w+'", "r'\\b(?:Text|TXT)_\\w+'").replace("r'DK_[\\w]+'", "r'DK_[\\w]+'").replace("'DK_SkinBg',", "'DK_SkinBg','DK_Fullbody','DK_HeroCard','DK_Icon','DK_InteractBackground','DK_InteractDrinkLockedFirstFrame','DK_InteractDrinkVideo','DK_InteractWhisperLockedFirstFrame','DK_InteractWhisperVideo','DK_SkinListFrame',")
s=s.replace("self.one('Hero__HeroSkin',['102004']);", "self.one('Ship__ShipSkin',range(31,37));self.one('Ship__ShipSkinSuit',['1002']);self.one('UnitTroop__UnitConfigTroop',['401028','401029','401030']);self.one('Skin__Skin',['1027']);\n  self.one('Hero__HeroSkin',['102004']);")
s=s.replace("lambda r:r.get('Group')=='101'", "lambda r:r.get('Group')=='1033'")
s=s.replace("checks={k:self.checkdk(k) for k in sorted(self.dks)}", """qte=self.s.text('client/Assets/Res/Audio/HeroClubQte/102004/RoleF1020_102004_interact_whisper_qte.json') or ''
  self.textkeys.update(re.findall(r'\\b(?:Text|TXT)_\\w+',qte))
  for p in self.s.tree:
   if p.startswith('client/Assets/Res/UI/Prefab/FishingGame/') and p.endswith('.prefab'):self.direct[p].append('钓鱼界面预制体')
  checks={k:self.checkdk(k) for k in sorted(self.dks)}""")
p.write_text(s,encoding='utf-8')

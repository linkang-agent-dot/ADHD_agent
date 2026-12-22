from pathlib import Path
import json
p=Path('C:/x3-project/gdconfig/tsv/i18n/Text__Text.tsv');rows=p.read_text(encoding='utf-8-sig').splitlines()
for l in rows[:4]:print(json.dumps(l.split('\t')[:6],ensure_ascii=False))
for l in rows:
 if l.startswith(('Text_FishingGame_EVENT_actv_fishing_guide\t','Text_FishingGame_EVENT_actv_fishing_guide_title\t','Text_FishingGame_EVENT_rewards_view\t')):print(json.dumps(l.split('\t')[:6],ensure_ascii=False))

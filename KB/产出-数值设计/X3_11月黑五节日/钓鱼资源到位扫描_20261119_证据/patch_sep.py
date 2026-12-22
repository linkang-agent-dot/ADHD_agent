from pathlib import Path
p=Path(__file__).parent/'localization_finish.py';s=p.read_text(encoding='utf-8');s=s.replace("if not v['values'].get(l,'').strip()]", "if not (v['values'].get(l,'') if k=='TXT_FishingRules_Sep' else v['values'].get(l,'').strip())]")
p.write_text(s,encoding='utf-8')

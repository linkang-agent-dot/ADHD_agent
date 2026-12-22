from pathlib import Path
p=Path(__file__).parent/'dependencies.py';s=p.read_text(encoding='utf-8-sig');s=s.replace("'--','client/Assets/Res','*.meta'", "'--',':(glob)client/Assets/Res/**/*.meta'");p.write_text(s,encoding='utf-8')

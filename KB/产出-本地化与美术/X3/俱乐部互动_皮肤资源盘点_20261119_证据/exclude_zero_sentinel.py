from pathlib import Path
p=Path(__file__).parent/'check_unlock_items.py';s=p.read_text(encoding='utf-8-sig').replace("if r.get(k)}", "if r.get(k) and r[k]!='0'}");p.write_text(s,encoding='utf-8')

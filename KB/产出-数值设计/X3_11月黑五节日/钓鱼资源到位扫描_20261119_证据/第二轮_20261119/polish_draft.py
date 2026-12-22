from pathlib import Path
p=Path(__file__).parent/'build_translation_draft.py';s=p.read_text(encoding='utf-8-sig');s=s.replace("id[-1] in '1368'", "id in {'1010101','1010103','1010106','1010201','1010203','1010206','1010208'}");p.write_text(s,encoding='utf-8')
p=Path(__file__).parent/'translations_raw.py';s=p.read_text(encoding='utf-8-sig').replace('เหยื่อปลอมจากโรงงาน','เหยื่อปลอมจากโรงช่าง');p.write_text(s,encoding='utf-8')

from pathlib import Path
p=Path(__file__).parent/'build_translation_draft.py';s=p.read_text(encoding='utf-8');s=s.replace("rows=[]\n", "audit_checks=json.loads((ROOT/'scan_audit.json').read_text(encoding='utf-8'))['i18n']['checks']\nrows=[]\n",1).replace("'source_line_audit':v['line']", "'source_line_df':v['line'],'source_line_audit':audit_checks[ks[0]]['line']")
p.write_text(s,encoding='utf-8')

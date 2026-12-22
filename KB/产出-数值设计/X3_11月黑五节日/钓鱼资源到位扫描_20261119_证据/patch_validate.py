from pathlib import Path
p=Path(__file__).parent/'validate_report.py';s=p.read_text(encoding='utf-8-sig');s=s.replace("check('source detail row coverage',len(s.select('table'))==11,len(s.select('table')))", "tables=s.select('table')\ncheck('source detail row coverage',len(tables[1].select('tbody tr'))==25 and len(tables[2].select('tbody tr'))==18 and len(tables[5].select('tbody tr'))==233 and len(tables[6].select('tbody tr'))==103 and len(tables[7].select('tbody tr'))==20)")
p.write_text(s,encoding='utf-8')

from pathlib import Path
p=Path(__file__).parent/'localization_finish.py';s=p.read_text(encoding='utf-8-sig');s=s.replace("rows=list(csv.reader(io.StringIO(s.text('gdconfig/tsv/i18n/Text__Text.tsv'),newline=''),delimiter='\\t'));", "raw=s.text('gdconfig/tsv/i18n/Text__Text.tsv');rows=list(csv.reader(io.StringIO(raw,newline=''),delimiter='\\t'));")
s=s.replace("checks=j['i18n']['checks'];", "physical={k:line for line,l in enumerate(raw.splitlines(),1) for k in l.split('\\t',1)[0].split('|') if k.startswith(('TXT_','Text_'))}\n checks=j['i18n']['checks'];")
s=s.replace("if k in texts:v['alias_group']=texts[k]['alias_group']", "if k in texts:v['alias_group']=texts[k]['alias_group'];v['line']=physical[k]")
p.write_text(s,encoding='utf-8')

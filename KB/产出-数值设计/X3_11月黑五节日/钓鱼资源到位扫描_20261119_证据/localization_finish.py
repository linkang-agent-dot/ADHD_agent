"""Resolve dynamic localization key families, excluding prefixes that cannot be runtime keys."""
import csv,io,json
from snapshot import Snapshot,ROOT
csv.field_size_limit(10**9)
for label in ['df','audit']:
 s=Snapshot(label);p=ROOT/('scan_'+label+'.json');j=json.loads(p.read_text(encoding='utf-8'));raw=s.text('gdconfig/tsv/i18n/Text__Text.tsv');rows=list(csv.reader(io.StringIO(raw,newline=''),delimiter='\t'));langs=rows[0][3:20];texts={}
 for line,row in enumerate(rows[4:],5):
  if not row:continue
  for k in row[0].split('|'):texts[k]={'line':line,'values':dict(zip(langs,row[3:20])),'alias_group':row[0]}
 physical={k:line for line,l in enumerate(raw.splitlines(),1) for k in l.split('\t',1)[0].split('|') if k.startswith(('TXT_','Text_'))}
 checks=j['i18n']['checks'];prefixes=['TXT_FishingHarvestTitle','TXT_FishingRareWarning_Bite','TXT_FishingRareWarning_Caption','TXT_FishingRules_']
 for k in prefixes:checks.pop(k,None)
 for k,v in texts.items():
  if k.startswith(('TXT_Fishing','TXT_HeroClubQte_102004')):
   checks[k]={'exists':True,'missing_languages':[l for l in langs if not (v['values'].get(l,'') if k=='TXT_FishingRules_Sep' else v['values'].get(l,'').strip())],'line':v['line'],'cn':v['values'].get('cn')}
 for k,v in checks.items():
  if k in texts:v['alias_group']=texts[k]['alias_group'];v['line']=physical[k]
 j['i18n']['dynamic_families']=prefixes;j['i18n']['checks']=dict(sorted(checks.items()));j['counts']['texts']=len(checks);j['counts']['bad_texts']=sum(bool(v['missing_languages']) for v in checks.values());p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
 bad={k:v for k,v in checks.items() if v['missing_languages']};groups={v.get('alias_group',k) for k,v in bad.items()};print(label,j['counts'],'missing text physical records',len(groups));s.close()

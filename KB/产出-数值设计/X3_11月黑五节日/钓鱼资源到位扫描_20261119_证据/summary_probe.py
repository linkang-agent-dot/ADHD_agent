import json
from snapshot import ROOT
for label in ['df']:
 j=json.loads((ROOT/('scan_'+label+'.json')).read_text(encoding='utf-8'));bad={k:v for k,v in j['i18n']['checks'].items() if v['missing_languages']};print('new',[ (k,v) for k,v in bad.items() if 'Fishing' in k or 'HeroClub' in k]);print('groups',sorted({(v.get('alias_group',k),v['line']) for k,v in bad.items()}));print('all tables',[(n,len(v)) for n,v in j['selected_tables'].items() if not n.startswith('ActvFishing')]);print('Dks delta',len(j['dks']))
a=json.loads((ROOT/'scan_audit.json').read_text(encoding='utf-8'));print('media mismatches',[(k,[v['blob'] for v in j['dks'][k]['paths']],[v['blob'] for v in a['dks'][k]['paths']]) for k in j['dks'] if [v['blob'] for v in j['dks'][k]['paths']] != [v['blob'] for v in a['dks'][k]['paths']]])

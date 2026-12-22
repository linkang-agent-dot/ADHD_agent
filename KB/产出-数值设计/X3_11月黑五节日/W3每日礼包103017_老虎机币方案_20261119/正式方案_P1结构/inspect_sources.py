"""Read current refs, complete references and localization aliases before modifying."""
from pathlib import Path
import subprocess,csv,io,json,re
P=Path(__file__).parent
R=r'C:\x3-project'
FILES=['ActvOnline__ActvOnline','ActvPack__ActvPack','Pack__Pack','Reward__Reward']
def git(*a):
 p=subprocess.run(['git','-C',R,*a],capture_output=True)
 if p.returncode not in (0,1):raise RuntimeError(p.stderr.decode('utf-8','replace'))
 return p.stdout.decode('utf-8-sig')
def table(ref,name):
 raw=git('show',f'{ref}:gdconfig/tsv/{name}.tsv');rs=list(csv.reader(io.StringIO(raw),delimiter='\t'))
 h=next(r for r in rs if r and r[0].lower()=='id')
 return raw,h,[r for r in rs if r and r[0].isdigit()]
out={}
for ref in ['origin/dev_festival','origin/dev']:
 d={'base':git('rev-parse',ref).strip(),'tables':{}}
 for name in FILES:
  raw,h,rows=table(ref,name)
  if name.startswith('ActvOnline'):chosen=[r for r in rows if r[0] in {'103015','103017','103791'}]
  elif name.startswith('ActvPack'):chosen=[r for r in rows if r[0] in {'3011','3013'}]
  elif name.startswith('Pack__'):chosen=[r for r in rows if r[0] in {str(n) for n in range(800050,800065)}]
  else:
   idx=h.index('RewardID');chosen=[r for r in rows if r[idx] in {'40528','40628','40530','40630'}]
   d['ids_free']=not any(r[0] in {str(n) for n in range(10301701,10301706)} or r[idx] in {'10301701','10301702'} for r in rows)
  d['tables'][name]={'headers':h,'rows':chosen,'compact_rows':[{k:v for k,v in zip(h,r) if k and not k.startswith('列') and v} for r in chosen]}
 text=git('show',ref+':gdconfig/tsv/i18n/Text__Text.tsv')
 trs=list(csv.reader(io.StringIO(text),delimiter='\t'))
 keys={f'TXT_Pack_Name_{n}' for n in range(800060,800065)}
 target=[r for r in trs if r and set(r[0].split('|'))&keys]
 d['name_i18n_rows']=target;d['text_headers']=trs[:6]
 raw=git('grep','-n','-E','(^|[\t|])(40530|40630)([\t|]|$)',ref,'--','gdconfig/tsv',':!gdconfig/tsv/i18n')
 (P/(ref.split('/')[-1]+'_40530_40630_refs.txt')).write_text(raw,encoding='utf-8')
 d['old_reward_reference_lines']=len(raw.splitlines())
 out[ref]=d
(P/'precheck.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for ref,d in out.items():
 print(ref,d['base'],'new IDs free',d['ids_free'])
 for name in ['ActvOnline__ActvOnline','Pack__Pack']:
  h=d['tables'][name]['headers'];print(name,'HEADERS',list(enumerate(h[:42])))
 print('I18N HEADERS',[(i,x) for i,x in enumerate(d['text_headers'][5][:28])])
 print('I18N TARGET ROWS',len(d['name_i18n_rows']))
 for row in d['name_i18n_rows']:print('ALIASES',row[0], 'TRANSLATIONS',row[1:21])

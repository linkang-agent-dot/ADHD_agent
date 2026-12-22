"""Fresh read-only HeroSkin/Item/Text cross-check; no configuration mutations."""
import csv,datetime as dt,io,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'evidence'/'christmas_rescan'
ROOT.mkdir(exist_ok=True)
def git(*args):return subprocess.check_output(['git','-C',r'C:\x3-project',*args])
sha=git('rev-parse','origin/master').decode().strip()
tables={}
for name,path in [('skins','Hero__HeroSkin.tsv'),('items','Item__Item.tsv'),('text','i18n/Text__Text.tsv')]:
    raw=git('show',sha+':gdconfig/tsv/'+path)
    (ROOT/(name+'.tsv')).write_bytes(raw)
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
    if name=='text':
        tables[name]={'headers':['keys','backup_keys','CN','EN','languages'],'rows':[{'keys':r[0],'backup_keys':r[2],'CN':r[3],'EN':r[4],'languages':' | '.join(r[3:19])} for r in rows[4:] if len(r)>=5 and r[0]]}
    else:
        tables[name]={'headers':rows[5],'rows':[dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]]}
items={r['ID']:r for r in tables['items']['rows'] if r.get('ID')}
reverse_items={}
for item in items.values():
    if item.get('UseEffect')=='22':
        reverse_items.setdefault(item.get('UseParameter','').split('|')[0],[]).append(item)
text_index={}
for row in tables['text']['rows']:
    for k in (row['keys']+'|'+row['backup_keys']).split('|'):
        text_index.setdefault(k,[]).append(row)
christmas=re.compile(r'圣诞|christmas|xmas|no[eë]l',re.I)
newyear=re.compile(r'新年|跨年|元旦|new.year',re.I)
found=[]
for skin in tables['skins']['rows']:
    if skin.get('ID')==skin.get('Group'):continue
    item=items.get(skin.get('ObtainItemID'),{})
    direct=' '.join(skin.get(k,'') for k in ['ID','Name','备注'])
    linked={r['ID']:r for r in reverse_items.get(skin['ID'],[])}
    if item:linked[item['ID']]=item
    itemtext=' '.join(v for r in linked.values() for v in r.values())
    matches=[]
    keys=[f"TXT_HeroSkin_Name_{skin['ID']}"]+[f'TXT_Item_{kind}_{iid}' for iid in linked for kind in ('Name','Desc')]
    for k in keys:
        matches.extend(text_index.get(k,[]))
    textdata=' '.join(r['languages'] for r in matches)
    c=bool(christmas.search(direct+' '+itemtext+' '+textdata))
    n=bool(newyear.search(direct+' '+itemtext+' '+textdata))
    if c or n:
        found.append({'skin':{k:v for k,v in skin.items() if v},'item':{k:v for k,v in item.items() if v},'linked_items':list(linked.values()),'text_matches':matches,'christmas':c,'new_year':n})
unmapped_text=[r for r in tables['text']['rows'] if any(christmas.search(v) for v in r.values())]
result={'checked_utc':dt.datetime.now(dt.UTC).isoformat(),'master_sha':sha,'counts':{k:len(v['rows']) for k,v in tables.items()},'text_headers':tables['text']['headers'],'candidates':found,'christmas_text_hits':unmapped_text}
(ROOT/'catalog_scan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'sha':sha,'counts':result['counts'],'text_headers':result['text_headers'],'candidates':[{'ID':r['skin']['ID'],'Name':r['skin'].get('Name'),'quality':r['skin'].get('CollectTxt'),'christmas':r['christmas'],'new_year':r['new_year'],'text_matches':len(r['text_matches'])} for r in found],'christmas_text_rows':len(unmapped_text)},ensure_ascii=False,indent=2))

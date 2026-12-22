"""Exact 15-key title append, 19 columns; immutable existing Text prefix, dry-run default."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

LANGS=['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
EXPECTED='bdbfc2b9e0a17c93747bc06f080a124ac4443f0778ecac6292f40563f490857b'


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--backup',type=Path);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
    root=a.repo/'gdconfig/tsv';text=root/'i18n/Text__Text.tsv';raw=text.read_bytes();assert hashlib.sha256(raw).hexdigest()==EXPECTED,'Text changed: review fresh baseline before appending'
    report27=json.loads((a.out.parent/'海妖多语言覆盖验证_20261030.json').read_text(encoding='utf-8'))
    keys27={x['key'] for x in report27['coverage']};assert len(keys27)==27
    source_cn={};source_hash={}
    for filename,sheet,ids,fields in [('Item__Item.tsv','Item',[82051,82052,82053],['Name','Desc','ObtainTips']),('PlayerTitle__PlayerTitle.tsv','PlayerTitle',[133,134,135],['Name','ObtainDesc'])]:
        p=root/filename;source_hash[filename]=hashlib.sha256(p.read_bytes()).hexdigest()
        with p.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f,delimiter='\t'))
        h=next(r for r in rows if r and r[0]=='ID')
        for r in rows:
            if r and r[0] in {str(i) for i in ids}:
                for field in fields:source_cn[f'TXT_{sheet}_{field}_{r[0]}']=r[h.index(field)]
    assert len(source_cn)==15 and all(source_cn.values())
    anchors={f'TXT_Item_{f}_{i}' for i in (82021,82022,82023) for f in ('Name','Desc')}|{f'TXT_PlayerTitle_Name_{i}' for i in (205,206,207)}|{'TXT_Item_ObtainTips_54005'}
    found={};old27={}
    with text.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.reader(f,delimiter='\t'):
            if not r:continue
            keys=set(r[0].split('|'));assert not keys&set(source_cn),('Target already exists',keys&set(source_cn))
            for key in keys&(anchors|keys27):
                assert len(r)>=19 and all(r[3:19]);assert key not in found,'Duplicate anchor/old target'
                found[key]=r[3:19]
                if key in keys27:old27[key]=r[3:19]
    assert len(old27)==27 and anchors<=set(found)
    name_replacements=[('深潮','深渊'),('Deeptide','Abyssal'),None,None,None,('Tiefsee','Abgrund'),('심해의','심연의'),('深潮','深淵'),('глубин','бездны'),('глибин','безодні'),('深潮','深淵'),None,('Głębin','Otchłani'),None,('Derin Deniz','Uçurum'),None]
    desc_replacements=[('海底探秘排行榜','黑五海妖排行榜'),('Deep Sea Exploration','Black Friday Siren'),('Exploración de las profundidades','sirenas del Viernes Negro'),("de l'Exploration des abysses",'des sirènes du Black Friday'),('Eksplorasi Laut Dalam','Siren Black Friday'),('Tiefsee-Rangliste','Sirenen-Rangliste am Black Friday'),('심해 탐사 순위','블랙 프라이데이 세이렌 랭킹'),('海底探秘排行榜','黑五海妖排行榜'),('«Глубоководная экспедиция»','сирен Чёрной пятницы'),('«Глибоководна експедиція»',"сирен Чорної п'ятниці"),('深海探索ランキング','ブラックフライデーのセイレーンランキング'),("dell'Esplorazione degli abissi",'delle sirene del Venerdì Nero'),('Eksploracji głębin','syren z okazji Czarnego Piątku'),('da Exploração do Fundo do Mar','de sereias da Sexta-Feira Negra'),('Derin Deniz Keşfi','Kara Cuma Siren'),('สำรวจใต้ทะเลลึก','ไซเรนแบล็กฟรายเดย์')]
    values={};provenance={}
    def replaced(anchor,replacements):
        result=[]
        for val,pair in zip(found[anchor],replacements):
            if pair:
                assert val.count(pair[0])==1,(anchor,pair,val);val=val.replace(*pair)
            result.append(val)
        return result
    for new_item,old_item,new_title,old_title in zip((82051,82052,82053),(82021,82022,82023),(133,134,135),(205,206,207)):
        for new,old in [(f'TXT_Item_Name_{new_item}',f'TXT_Item_Name_{old_item}'),(f'TXT_PlayerTitle_Name_{new_title}',f'TXT_PlayerTitle_Name_{old_title}')]:
            values[new]=replaced(old,name_replacements);provenance[new]={'anchor':old,'method':'retain crown tier and grammar, replace only Deeptide theme with Abyss; languages already using Abyss-equivalent retain it'}
        key=f'TXT_Item_Desc_{new_item}';anchor=f'TXT_Item_Desc_{old_item}'
        values[key]=replaced(anchor,desc_replacements);provenance[key]={'anchor':anchor,'method':'retain exact legendary-title sentence and crown-tier wording; replace only event reference'}
        for key in (f'TXT_Item_ObtainTips_{new_item}',f'TXT_PlayerTitle_ObtainDesc_{new_title}'):
            values[key]=list(found['TXT_Item_ObtainTips_54005']);provenance[key]={'anchor':'TXT_Item_ObtainTips_54005','method':'same CN, exact 16-language reuse'}
    assert set(values)==set(source_cn)
    for key,vals in values.items():
        assert len(vals)==16 and all(vals) and vals[0]==source_cn[key],('Source CN mismatch',key)
        assert not any('\t' in v or '\n' in v or '\r' in v for v in vals)
    addition_lines=['\t'.join([key,'AI','']+vals) for key,vals in values.items()]
    assert all(len(line.split('\t'))==19 for line in addition_lines)
    eol=b'\r\n' if b'\r\n' in raw[-4096:] else b'\n';assert raw.endswith(b'\n')
    addition=eol.join(line.encode() for line in addition_lines)+eol
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'榜奖完整新增15行_19列.tsv').write_bytes(addition)
    (a.out/'榜奖完整新增15行.json').write_text(json.dumps({k:dict(zip(LANGS,v)) for k,v in values.items()},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    manifest={'target_keys':list(values),'all_target_keys':list(keys27)+list(values),'new_key_count':15,'all_target_key_count':42,'languages':LANGS,'row_columns':19,'source_cn':source_cn,'translation_provenance':provenance,'source_table_hashes':source_hash,'old27_values':old27,'new15_values':values,'before_text_sha256':EXPECTED,'before_text_bytes':len(raw),'mode':'apply' if a.apply else 'dry-run','numeric_changes':False,'runtime_tested':False}
    if a.apply:
        assert a.backup and a.backup.drive.upper()=='D:' and not a.backup.exists()
        assert text.read_bytes()==raw,'Concurrent Text change'
        a.backup.parent.mkdir(parents=True,exist_ok=True);a.backup.write_bytes(raw)
        text.write_bytes(raw+addition)
        assert text.read_bytes()[:len(raw)]==raw
        manifest['backup']=str(a.backup);manifest['after_text_sha256']=hashlib.sha256(raw+addition).hexdigest();manifest['old_prefix_bytes_preserved']=True
    for name,expected in source_hash.items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected
    (a.out/'榜奖15键精确覆盖_20261030.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:manifest[k] for k in ('mode','new_key_count','all_target_key_count','row_columns','before_text_sha256')},ensure_ascii=False))


if __name__=='__main__':main()

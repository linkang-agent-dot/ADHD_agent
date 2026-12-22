"""Scoped Siren localization append. Dry-run default; explicit repo, immutable old Text rows."""
import argparse
import csv
import hashlib
import io
import json
import re
from datetime import datetime
from pathlib import Path


LANGS = ['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
NEW = ['TXT_ActvOnline_ActvName_106031','TXT_ActvOnline_ActvDesc_106031',
       'TXT_MechaSkin_Name_40020203','TXT_MechaSkin_SourceDesc_40020203',
       *[f'TXT_Item_{field}_{i}' for i in (54005,54006) for field in ('Name','Desc','ObtainTips')],
       'TXT_RankCfg_RankName_2099','TXT_RankCfg_RankRewardTitle_2099',
       'TXT_ActvScoreTask_TaskDesc_2354','TXT_RuleTips_Title_16088','TXT_RuleTips_Content_16088',
       'Text_ActvCumRecharge_RankScore','Text_ActvCumRecharge_RankTabRange']
KEEP = ['TXT_ActvOnline_ActvName_108502','TXT_ActvOnline_ActvDesc_108502',
        'TXT_MechaSkin_Name_40020204','TXT_MechaSkin_SourceDesc_40020204',
        *[f'TXT_Item_{f}_{i}' for i in (54007,54008) for f in ('Name','Desc','ObtainTips')]]
SOURCE_TABLES = [('ActvOnline__ActvOnline.tsv','ActvOnline',[108502,106031]),
                 ('Mecha__MechaSkin.tsv','MechaSkin',[40020203,40020204]),
                 ('Item__Item.tsv','Item',[54005,54006,54007,54008]),
                 ('Rank__RankCfg.tsv','RankCfg',[2099]),
                 ('ActvScore__ActvScoreTask.tsv','ActvScoreTask',[2354]),
                 ('RuleTips__RuleTips.tsv','RuleTips',[16088])]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--translations',type=Path,required=True)
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--backup-root',type=Path,help='Required for apply; must be a new D: directory')
    ap.add_argument('--apply',action='store_true')
    a=ap.parse_args()
    repo=a.repo.resolve(); tsv=repo/'gdconfig/tsv'; out=a.output_dir.resolve()
    assert (repo/'.git').exists() and tsv.is_dir()
    data=json.loads(a.translations.read_text(encoding='utf-8')); assert data['languages']==LANGS
    text_path=tsv/'i18n/Text__Text.tsv'; old_text=text_path.read_bytes()
    anchors=set(KEEP+NEW+['TXT_ActvScoreTask_TaskDesc_2217','TXT_RankCfg_RankRewardTitle_1005'])
    anchor_b={k.encode() for k in anchors}; found={}; protected={}; generic_title=None
    for raw in old_text.splitlines(keepends=True):
        row=raw.rstrip(b'\r\n').split(b'\t')
        if len(row)<19: continue
        matching=set(row[0].split(b'|')) & anchor_b
        if matching:
            decoded=[v.decode('utf-8') for v in row]
            for key in matching:
                key=key.decode()
                if key in found: assert found[key][3:19]==decoded[3:19],('Conflicting old key',key)
                found[key]=decoded; protected[key]=sha(raw)
        if generic_title is None and row[3]=='活动说明'.encode() and b'TXT_RuleTips_Title_' in row[0] and all(row[3:19]):
            generic_title=[v.decode('utf-8') for v in row[3:19]]
    assert not set(NEW)&set(found),('Already present target; abort append',set(NEW)&set(found))
    assert set(KEEP)<=set(found) and generic_title is not None
    suffix=['·普通版',' · Standard',' · Versión estándar',' · Version standard',' · Versi Standar',
            ' · Standardversion',' · 일반판','·普通版',' · Обычная версия',' · Звичайна версія',
            ' · 通常版',' · Versione standard',' · Wersja standardowa',' · Versão padrão',' · Standart Sürüm',' · รุ่นมาตรฐาน']
    def without_standard(key):
        vals=found[key][3:19]; assert len(vals)==16
        assert all(val.count(marker)==1 for val,marker in zip(vals,suffix)),key
        return [val.replace(marker,'',1) for val,marker in zip(vals,suffix)]
    values=dict(data['manual'])
    values['TXT_MechaSkin_Name_40020203']=without_standard('TXT_MechaSkin_Name_40020204')
    values['TXT_ActvOnline_ActvName_106031']=[re.split(r'\s*·\s*',v,maxsplit=1)[1] for v in values['TXT_MechaSkin_Name_40020203']]
    for old,new in ((54007,54005),(54008,54006)):
        for field in ('Name','Desc'):
            values[f'TXT_Item_{field}_{new}']=without_standard(f'TXT_Item_{field}_{old}')
    values['TXT_Item_ObtainTips_54006']=list(values['TXT_Item_ObtainTips_54005'])
    values['TXT_RankCfg_RankRewardTitle_2099']=found['TXT_RankCfg_RankRewardTitle_1005'][3:19]
    values['TXT_ActvScoreTask_TaskDesc_2354']=found['TXT_ActvScoreTask_TaskDesc_2217'][3:19]
    values['TXT_RuleTips_Title_16088']=generic_title
    assert len(data['rule_lines'])==16 and all(len(lines)==4 for lines in data['rule_lines'])
    values['TXT_RuleTips_Content_16088']=[r'\n'.join(lines) for lines in data['rule_lines']]
    assert set(values)==set(NEW) and len(NEW)==17
    for key,vals in values.items():
        assert len(vals)==16 and all(v.strip() for v in vals),key
        assert not any(any(c in v for c in '\t\r\n') for v in vals),('Real newline/tab',key)
        placeholders=sorted(re.findall(r'\{\d+\}',vals[0]))
        assert all(sorted(re.findall(r'\{\d+\}',v))==placeholders for v in vals),key
        tags=re.findall(r'<[^>]+>',vals[0]); assert all(re.findall(r'<[^>]+>',v)==tags for v in vals),key
    rules=values['TXT_RuleTips_Content_16088']
    assert all(v.count(r'\n')==3 and v.count('1500')==1 and v.count('20')==1 for v in rules)
    # Only the known ranking threshold is numeric; phase 2 contains no invented threshold.
    assert all(not re.search(r'\d',lines[1].split('.',1)[1]) for lines in data['rule_lines'])
    edits=[('ActvOnline__ActvOnline.tsv','106031','ActvDesc',values['TXT_ActvOnline_ActvDesc_106031'][0]),
           ('Mecha__MechaSkin.tsv','40020203','SourceDesc',values['TXT_MechaSkin_SourceDesc_40020203'][0]),
           ('RuleTips__RuleTips.tsv','16088','Content',rules[0])]
    replacements={}; source_diff=[]
    for filename,ident,field,new_cn in edits:
        path=tsv/filename; raw=path.read_bytes(); lines=raw.splitlines(keepends=True)
        h=next(l.rstrip(b'\r\n').decode('utf-8-sig').split('\t') for l in lines if l.startswith(b'ID\t'))
        col=h.index(field); hit=[]
        for i,line in enumerate(lines):
            cells=line.rstrip(b'\r\n').split(b'\t')
            if cells[0]==ident.encode():
                old_cn=cells[col].decode(); assert old_cn!=new_cn,('Already applied source',ident,field)
                before=list(cells); cells[col]=new_cn.encode()
                assert [j for j,(x,y) in enumerate(zip(before,cells)) if x!=y]==[col]
                lines[i]=b'\t'.join(cells)+line[len(line.rstrip(b'\r\n')):]; hit.append(i)
                source_diff.append({'file':filename,'id':ident,'field':field,'old_cn':old_cn,'new_cn':new_cn})
        assert len(hit)==1 and sum(x!=y for x,y in zip(raw.splitlines(keepends=True),lines))==1
        replacements[path]=(raw,b''.join(lines))
    coverage=[]; implicit_empty=[]
    for filename,sheet,ids in SOURCE_TABLES:
        raw=replacements.get(tsv/filename,((tsv/filename).read_bytes(),None))[1]
        if raw is None: raw=(tsv/filename).read_bytes()
        rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
        header=next(r for r in rows if r and r[0]=='ID')
        txt=[i for i in range(len(header)) if any(i<len(r) and r[i].startswith('TXT_') for r in rows[:6])]
        for row in rows:
            if row and row[0] in {str(i) for i in ids}:
                for col in txt:
                    key=f'TXT_{sheet}_{header[col]}_{row[0]}'
                    if not row[col]: implicit_empty.append({'key':key,'reason':'Chinese source field intentionally empty; no text enabled'}); continue
                    val=values.get(key,found.get(key,[None]*19)[3:19])
                    assert len(val)==16 and val[0]==row[col],('Source mismatch',key,row[col],val)
                    coverage.append({'key':key,'file':filename,'field':header[col],'source_cn':row[col],'complete_16':all(val),'new':key in values})
    for key in NEW[-2:]: coverage.append({'key':key,'file':'client/Assets/Scripts/UI/Actv/UIActvCumRecharge.RankShow.cs','source_cn':values[key][0],'complete_16':True,'new':True})
    expected=set(NEW+KEEP)
    actual={v['key'] for v in coverage}
    assert actual==expected,('Coverage mismatch',len(coverage),'missing',sorted(expected-actual),'extra',sorted(actual-expected))
    eol=b'\r\n' if b'\r\n' in old_text[-4096:] else b'\n'
    assert old_text.endswith(b'\n'),'Old final row lacks newline; do not merge keys'
    rows=[key+'\tAI\t\t'+'\t'.join(values[key])+('\t'*8) for key in NEW]
    assert all(len(row.split('\t'))==27 for row in rows)
    addition=eol.join(r.encode('utf-8') for r in rows)+eol
    out.mkdir(parents=True,exist_ok=True)
    (out/'海妖完整新增17行.tsv').write_bytes(addition)
    dump(out/'海妖完整新增17行.json',{key:dict(zip(LANGS,values[key])) for key in NEW})
    dump(out/'海妖中文源三字段修正.json',source_diff)
    report={'mode':'apply' if a.apply else 'dry-run','new_rows':len(rows),'languages':LANGS,'coverage':coverage,'implicit_empty':implicit_empty,'preserved_keys':{k:protected[k] for k in KEEP},'old_text_bytes':len(old_text),'old_text_sha256':sha(old_text),'new_rows_sha256':sha(addition),'target_keys':NEW,'source_changes':source_diff,'xlsx_scan_run':False,'runtime_tested':False}
    if a.apply:
        assert a.backup_root and a.backup_root.resolve().drive.upper()=='D:' and not a.backup_root.exists(),'Need new D: backup directory'
        a.backup_root.mkdir(parents=True)
        for path,(raw,new) in replacements.items():
            assert path.read_bytes()==raw,'Concurrent source change'
            (a.backup_root/path.name).write_bytes(raw)
        assert text_path.read_bytes()==old_text,'Concurrent Text change'
        (a.backup_root/'Text__Text.tsv').write_bytes(old_text)
        for path,(raw,new) in replacements.items(): path.write_bytes(new)
        text_path.write_bytes(old_text+addition)
        assert text_path.read_bytes().startswith(old_text)
        report['backup_root']=str(a.backup_root.resolve())
        report['new_text_sha256']=sha(old_text+addition)
        report['all_old_text_bytes_preserved']=True
    dump(out/'海妖多语言覆盖验证_20261030.json',report)
    print(json.dumps({'mode':report['mode'],'new_rows':17,'covered_keys':len(coverage),'old_text_bytes_preserved':report.get('all_old_text_bytes_preserved'),'rows':str(out/'海妖完整新增17行.tsv')},ensure_ascii=False))


if __name__=='__main__': main()

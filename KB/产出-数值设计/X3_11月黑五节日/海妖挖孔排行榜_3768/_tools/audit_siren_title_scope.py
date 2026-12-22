"""Read-only exact 15-key / six-DK audit for Rank2099 title rewards; no festival-wide scan."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path
from prepare_siren_registration_bundle import path_maps,block_for


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--target',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args()
    root=a.repo/'gdconfig/tsv';wanted={};chain=[]
    for filename,sheet,ids,fields in [('Item__Item.tsv','Item',[82051,82052,82053],['Name','Desc','ObtainTips']),('PlayerTitle__PlayerTitle.tsv','PlayerTitle',[133,134,135],['Name','ObtainDesc'])]:
        with (root/filename).open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f,delimiter='\t'))
        h=next(r for r in rows if r and r[0]=='ID')
        for row in rows:
            if row and row[0] in {str(i) for i in ids}:
                vals=dict(zip(h,row))
                for field in fields:
                    cn=vals[field];assert cn
                    key=f'TXT_{sheet}_{field}_{row[0]}';wanted[key]={'key':key,'source':filename,'id':row[0],'field':field,'cn':cn,'exists':False}
                if sheet=='Item':
                    title=int(vals['UseParameter'].split('|')[0]);assert title in (133,134,135) and vals['UseEffect']=='18'
                    chain.append({'item':int(row[0]),'use_effect':18,'parameter':vals['UseParameter'],'title':title,'item_dk':vals['DK_Icon']})
    assert len(wanted)==15
    with (root/'i18n/Text__Text.tsv').open(encoding='utf-8-sig',newline='') as f:
        for row in csv.reader(f,delimiter='\t'):
            if not row:continue
            for key in set(row[0].split('|'))&set(wanted):
                assert not wanted[key]['exists'],('Duplicate target key',key)
                wanted[key].update({'exists':True,'values':row[3:19],'complete_16':len(row)>=19 and all(row[3:19])})
    dk_records=[]
    for ns,prefix in [('Item','icon_global_sirentitle_'),('Activity','img_Activity_sirentitle_')]:
        rel_disp=f'client/Assets/Editor/Config/DisplayKey/Display_{ns}.asset';rel_path=f'client/Assets/Res/Config/DisplayKey/Path_{ns}.asset'
        source_display=(a.repo/rel_disp).read_text(encoding='utf-8-sig');_,source_paths=path_maps((a.repo/rel_path).read_text(encoding='utf-8-sig'))
        target_display=(a.target/rel_disp).read_text(encoding='utf-8-sig');_,target_paths=path_maps((a.target/rel_path).read_text(encoding='utf-8-sig'))
        for suffix in ('radiant','gold','silver'):
            bare=prefix+suffix;dk='DK_'+bare;block=block_for(source_display,bare)
            guid=next(x.split(': ',1)[1] for x in block if x.startswith('    guid: '));obj=source_paths[dk];p=a.target/'client'/obj
            source_file=a.repo/'client'/obj
            raw=source_file.read_bytes() if source_file.is_file() else subprocess.check_output(['git','-C',str(a.repo),'show','HEAD:client/'+obj])
            pointer=re.match(rb'version https://git-lfs.github.com/spec/v1\r?\noid sha256:([a-f0-9]{64})\r?\nsize (\d+)',raw)
            expected=pointer[1].decode() if pointer else hashlib.sha256(raw).hexdigest()
            physical='missing'
            if p.is_file():
                with p.open('rb') as f:head=f.read(200)
                physical='lfs_pointer' if head.startswith(b'version https://git-lfs') else ('real_same' if sha(p)==expected else 'real_different')
            registered=bool(re.search(r'^  - key: '+re.escape(bare)+r'\s*$',target_display,re.M))
            target_block=block_for(target_display,bare) if registered else []
            actual_meta=Path(str(p)+'.meta')
            meta_guid=re.search(r'^guid: ([a-f0-9]{32})',actual_meta.read_text(),re.M)[1] if actual_meta.is_file() else None
            whitelist=(a.target/'client/Assets/Editor/Config/tableResInfo.txt').read_text(encoding='utf-8-sig').splitlines()
            dk_records.append({'dk':dk,'namespace':ns,'source_type':block[1].split(': ',1)[1],'source_guid':guid,'source_path':obj,'source_sha256':expected,'main_display_registered':registered,'main_display_matches_source':target_block==block if registered else False,'main_path':target_paths.get(dk),'main_path_matches_source':target_paths.get(dk)==obj,'main_physical_path':str(p),'main_physical_state':physical,'main_meta_guid':meta_guid,'main_meta_matches_source':meta_guid==guid,'main_whitelisted':dk in whitelist})
    report={'rank_context':2099,'chain':chain,'target_keys':list(wanted.values()),'missing_count':sum(not v['exists'] for v in wanted.values()),'resources':dk_records,'numeric_changes':False,'art_generation':False,'target_modified':False,'runtime_tested':False}
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'missing_count':report['missing_count'],'dk_states':[{'dk':r['dk'],'display':r['main_display_registered'],'path':r['main_path_matches_source'],'physical':r['main_physical_state'],'meta':r['main_meta_matches_source'],'whitelist':r['main_whitelisted']} for r in dk_records],'report':str(a.report)},ensure_ascii=False))


if __name__=='__main__':main()

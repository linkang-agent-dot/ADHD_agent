"""Read-only 42-key regression check from generated language bytes and immutable TSV prefix."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from verify_siren_i18n_export import selected_map,sha_file


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--export-root',type=Path,required=True);ap.add_argument('--previous-export',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args()
    m=json.loads(a.manifest.read_text(encoding='utf-8'));expected={**m['old27_values'],**m['new15_values']};assert len(expected)==42
    table=a.repo/'gdconfig/tsv/i18n/Text__Text.tsv';live={}
    with table.open(encoding='utf-8-sig',newline='') as f:
        for row in csv.reader(f,delimiter='\t'):
            if not row:continue
            for key in set(row[0].split('|'))&set(expected):
                assert key not in live;live[key]=row[3:19]
                if key in m['new15_values']:assert len(row)==19,('Padding regression',key,len(row))
    assert live==expected,'Target text values changed'
    for key,cn in m['source_cn'].items():assert live[key][0]==cn
    with Path(m['backup']).open('rb') as old,table.open('rb') as cur:
        count=0
        while chunk:=old.read(1024*1024):assert cur.read(len(chunk))==chunk;count+=len(chunk)
        tail=cur.read();assert tail==(a.manifest.parent/'榜奖完整新增15行_19列.tsv').read_bytes()
    assert sha_file(Path(m['backup']))==m['before_text_sha256']
    for name,digest in m['source_table_hashes'].items():assert sha_file(a.repo/'gdconfig/tsv'/name)==digest
    langs={}
    for i,lang in enumerate(m['languages']):
        p=a.export_root/'ProtoGen/i18n'/f'{lang}.bytes';values,total=selected_map(p,set(expected))
        for key,value in values.items():assert value==expected[key][i],('New bytes mismatch',lang,key)
        old,_=selected_map(a.previous_export/'ProtoGen/i18n'/f'{lang}.bytes',set(m['old27_values']))
        for key,value in old.items():assert values[key]==value,('Old27 binary regression',lang,key)
        langs[lang]={'sha256':sha_file(p),'map_entries':total,'exact_target_values':42,'previous27_unchanged':27}
    report={'target_keys':42,'languages':16,'exact_binary_values':672,'new15_binary_values':240,'previous27_values_unchanged':432,'old_text_prefix_bytes_preserved':count,'before_text_sha256':m['before_text_sha256'],'after_text_sha256':sha_file(table),'new_rows':15,'new_row_columns':19,'numeric_source_tables_unchanged':True,'language_files':langs,'output':str(a.export_root),'full_resource_export_run':False,'runtime_tested':False,'committed':False}
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='language_files'},ensure_ascii=False))


if __name__=='__main__':main()

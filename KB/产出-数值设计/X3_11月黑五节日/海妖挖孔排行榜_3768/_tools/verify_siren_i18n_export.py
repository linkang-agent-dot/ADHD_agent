"""Verify exact scoped translations from official language bytes without loading full maps."""
import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path


def sha_file(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def varint(f):
    result=shift=0
    while True:
        b=f.read(1)
        if not b:
            assert shift==0,'Truncated varint'
            return None
        v=b[0]; result|=(v&127)<<shift
        if v<128:return result
        shift+=7; assert shift<64


def selected_map(p, keys):
    found={}; total=0
    with p.open('rb') as f:
        while True:
            tag=varint(f)
            if tag is None:break
            assert tag==10,('Unexpected map wire field',tag)
            size=varint(f); entry=f.read(size); assert len(entry)==size
            e=io.BytesIO(entry); assert varint(e)==10
            n=varint(e); key=e.read(n).decode('utf-8')
            assert varint(e)==18
            n=varint(e); value=e.read(n).decode('utf-8'); assert not e.read(1)
            total+=1
            if key in keys:
                assert key not in found,('Duplicate key in binary',key)
                found[key]=value
    assert set(found)==keys,('Binary target missing',keys-set(found))
    return found,total


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--export-root',type=Path,required=True)
    ap.add_argument('--case-output',type=Path,required=True)
    a=ap.parse_args(); out=a.case_output
    manifest=json.loads((out/'海妖多语言覆盖验证_20261030.json').read_text(encoding='utf-8'))
    keys={x['key'] for x in manifest['coverage']}; assert len(keys)==27
    tsv=a.repo/'gdconfig/tsv/i18n/Text__Text.tsv'; expected={}
    with tsv.open('r',encoding='utf-8-sig',newline='') as f:
        for row in csv.reader(f,delimiter='\t'):
            if not row:continue
            for key in set(row[0].split('|'))&keys:
                assert key not in expected,('Duplicate target',key)
                assert len(row)>=19 and all(row[3:19])
                expected[key]=row[3:19]
    assert set(expected)==keys
    for c in manifest['coverage']: assert expected[c['key']][0]==c['source_cn']
    review=json.loads((out/'海妖完整新增17行.json').read_text(encoding='utf-8'))
    for key,vals in review.items(): assert expected[key]==[vals[lang] for lang in manifest['languages']]
    language_reports={}
    for i,lang in enumerate(manifest['languages']):
        p=a.export_root/'ProtoGen/i18n'/f'{lang}.bytes'
        vals,total=selected_map(p,keys)
        for key,val in vals.items(): assert val==expected[key][i],('Binary value mismatch',lang,key)
        rule=vals['TXT_RuleTips_Content_16088']
        assert rule.count(r'\n')==3 and '\n' not in rule and rule.count('1500')==1
        language_reports[lang]={'sha256':sha_file(p),'bytes':p.stat().st_size,'map_entries':total,'exact_target_values':len(vals)}
    backup=Path(manifest['backup_root']); old_bytes=0
    with (backup/'Text__Text.tsv').open('rb') as old,tsv.open('rb') as current:
        while chunk:=old.read(1024*1024):
            assert current.read(len(chunk))==chunk,'Old Text byte-prefix altered'
            old_bytes+=len(chunk)
        assert current.read()==(out/'海妖完整新增17行.tsv').read_bytes()
    source_checks=[]
    for change in manifest['source_changes']:
        name=change['file']; before=(backup/name).read_bytes().splitlines(keepends=True)
        after=(a.repo/'gdconfig/tsv'/name).read_bytes().splitlines(keepends=True)
        assert len(before)==len(after)
        header=next(l.rstrip(b'\r\n').split(b'\t') for l in before if l.startswith(b'ID\t'))
        index=header.index(change['field'].encode()); differences=[]
        for x,y in zip(before,after):
            if x!=y:
                x=x.rstrip(b'\r\n').split(b'\t');y=y.rstrip(b'\r\n').split(b'\t')
                assert x[0].decode()==change['id'] and y[index].decode()==change['new_cn']
                assert [i for i,(a,b) in enumerate(zip(x,y)) if a!=b]==[index]
                differences.append(change['id'])
        assert differences==[change['id']]
        source_checks.append({'file':name,'changed_rows':differences,'only_field':change['field']})
    sys.path.insert(0,str(a.export_root/'python_pb'))
    import MechaSkin_pb2
    skin=MechaSkin_pb2.CMechaSkin(); skin.ParseFromString((a.export_root/'ProtoGen/MechaSkin.bytes').read_bytes())
    assert skin.Configs[40020203].DKHeadIcon==skin.Configs[40020204].DKHeadIcon=='DK_Img_C_H_40020203'
    assert skin.Configs[40020203].Quality==4 and skin.Configs[40020204].Quality==3
    assert skin.Configs[40020203].DKModel=='DK_Mecha_SeaDragon3' and not skin.Configs[40020204].DKModel
    assert list(skin.Configs[40020204].DKSirenVideo)==['DK_video_siren_gold_tiamat_coronation_1']
    official=a.repo/'gdconfig/Tools/table_exporter/tableResInfo.txt'
    installed=a.repo/'client/Assets/Editor/Config/tableResInfo.txt'
    assert official.read_bytes()==installed.read_bytes(),'Resource whitelist differs; review before copying'
    report={'export_root':str(a.export_root),'target_keys':len(keys),'languages':len(language_reports),'exact_binary_values':len(keys)*len(language_reports),'language_files':language_reports,'old_text_bytes_preserved':old_bytes,'new_rows_exactly_match_review':True,'source_changes_only_expected':source_checks,'resource_whitelist_unchanged':True,'skin_quality_model_head_split_preserved':True,'runtime_tested':False}
    (out/'海妖多语言bytes与范围验证_20261030.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='language_files'},ensure_ascii=False))


if __name__=='__main__': main()

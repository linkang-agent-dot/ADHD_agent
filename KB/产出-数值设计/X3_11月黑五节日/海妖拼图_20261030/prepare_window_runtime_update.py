"""只读主工程，准备卡111媒体/文本精确运行覆盖候选。绝不写共享工程或切Play。"""
import argparse, csv, hashlib, importlib, json, sys, shutil
from datetime import datetime, timezone
from pathlib import Path

CASE=Path(__file__).resolve().parent
WT=Path(r'C:\x3p-wt-siren-puzzle-20261030')
MAIN=Path(r'C:\x3-project')
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
assert not args.out.exists(),'候选目录已存在，请指定新目录，禁止覆盖旧证据'
disk_root=args.out
while not disk_root.exists(): disk_root=disk_root.parent
needed=sum(p.stat().st_size for p in (MAIN/'client/Assets/Res/Config/ProtoGen/i18n').glob('*.bytes'))
assert shutil.disk_usage(disk_root).free > needed+200*1024*1024,'目标盘空间不足；不删除既有文件，请改用有空间的盘'
sys.path.insert(0,str(WT/'gdconfig/temp_dev/python_pb'))
sys.path.insert(0,str(WT/'gdconfig/Tools/table_exporter'))
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import MemorialCard_pb2,Dialogue_pb2,gen_i18n,x3_i18n_bytes
sha=lambda b:hashlib.sha256(b).hexdigest()
source=WT/'gdconfig/temp_dev/ProtoGen';shared=MAIN/'client/Assets/Res/Config/ProtoGen'
report={'created_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'offline candidate only; shared bytes/media/Play unchanged','config_checks':[],'media':[],'locales':[]}
for name,cls,ids in [('MemorialCard',MemorialCard_pb2.CMemorialCard,[111]),('Dialogue',Dialogue_pb2.CDialogue,list(range(1110101,1110107))+list(range(1110201,1110207)))]:
    current=cls();current.ParseFromString((shared/(name+'.bytes')).read_bytes())
    target=cls();target.ParseFromString((source/(name+'.bytes')).read_bytes())
    assert all(i in current.Configs and current.Configs[i].SerializeToString(deterministic=True)==target.Configs[i].SerializeToString(deterministic=True) for i in ids),(name,'目标结构缺失或不同，不能只换文本')
    report['config_checks'].append({'table':name,'ids':ids,'equal':True,'action':'No config bytes replacement necessary; text localized separately'})

manifest=json.loads((CASE/'窗边整套资源交接.json').read_text(encoding='utf-8'))
for a in manifest['assets']:
    src=Path(a['source']);dst=MAIN/a['path'];meta=Path(str(dst)+'.meta')
    assert sha(src.read_bytes())==a['sha256'] and sha(meta.read_bytes())==a['meta_sha256']
    old=sha(dst.read_bytes());assert old in [a['expected_previous_shared_sha256'],a['sha256']],(dst,'第三种SHA，拒绝覆盖')
    report['media'].append({'path':a['path'],'source':str(src),'before_sha256':old,'after_sha256':a['sha256'],'meta_sha256':a['meta_sha256']})

rows=list(csv.reader((CASE/'本次新增多语言.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
assert len(rows)==25 and len({k for r in rows[3:] for k in r[0].split('|')})==30
payload=[]
for col,lang in enumerate(rows[0][3:19],3):
    target={key:r[col] for r in rows[3:] for key in r[0].split('|')}
    f=shared/'i18n'/f'{lang}.bytes';oldraw=f.read_bytes();old=x3_i18n_bytes.load(str(f))
    # Official serializer must round-trip the complete current binary before merging.
    assert gen_i18n.serialize_string_string_map_in_order(old.items())==oldraw,(lang,'非标准/重复/未知字段，拒绝覆盖')
    merged=old.copy();merged.update(target)
    assert all(merged[k]==v for k,v in old.items() if k not in target)
    assert set(old)<=set(merged) and len(merged)==len(old)+len(set(target)-set(old))
    newraw=gen_i18n.serialize_string_string_map_in_order(merged.items())
    payload.append((lang,newraw))
    report['locales'].append({'lang':lang,'relative':f'i18n/{lang}.bytes','before_sha256':sha(oldraw),'after_sha256':sha(newraw),'after_md5':hashlib.md5(newraw).hexdigest(),'keys_before':len(old),'keys_after':len(merged),'target_keys':30,'changed_keys':[k for k,v in target.items() if old.get(k)!=v],'unrelated_keys_preserved':len(set(old)-set(target))})
report['shared_md5_manifest_sha256']=sha((shared/'AllTableDataMd5.txt').read_bytes())
args.out.mkdir(parents=True);(args.out/'i18n').mkdir()
for lang,raw in payload:
    f=args.out/'i18n'/f'{lang}.bytes';f.write_bytes(raw)
    restored=x3_i18n_bytes.load(str(f));assert len(restored)==next(r['keys_after'] for r in report['locales'] if r['lang']==lang)
    assert all(restored[k]==r[3+list(rows[0][3:19]).index(lang)] for r in rows[3:] for k in r[0].split('|'))
(args.out/'preflight.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(CASE/'窗边运行接入_最新候选.json').write_text(json.dumps({'candidate':str(args.out),'manifest':str(args.out/'preflight.json'),'shared_updated':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'candidate':str(args.out),'config_targets_equal':13,'media_ready':len(report['media']),'languages':len(report['locales']),'changed_keys':{r['lang']:len(r['changed_keys']) for r in report['locales']},'all_unrelated_values_preserved':True,'shared_updated':False},ensure_ascii=False,indent=2))

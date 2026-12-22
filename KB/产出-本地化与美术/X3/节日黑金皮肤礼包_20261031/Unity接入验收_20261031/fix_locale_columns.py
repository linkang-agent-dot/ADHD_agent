from pathlib import Path
import sys,json,csv,io,hashlib,datetime
sys.path.insert(0,r'C:\x3-project\gdconfig\Tools\table_exporter')
from gen_i18n import serialize_string_string_map_in_order
from google.protobuf import descriptor_pb2,descriptor_pool,message_factory
r=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\节日黑金皮肤礼包_20261031\Unity接入验收_20261031')
s=json.loads((r.parent/'皮肤配置_103603/新增文本_16语.json').read_text(encoding='utf-8-sig'));langs=s['languages']
fd=descriptor_pb2.FileDescriptorProto(name='locale_fix.proto',package='bgreview',syntax='proto3');m=fd.message_type.add(name='Locale');e=m.nested_type.add(name='Entry');e.options.map_entry=True;e.field.add(name='key',number=1,type=9,label=1);e.field.add(name='value',number=2,type=9,label=1);m.field.add(name='vals',number=1,type=11,label=3,type_name='.bgreview.Locale.Entry');pool=descriptor_pool.DescriptorPool();pool.Add(fd);L=message_factory.GetMessageClass(pool.FindMessageTypeByName('bgreview.Locale'))
base=Path(r'C:\x3-project\client\Assets\Res\Config\ProtoGen');bak=r/'语言列修正前备份';bak.mkdir(exist_ok=False);records=[]
for j,lang in enumerate(langs):
 p=base/'i18n'/f'{lang}.bytes';raw=p.read_bytes();before=L.FromString(raw);values=dict(before.vals);keys=[]
 for row in s['rows']:
  assert len(row)==3+len(langs)
  for k in row[0].split('|'): values[k]=row[j+3];keys.append(k)
 (bak/p.name).write_bytes(raw);after=serialize_string_string_map_in_order(values.items());probe=L.FromString(after)
 assert all(probe.vals[k]==v for k,v in before.vals.items() if k not in keys)
 assert all(probe.vals[k]==row[j+3] for row in s['rows'] for k in row[0].split('|'))
 p.write_bytes(after);records.append({'lang':lang,'keys':{k:probe.vals[k] for k in keys},'sha256':hashlib.sha256(after).hexdigest()})
p=Path(r'C:\x3p-wt-blackgold-skinpack-20261031\gdconfig\tsv\i18n\Text__Text.tsv');raw=p.read_bytes();(bak/'Text__Text.tsv').write_bytes(raw);rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));replacement={x[0]:x for x in s['rows']};found=[]
for row in rows[3:]:
 if row and row[0] in replacement: row[:]=replacement[row[0]];found.append(row[0])
assert len(found)==len(replacement)
f=io.StringIO(newline='');csv.writer(f,delimiter='\t',lineterminator='\n').writerows(rows);p.write_text(f.getvalue(),encoding='utf-8')
p=base/'AllTableDataMd5.txt';raw=p.read_bytes();(bak/p.name).write_bytes(raw);lines=raw.decode('utf-8-sig').splitlines();targets={'i18n\\'+x+'.bytes' for x in langs};seen=set()
for i,line in enumerate(lines):
 name=line.split(' : ',1)[0].replace('/','\\')
 if name in targets: lines[i]=line.split(' : ',1)[0]+' : '+hashlib.md5((base/Path(name.replace('\\','/'))).read_bytes()).hexdigest();seen.add(name)
assert seen==targets;p.write_bytes(('\r\n'.join(lines)+'\r\n').encode('utf-8'))
(r/'语言列修正验证.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'verified_16_locales':records,'unrelated_values_preserved':True,'production_tsv':str(p),'gsheet':'not synced'},ensure_ascii=False,indent=2),encoding='utf-8')
print('fixed16locales; cn='+records[0]['keys']['TXT_HeroSkin_Name_103603'])

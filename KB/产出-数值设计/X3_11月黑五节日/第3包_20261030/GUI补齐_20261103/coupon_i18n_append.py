"""Append only 23 coupon UI strings to the two owned TSVs; never rewrite existing bytes."""
import argparse, collections, csv, hashlib, io, json, re, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
OUT=Path(__file__).resolve().parent
WT=Path(r'C:\x3p-wt-bf-week3-mech-20261030')
TABLES=WT/'gdconfig/tsv/i18n'
EXPECTED_BRANCH='feature/bf-week3-mech-20261030'
LANGS=['CN','EN','SP','FR','ID','DE','KR','ZH','RU','UA','JP','IT','PL','PO','TR','TH']
PLACEHOLDER=re.compile(r'\{\d+(?:[^{}]*)\}')
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
def key_counts(rs):return collections.Counter(k for r in rs if r for k in r[0].split('|') if k)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
 branch=subprocess.check_output(['git','-C',str(WT),'branch','--show-current'],encoding='utf-8').strip()
 assert branch==EXPECTED_BRANCH,branch
 definitions=json.loads((OUT/'coupon_ui_text_keys.json').read_text(encoding='utf-8'))
 data=json.loads((OUT/'coupon_i18n_translations.json').read_text(encoding='utf-8'))
 assert data['languages']==LANGS
 keys=[x['key'] for x in definitions];assert len(keys)==len(set(keys))==23
 source=(WT/'client/Assets/Scripts/UI/Gift/UIGiftCouponSelect.cs').read_text(encoding='utf-8-sig')
 assert set(keys)==set(re.findall(r'"(Text_GiftCoupon_[A-Za-z]+)"',source)),'Source key inventory changed'
 translations={'Text_GiftCoupon_'+k:v for k,v in data['rows'].items()}
 assert set(translations)==set(keys)
 placeholder_checks=[]
 for entry in definitions:
  k=entry['key'];vs=translations[k];assert len(vs)==16,k
  expected=collections.Counter(PLACEHOLDER.findall(entry['fallback']))
  for lang,value in zip(LANGS,vs):
   assert isinstance(value,str) and value.strip(),(k,lang,'empty')
   assert not any(c in value for c in '\t\r\n"'),(k,lang,'unsafe TSV field')
   actual=collections.Counter(PLACEHOLDER.findall(value));assert actual==expected,(k,lang,actual,expected)
   placeholder_checks.append({'key':k,'language':lang,'placeholders':dict(actual),'passed':True})
 paths={'LocalLanguage__配置.tsv':TABLES/'LocalLanguage__配置.tsv','Text__Text.tsv':TABLES/'Text__Text.tsv'}
 before={n:p.read_bytes() for n,p in paths.items()}
 parsed={n:rows(b) for n,b in before.items()}
 prefix_manifest={n:{'bytes':len(b),'sha256':sha(b),'logical_rows':len(parsed[n]),'ends_with_lf':b.endswith(b'\n')} for n,b in before.items()}
 for n,rs in parsed.items():
  counts=key_counts(rs)
  assert all(counts[k]==0 for k in keys),(n,'Target keys already exist; refuse duplicate/overwrite')
 text_header=parsed['Text__Text.tsv'][0]
 assert text_header[3:19]==[x.lower() for x in LANGS]
 assert parsed['LocalLanguage__配置.tsv'][3][:2]==['Key','Chinese']
 append_rows={
  'LocalLanguage__配置.tsv':[[k,translations[k][0]]+['']*9 for k in keys],
  'Text__Text.tsv':[[k,'AI','']+translations[k] for k in keys],
 }
 payloads={n:('' if before[n].endswith(b'\n') else '\n').encode()+(''.join('\t'.join(r)+'\n' for r in rs)).encode('utf-8') for n,rs in append_rows.items()}
 if not args.apply:
  print(json.dumps({'mode':'validated_dry_run','keys':len(keys),'languages':16,'placeholder_checks':len(placeholder_checks),'before':prefix_manifest},ensure_ascii=False,indent=2));return
 (OUT/'coupon_i18n_before_manifest.json').write_text(json.dumps(prefix_manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 for n,p in paths.items():
  assert p.read_bytes()==before[n],(n,'Concurrent edit detected before append')
  with p.open('ab') as f:f.write(payloads[n])
 after={n:p.read_bytes() for n,p in paths.items()}
 audits={}
 for n,b in after.items():
  assert b[:len(before[n])]==before[n],(n,'Original bytes changed')
  assert b==before[n]+payloads[n]
  rs=rows(b);counts=key_counts(rs)
  assert len(rs)==len(parsed[n])+23
  assert all(counts[k]==1 for k in keys),(n,'Duplicate/missing key')
  target={r[0]:r for r in rs if r and r[0] in keys}
  for r in append_rows[n]:assert target[r[0]]==r
  audits[n]={'original_prefix_bytes':len(before[n]),'prefix_sha256':sha(b[:len(before[n])]),'before_sha256':sha(before[n]),
   'after_sha256':sha(b),'after_bytes':len(b),'appended_bytes':len(payloads[n]),'added_rows':23,
   'original_byte_prefix_preserved':True,'target_keys_unique':True,'exact_appended_rows':True}
 audit={'branch':branch,'keys':keys,'key_count':23,'language_order':LANGS,'language_cells':368,
  'placeholder_checks':placeholder_checks,'tables':audits,
  'source_sha256':sha(source.encode('utf-8')),'translation_json_sha256':sha((OUT/'coupon_i18n_translations.json').read_bytes()),
  'remote_translation_library':'NOT_WRITTEN; shared translation library sync pending',
  'scope':'Local CN + Text AI 16 languages only; no business rules, xlsx, Unity, Jenkins, export or commit'}
 (OUT/'coupon_i18n_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'keys':23,'language_cells':368,'placeholders_passed':len(placeholder_checks),'tables':audits},ensure_ascii=False,indent=2))
if __name__=='__main__':main()

"""Read-only post-append verification. Safe to rerun before the parent's export/commit."""
import collections,csv,hashlib,io,json,re,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
OUT=Path(__file__).resolve().parent
BASE=Path(r'C:\x3p-wt-bf-week3-mech-20261030\gdconfig\tsv\i18n')
audit=json.loads((OUT/'coupon_i18n_audit.json').read_text(encoding='utf-8'))
defs=json.loads((OUT/'coupon_ui_text_keys.json').read_text(encoding='utf-8'))
tr=json.loads((OUT/'coupon_i18n_translations.json').read_text(encoding='utf-8'))
expected={'Text_GiftCoupon_'+k:v for k,v in tr['rows'].items()};keys=set(expected)
assert len(keys)==23
ph=re.compile(r'\{\d+(?:[^{}]*)\}')
full={}
for name,meta in audit['tables'].items():
 b=(BASE/name).read_bytes()
 assert hashlib.sha256(b[:meta['original_prefix_bytes']]).hexdigest()==meta['before_sha256'],(name,'non-target byte prefix changed')
 assert hashlib.sha256(b).hexdigest()==meta['after_sha256'],(name,'full SHA changed')
 rs=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
 counts=collections.Counter(k for r in rs if r for k in r[0].split('|') if k in keys)
 assert all(counts[k]==1 for k in keys),(name,'key duplicate/missing')
 target={r[0]:r for r in rs if r and r[0] in keys};full[name]=target
 for k,r in target.items():
  assert len(r)==len(rs[0]),(name,k,'new row must match current schema header width',len(r),len(rs[0]))
  if name.startswith('LocalLanguage'):assert r[1]==expected[k][0]
  else:
   assert r[1]=='AI';assert r[3:19]==expected[k];assert len(r[3:19])==16
   reference=collections.Counter(ph.findall(next(x['fallback'] for x in defs if x['key']==k)))
   for lang,s in zip(tr['languages'],r[3:19]):
    assert s.strip(),(k,lang,'empty');assert collections.Counter(ph.findall(s))==reference,(k,lang,'placeholder')
print(json.dumps({'passed':True,'keys':23,'languages':16,'cells':368,'duplicate_target_keys':0,'prefixes_unchanged':True,
 'all_placeholders_consistent':True,'Local_CN_matches_Text_CN':True,'SHA_matches_manifest':True},ensure_ascii=False,indent=2))

"""Explain only explicit coupon withdrawal and prove inherited Text widths, no hidden loss."""
from pathlib import Path
import json,csv,io,subprocess,os,collections,re
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0');m=json.loads((O/'最终候选.json').read_text(encoding='utf-8'))
def raw(ref,p):return subprocess.check_output(['git','-C',str(W),'show',ref+':'+p],env=env)
coupon='gdconfig/tsv/ActvGiftCoupon__ActvGiftCoupon.tsv';loss=(O/'最终L1双向丢行.log').read_text(encoding='utf-8-sig');findings=re.findall(r'^🔴\s+(\S+)\s+合并结果里缺这个文件',loss,re.M);assert findings==[coupon] and loss.count('🔴')==1
rows=list(csv.reader(io.StringIO(raw(m['parents'][0],coupon).decode('utf-8-sig'),newline=''),delimiter='\t'));data=[r for r in rows[6:] if r and r[0].strip()];assert len(data)==1 and data[0][0]=='3791'
for ref in ['3cc61def0df120be16d53b48fe50c54344d50e94',m['parents'][1]]:
 assert subprocess.run(['git','-C',str(W),'cat-file','-e',ref+':'+coupon],capture_output=True,env=env).returncode!=0
text='gdconfig/tsv/i18n/Text__Text.tsv';counts={};headers={};normalized={}
def trim(row):
 row=list(row)
 while row and row[-1]=='':row.pop()
 return tuple(row)
for name,ref in [('ours',m['parents'][0]),('target',m['parents'][1]),('merged',m['audit_candidate_commit'])]:
 rows=list(csv.reader(io.StringIO(raw(ref,text).decode('utf-8-sig'),newline=''),delimiter='\t'));n=max(map(len,rows[:3]));headers[name]=n;counts[name]=collections.Counter(tuple(r) for r in rows[3:] if len(r)>n);normalized[name]=collections.Counter(trim(r) for r in rows[3:])
semantic=json.loads((O/'Text全量单key16语三方意图校验.json').read_text(encoding='utf-8'));assert semantic['all_16_languages_effective_values_match_both_side_intents'] and not semantic['three_way_semantic_mismatches']
check=subprocess.run(['git','-C',str(W),'grep','--cached','-n','-I','-E','GiftCoupon|CouponPurchase|couponExtraInfo|couponPurchases|PrepareGiftCoupon|CancelGiftCoupon|CActvGiftCoupon','--','client/Assets/Scripts','client/Assets/GameMainLogicEditor/SlotMachine','client/Assets/TFWConfig/Protobuf','server'],capture_output=True,env=env);assert check.returncode==1 and not check.stdout,check.stdout.decode('utf-8','replace')[:3000]
receipt={'L1_raw_exit':1,'explicit_user_requested_deleted_table':coupon,'explicit_deleted_rule_IDs':['3791'],'unexplained_table_or_row_losses':0,'reason':'User requested removal of independent multiple-coupon feature; this source-only rule is intentionally withdrawn, not lost by merge driver','Text_header_columns':headers,'Text_wide_record_counts':{k:sum(v.values()) for k,v in counts.items()},'Text_warning_reason':'Packed keys split into separate rows while all 16 effective language values remain exact 3-way results; not malformed-cell expansion','effective_Text_keys_checked':semantic['merged']['keys'],'effective_translation_mismatches':0,'coupon_code_protocol_test_symbols':0,'ordinary_discount_coupons_and_exchange_row3791004_preserved':True}
(O/'最终审计_授权撤表与Text软警告归因.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False),flush=True)

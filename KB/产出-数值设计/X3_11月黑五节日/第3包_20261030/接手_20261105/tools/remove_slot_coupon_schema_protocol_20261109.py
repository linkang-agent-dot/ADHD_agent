"""Remove only coupon-owned schema/wire/editor entry points; keep approved slot values."""
from pathlib import Path
import json,re,subprocess,hashlib,shutil,os
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current'],env=env).strip()==b'feature/bf-slot-v1-df-20261105'
paths=['client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs','client/Assets/TFWConfig/Protobuf/gift.proto','client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvGiftCoupon.cs','client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvGiftCoupon.cs.meta','gdconfig/tsv/ActvGiftCoupon__ActvGiftCoupon.tsv','gdconfig/schemas/gift_coupon/ActvGiftCoupon.tsv.schema'];rows=[]
for rel in paths:
 p=W/rel;assert p.is_file(),rel;dst=O/'撤券原像'/rel;assert not dst.exists();dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);rows.append({'path':rel,'before_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
p=W/paths[0];s=p.read_bytes().decode('utf-8-sig');s2,n=re.subn(r'^        private const string GIFT_(?:DIRECTORY|LAYOUT_SPEC) = [^\r\n]+\r?\n','',s,flags=re.M);assert n==2
start=s2.index('        [MenuItem("Tools/Activity/Build Gift Coupon")]');end=s2.index('        private static void BuildMain()',start);assert 'public static void BuildGiftCoupon()' in s2[start:end];s2=s2[:start]+s2[end:];assert 'GiftCoupon' not in s2 and 'GIFT_' not in s2;p.write_bytes(s2.encode('utf-8'))
p=W/paths[1];s=p.read_bytes().decode('utf-8-sig');s,n=re.subn(r'^  BuyGiftCouponExtraInfo couponExtraInfo = 16;[^\r\n]*', '  reserved 16; // Withdrawn unpublished extension; do not reuse.',s,flags=re.M);assert n==1
start=s.index('// 礼包多倍券购买凭证');suffix=s[start:];assert re.findall(r'^message (\w+)',suffix,re.M)==['BuyGiftCouponExtraInfo','PrepareGiftCouponReq','PrepareGiftCouponAck','CancelGiftCouponReq','CancelGiftCouponAck'];s=s[:start].rstrip()+'\r\n';assert 'couponExtraInfo' not in s and 'serverRechargeBargainExtraInfo = 15' in s;p.write_bytes(s.encode('utf-8'))
for rel in paths[2:]:
 p=W/rel;assert p.resolve().is_relative_to(W);p.unlink()
version='client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs';target=json.loads((O/'最新合流_基点.json').read_text(encoding='utf-8'))['target'];raw=subprocess.check_output(['git','-C',str(W),'show',target+':'+version],env=env);assert b'MESSAGE_VERSION = 2668' in raw;(W/version).write_bytes(raw)
for r in rows:r['after_sha256']=hashlib.sha256((W/r['path']).read_bytes()).hexdigest() if (W/r['path']).is_file() else None
(O/'撤券_主线程schema协议改动.json').write_text(json.dumps({'files':rows,'target_version_seed':2668,'wire16_reserved':True,'slot_item_values_and_inert_coupon_icon_unchanged':True},ensure_ascii=False,indent=2),encoding='utf-8');print('Coupon schema/runtime config class, wire messages and Builder menu removed; official generation next',flush=True)

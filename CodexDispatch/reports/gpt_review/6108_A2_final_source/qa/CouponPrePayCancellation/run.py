"""Compile real coupon/WebPay/selector code and real server cancellation with external boundary doubles."""
from pathlib import Path
import argparse, hashlib, json, re, subprocess

HERE=Path(__file__).resolve().parent
REPO=HERE.parent.parent
SOURCES=[
    'client/Assets/Scripts/Entity/Player/Gift/GiftMeta.GiftCoupon.cs',
    'client/Assets/Scripts/Entity/Player/Gift/GiftMeta.WebPay.cs',
    'client/Assets/Scripts/UI/UITokenPayWebSelect.cs',
    'client/Assets/Scripts/UI/Gift/UIGoldBrickShortageDialog.cs',
    'client/Assets/Scripts/CSSharedHotfix/Common/Utils/GiftCouponPackHotfixPolicy.cs',
    'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs',
    'client/Assets/Scripts/Sdk/TGS/TgsHelper.Pay.cs',
    'client/Assets/Scripts/Entity/Player/Gift/GiftMeta.cs',
    'client/Assets/Scripts/CSShared/Game/DataModel/GiftData.CouponPack.cs',
]
def extract(text,marker):
    start=text.index(marker);opening=text.index('{',start);end=opening+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--source-ref');args=ap.parse_args()
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    manifest={'source_ref':args.source_ref or 'worktree','sources':[],'fixtures':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.cs')}}
    snapshots=[]
    for rel in SOURCES:
        raw=subprocess.check_output(['git','-C',str(REPO),'show',args.source_ref+':'+rel]) if args.source_ref else (REPO/rel).read_bytes()
        path=out/Path(rel).name;path.write_bytes(raw);snapshots.append(path);manifest['sources'].append({'path':rel,'sha256':hashlib.sha256(raw).hexdigest()})
    server=snapshots[5].read_text(encoding='utf-8-sig')
    cancel=extract(server,'private async Task OnCancelGiftCouponReq(')
    reuse=extract(server,'private async Task SaveReusedGiftCouponPackAsync(')
    prepare=extract(server,'private async Task OnPrepareGiftCouponReq(')
    assert prepare.count('await SaveReusedGiftCouponPackAsync(')==2
    for name in ('previous','pending'):
        assert prepare.index(name+'.preparedAt = refreshedAt.Value;') < prepare.index('await SaveReusedGiftCouponPackAsync('+name+');')
        assert prepare.index('await SaveReusedGiftCouponPackAsync('+name+');') < prepare.index('GetCouponPackInfo('+name+')')
    assert 'prePayCancelEligible = GiftCouponPackHotfixPolicy.IsPurchaseTokenFromRequest(token, req.requestID)' in prepare
    model=extract(snapshots[8].read_text(encoding='utf-8-sig'),'public sealed class GiftCouponPackPurchase')
    (out/'Purchase.RealModel.cs').write_text('using System.Collections.Generic;\nnamespace DataModel {\n'+model+'\n}',encoding='utf-8')
    late=server[server.index('var hasReservation = GiftCouponPackHotfixPolicy.CountsAsReservation('):server.index('if (local && CheckCanBuyGift(giftID, packID, extra)')]
    reserved_start=server.index('var reserved = Data.couponPackPurchases.Values.Count(')
    reserved_end=server.index('if (shortageErr != 0)',reserved_start)
    reserved=server[reserved_start:reserved_end]
    wrapper='using System; using System.Linq; using System.Threading.Tasks; using cspb; using GameCommon; using DataModel; using TFWExtension;\nnamespace ServerProbe { public sealed partial class Server {\n'+cancel+'\n'+reuse
    wrapper+='\nprivate async Task CheckLatePaidCouponGuardAsync(GiftCouponPackPurchase purchase) { var packID = purchase.packID; var now = GameTime.Time; const bool local = false; const string orderKey = "Paid:fixture-order"; const string hash = "fixture";\n'+late+'\n}\n'
    wrapper+='public bool ProbeLatePaidCouponGuard(GiftCouponPackPurchase purchase) { var before = PaidUnsettledReasons.Count; CheckLatePaidCouponGuardAsync(purchase).GetAwaiter().GetResult(); return PaidUnsettledReasons.Count == before; }\n'
    wrapper+='public int OtherSkuShortage() { var rule = new FakeRule(); var now = GameTime.Time;\n'+reserved+'\nreturn shortageErr; } } }'
    (out/'Server.RealMethods.cs').write_text(wrapper,encoding='utf-8')
    sdk=snapshots[6].read_text(encoding='utf-8-sig')
    assert 'CancelGiftCoupon(extension.ExtraInfo, "missing_pay_token")' in sdk
    assert 'CancelGiftCoupon(extension.ExtraInfo, "IAS_ERROR_PAYMENT_IS_CANCEL")' in sdk
    core=snapshots[7].read_text(encoding='utf-8-sig')
    coupon=snapshots[0].read_text(encoding='utf-8-sig')
    owner_forwarded=('ReqBuyGift(giftID, extraInfo, onItemBought, null);' in core
        and 'BuyGiftInCashMode(giftID, giftCfgID, packPriceId, extraInfo, onItemBought, canContinue);' in core
        and 'ReqBuyGift(request.giftId, extra, request.completed, request.canContinue);' in coupon)
    (out/'Wiring.Contract.cs').write_text('internal static class ProductionWiring { public static bool OwnerForwarded = '+str(owner_forwarded).lower()+'; }',encoding='utf-8')
    sdks=subprocess.check_output(['dotnet','--list-sdks'],text=True,encoding='utf-8').strip().splitlines();version,base=re.match(r'^(\S+) \[(.*)\]$',sdks[-1]).groups();csc=Path(base)/version/'Roslyn/bincore/csc.dll'
    refs=sorted((Path(base).parent/'packs/Microsoft.NETCore.App.Ref').glob('8.*/ref/net8.0'))[-1]
    exe=out/'CouponPrePayCancellation.dll'
    fixtures=out/'fixtures';fixtures.mkdir(exist_ok=True)
    fixture_files=[]
    for path in HERE.glob('*.cs'):
        frozen=fixtures/path.name;frozen.write_bytes(path.read_bytes());fixture_files.append(frozen)
    files=fixture_files+snapshots[:5]+[out/'Server.RealMethods.cs',out/'Purchase.RealModel.cs',out/'Wiring.Contract.cs']
    rsp=['-target:exe','-nologo','-warn:4','-langversion:9.0','-nostdlib+','-define:UNITY_EDITOR,_CLIENTLOGIC_',f'-out:"{exe}"']+[f'-r:"{p}"' for p in refs.glob('*.dll')]+[f'"{p}"' for p in files]
    (out/'compile.rsp').write_text('\n'.join(rsp),encoding='utf-8')
    p=subprocess.run(['dotnet',str(csc),'@'+str(out/'compile.rsp')],capture_output=True,text=True,encoding='utf-8',errors='replace');(out/'compile.log').write_text(p.stdout+p.stderr,encoding='utf-8');manifest['compile_exit']=p.returncode
    if p.returncode:
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');print(p.stdout+p.stderr);return p.returncode
    exe.with_suffix('.runtimeconfig.json').write_text(json.dumps({'runtimeOptions':{'tfm':'net8.0','framework':{'name':'Microsoft.NETCore.App','version':'8.0.0'}}}),encoding='utf-8')
    p=subprocess.run(['dotnet',str(exe),str(out/'results.json')],capture_output=True,text=True,encoding='utf-8',errors='replace');(out/'run.log').write_text(p.stdout+p.stderr,encoding='utf-8');manifest['run_exit']=p.returncode;manifest['dll_sha256']=hashlib.sha256(exe.read_bytes()).hexdigest()
    if not args.source_ref:
        manifest['source_unchanged_during_run']=all(hashlib.sha256((REPO/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in manifest['sources']);assert manifest['source_unchanged_during_run']
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');print(p.stdout+p.stderr);return p.returncode
if __name__=='__main__':raise SystemExit(main())

from pathlib import Path
import json
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent
compiler = json.loads((root / '6088_client_checks/manifest.json').read_text(encoding='utf-8'))['compiler']
code = r'''
using System; using System.Linq; using cspb; using GameCommon; using GameCommon.Cfg; using Logic; using UI;
internal static class RouteReviewCases {
    static void Need(bool value, string text) { if (!value) throw new Exception(text); }
    public static void Main() {
        var native = new Fixture(); native.Meta.Pay.WebOpen = false; native.Cash();
        Need(native.Meta.Payments.Single() == "native", "no selector: real native route enters SDK");
        native.Meta.CancelGiftCoupon(native.Meta.PaidExtras.Single(), GiftCouponPackHotfixPolicy.PrePayAbortedCancelProof);
        Need(native.CancelCount == 0 && native.Server.OtherSkuShortage() == 1010064, "direct native has revoked fresh cancellation");
        Console.WriteLine("PASS direct native route goes through irreversible fresh-token removal");
        var quick = new Fixture(); quick.Cash(); CConstCfg.Instance.GpWebPayQuickOpen = 1;
        var p = quick.Server.Data.couponPackPurchases.Values.Single();
        var extra = new BuyGiftExtraInfo { couponExtraInfo = new CouponExtraInfo { purchaseToken = p.token, ruleID = Fixture.Pack, activityID = quick.Meta.Activity.ActiveID, couponItemID = p.couponItemID } };
        Need(quick.Meta.TryQuickWebPayForShortage(Fixture.Gift, Fixture.Pack, "price.199", CPack.I(Fixture.Pack), extra, (error, text) => {}), "real quick helper accepts configured route");
        Need(quick.Meta.Payments.Single() == "web", "quick helper enters web SDK");
        WndMgr.Selection.HideForTest();
        quick.Meta.CancelGiftCoupon(extra, GiftCouponPackHotfixPolicy.PrePayAbortedCancelProof);
        Need(quick.CancelCount == 0 && quick.Server.OtherSkuShortage() == 1010064, "quick handoff revokes cancellation before old selector callback");
        Console.WriteLine("PASS direct quick-Web helper goes through same irreversible removal; stale selector cannot release");
    }
}
'''
for iid in (6108, 6109):
    label = f'{iid}_A'
    out = root / (label + '_extra_checks')
    cs = out / 'RouteReviewCases.cs'
    cs.write_text(code, encoding='utf-8')
    lines = [f'-out:"{out / "RouteReviewCases.dll"}"' if line.startswith('-out:') else line
        for line in (root / (label + '_checks/compile.rsp')).read_text(encoding='utf-8').splitlines()]
    lines += ['-main:RouteReviewCases', f'"{cs}"']
    rsp = out / 'RouteReviewCases.rsp'
    rsp.write_text('\n'.join(lines), encoding='utf-8')
    p = subprocess.run(['dotnet', compiler, '@' + str(rsp)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    (out / 'RouteReviewCases_compile.log').write_text(p.stdout + p.stderr, encoding='utf-8'); p.check_returncode()
    (out / 'RouteReviewCases.runtimeconfig.json').write_bytes((root / (label + '_checks/CouponPrePayCancellation.runtimeconfig.json')).read_bytes())
    p = subprocess.run(['dotnet', str(out / 'RouteReviewCases.dll')], capture_output=True, text=True, encoding='utf-8', errors='replace')
    (out / 'RouteReviewCases_run.log').write_text(p.stdout + p.stderr, encoding='utf-8')
    print(label, p.stdout + p.stderr); p.check_returncode()

"""Re-run the original cold-state-loss sequence, preserving all previous evidence."""
import ast
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent
tree = ast.parse((root / '6108_6109_extra_probe.py').read_text(encoding='utf-8'))
code = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'code' for t in n.targets))
start = code.index('namespace ServerProbe {')
end = code.index('internal static class ReviewCases', start)
code = code[:start] + code[end:]
start = code.index('        Need(afterRestart.CancelCount == 1')
code = code[:start] + r'''
        Need(afterRestart.CancelCount == 0 && !oldPurchase.cancelled && !oldPurchase.prePayCancelEligible,
            "cold resumed selector must retain the old platform token and revoke persistent cancellation eligibility");
        afterRestart.Cash(Fixture.OtherPack);
        Need(afterRestart.Server.Data.couponPackPurchases.Count == 1 && afterRestart.Server.OtherSkuShortage() == 1010064,
            "other SKU cannot take the reserved coupon");
        Need(afterRestart.Server.ProbeLatePaidCouponGuard(oldPurchase), "actual late paid guard must accept the old reservation");
        afterRestart.Server.SettleBoundary(oldPurchase); afterRestart.Server.SettleBoundary(oldPurchase);
        Need(afterRestart.Server.Deliveries == 1 && afterRestart.Server.Storage.Count == 0, "boundary settlement is once only");
        Console.WriteLine("PASS original cold-state-loss sequence no longer reproduces P1; coupon retained, B blocked, exact late-paid guard passes");
    }
}
'''
legacy = r'''
using System; using System.Linq; using cspb; using GameCommon; using Logic; using UI;
internal static class LegacyReviewCases {
    static void Need(bool value, string text) { if (!value) throw new Exception(text); }
    public static void Main() {
        var f = new Fixture(); f.Cash(); WndMgr.Selection.ConfirmForTest(false);
        var purchase = f.Server.Data.couponPackPurchases.Values.Single();
        Need(f.Meta.Payments.Count == 1 && purchase.prePayCancelEligible, "new server fresh token handed to old client SDK");
        GameTime.Time = 100000;
        // Replay the callback TgsHelper.Pay.cs actually sends on IAS_ERROR_PAYMENT_IS_CANCEL.
        f.Meta.CancelGiftCoupon(f.Meta.PaidExtras.Single(), "IAS_ERROR_PAYMENT_IS_CANCEL");
        Need(f.CancelCount == 1 && purchase.cancelled && f.Server.Acks.Single().cancelled,
            "new server accepts old client's post-handoff SDK cancellation, even after 20s");
        f.Cash(Fixture.OtherPack);
        Need(f.Server.Data.couponPackPurchases.Count == 2, "other SKU now reserves the only coupon");
        bool denied = false;
        try { f.Server.ProbeLatePaidCouponGuard(purchase); }
        catch (InvalidOperationException e) { denied = e.Message.Contains("needs an available coupon"); }
        Need(denied, "exact production late paid guard rejects old order while B owns the coupon");
        Console.WriteLine("OBSERVED mixed-version boundary: previous client + A server, fresh SDK token cancelled, B reserves, late-paid guard rejects");
    }
}
'''
compiler = json.loads((root / '6088_client_checks/manifest.json').read_text(encoding='utf-8'))['compiler']
for iid in (6108, 6109):
    label = f'{iid}_A'
    out = root / (label + '_extra_checks')
    out.mkdir(exist_ok=True)
    snapshot = json.loads((root / (label + '_snapshot.json')).read_text(encoding='utf-8'))
    legacy_dir = out / 'official_base_client'
    legacy_dir.mkdir(exist_ok=True)
    for base in ('GiftMeta.GiftCoupon.cs', 'GiftMeta.WebPay.cs'):
        raw = subprocess.check_output(['git', '-C', 'C:/x3-project', 'show',
            snapshot['diff_refs']['base_sha'] + ':client/Assets/Scripts/Entity/Player/Gift/' + base])
        (legacy_dir / base).write_bytes(raw)
    for name, program, old_client in [('ReviewCases', code, False), ('LegacyReviewCases', legacy, True)]:
        cs = out / (name + '.cs')
        cs.write_text(program, encoding='utf-8')
        original = (root / (label + '_checks/compile.rsp')).read_text(encoding='utf-8')
        lines = []
        for line in original.splitlines():
            if line.startswith('-out:'):
                line = f'-out:"{out / (name + ".dll")}"'
            if old_client:
                for base in ('GiftMeta.GiftCoupon.cs', 'GiftMeta.WebPay.cs'):
                    if line.endswith('/' + base + '"') or line.endswith('\\' + base + '"'):
                        line = f'"{legacy_dir / base}"'
            lines.append(line)
        lines += ['-main:' + name, f'"{cs}"']
        rsp = out / (name + '.rsp')
        rsp.write_text('\n'.join(lines), encoding='utf-8')
        result = subprocess.run(['dotnet', compiler, '@' + str(rsp)], capture_output=True, text=True, encoding='utf-8', errors='replace')
        (out / (name + '_compile.log')).write_text(result.stdout + result.stderr, encoding='utf-8')
        result.check_returncode()
        (out / (name + '.runtimeconfig.json')).write_bytes((root / (label + '_checks/CouponPrePayCancellation.runtimeconfig.json')).read_bytes())
        result = subprocess.run(['dotnet', str(out / (name + '.dll'))], capture_output=True, text=True, encoding='utf-8', errors='replace')
        (out / (name + '_run.log')).write_text(result.stdout + result.stderr, encoding='utf-8')
        print(label, name, result.stdout + result.stderr)
        result.check_returncode()

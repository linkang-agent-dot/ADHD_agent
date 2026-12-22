import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent
compiler = json.loads((root / '6088_client_checks/manifest.json').read_text(encoding='utf-8'))['compiler']
code = r'''
using System;
using System.Collections;
using System.Linq;
using System.Reflection;
using cspb;
using GameCommon;
using Logic;
using UI;
namespace ServerProbe {
    public sealed partial class Server {
        public bool ProbeLatePaidCouponGuard(Purchase purchase) {
__REAL_LATE_GUARD__
            return true;
        }
    }
}
internal static class ReviewCases {
    static void Need(bool value, string text) { if (!value) throw new Exception(text); }
    static void ResetProcessPlatformLocks() {
        var locks = typeof(GiftMeta).GetField("sPendingPays", BindingFlags.NonPublic | BindingFlags.Static).GetValue(null);
        ((IDictionary)locks.GetType().GetField("mLocks", BindingFlags.NonPublic | BindingFlags.Instance).GetValue(locks)).Clear();
    }
    static Fixture ResumeAsNewMeta(Fixture old) {
        var next = new Fixture();
        next.Meta.Player.ID = old.Meta.Player.ID;
        foreach (var pair in old.Server.Data.couponPackPurchases) next.Server.Data.couponPackPurchases.Add(pair.Key, pair.Value);
        GameTime.Time = 11000; // 10s since original server preparation; inside the unchanged 20s window.
        return next;
    }
    public static void Main() {
        var duplicate = new Fixture(); duplicate.Cash(); WndMgr.Selection.HideForTest();
        var request = duplicate.Meta.Sent.OfType<CancelGiftCouponReq>().Single();
        duplicate.Server.Cancel(request);
        Need(duplicate.Server.Acks.All(a => a.cancelled) && duplicate.Server.OtherSkuShortage() == 0, "duplicate cancel must preserve one release");
        GameTime.Time = 22000; duplicate.Server.Cancel(request);
        Need(duplicate.Server.OtherSkuShortage() == 0, "expired duplicate cannot restore reservation");
        Console.WriteLine("PASS duplicate cancellation is effect-idempotent; expired duplicate does not re-reserve");

        var settled = new Fixture(); settled.Cash(); var settledPurchase = settled.Server.Data.couponPackPurchases.Values.Single();
        settledPurchase.settledOrderKey = "Paid:already-settled";
        settled.Server.Cancel(new CancelGiftCouponReq { purchaseToken = settledPurchase.token, proof = GiftCouponPackHotfixPolicy.PrePayAbortedCancelProof });
        Need(!settledPurchase.cancelled && settledPurchase.settledOrderKey == "Paid:already-settled", "settled record must not be cancelled");
        Console.WriteLine("PASS cancellation after simulated durable settlement leaves terminal order unchanged");

        var first = new Fixture(); first.Meta.Pay.NextResult = SdkBoundaryResult.UnknownFailure;
        first.Cash(); WndMgr.Selection.ConfirmForTest(true);
        var sameProcess = ResumeAsNewMeta(first); sameProcess.Cash(); WndMgr.Selection.HideForTest();
        Need(sameProcess.CancelCount == 0 && !sameProcess.Server.Data.couponPackPurchases.Values.Single().cancelled, "same-process meta recreation should preserve platform token guard");
        Console.WriteLine("PASS same-process meta recreation with same player/token preserves unknown-payment reservation");

        var beforeRestart = new Fixture(); beforeRestart.Meta.Pay.NextResult = SdkBoundaryResult.Pending;
        beforeRestart.Cash(); WndMgr.Selection.ConfirmForTest(true);
        var oldPurchase = beforeRestart.Server.Data.couponPackPurchases.Values.Single();
        Need(beforeRestart.Meta.Payments.Count == 1, "original token was handed to platform");
        ResetProcessPlatformLocks(); // Explicitly model only the loss of static client state on process restart.
        var afterRestart = ResumeAsNewMeta(beforeRestart); afterRestart.Cash(); WndMgr.Selection.HideForTest();
        Need(afterRestart.CancelCount == 1 && oldPurchase.cancelled && afterRestart.Server.Acks.Single().cancelled, "new selector cancels the old platform token after process-state loss");
        afterRestart.Cash(Fixture.OtherPack);
        bool blocked = false;
        try { afterRestart.Server.ProbeLatePaidCouponGuard(oldPurchase); }
        catch (InvalidOperationException error) { blocked = error.Message.Contains("needs an available coupon"); }
        Need(blocked, "the actual production late-paid guard must reject while new SKU reserves the only coupon");
        Console.WriteLine("OBSERVED RISK cold process-state loss within 20s: old platform token cancelled; other SKU reserves coupon; actual late-paid coupon guard rejects delivery");
    }
}
'''
for iid in (6108, 6109):
    source = root / f'{iid}_source/server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs'
    text = source.read_text(encoding='utf-8-sig')
    start = text.index('var reservedForOthers = purchase.cancelled ?')
    end = text.index('if (purchase.cancelled && Data.couponPackPurchases.Values.Any', start)
    program = code.replace('__REAL_LATE_GUARD__', text[start:end])
    out = root / f'{iid}_extra_checks'
    out.mkdir(exist_ok=True)
    cs = out / 'ReviewCases.cs'
    cs.write_text(program, encoding='utf-8')
    original = (root / f'{iid}_checks/compile.rsp').read_text(encoding='utf-8')
    lines = [f'-out:"{out / "ReviewCases.dll"}"' if line.startswith('-out:') else line for line in original.splitlines()]
    lines += ['-main:ReviewCases', f'"{cs}"']
    rsp = out / 'compile.rsp'
    rsp.write_text('\n'.join(lines), encoding='utf-8')
    for command, log in ((['dotnet', compiler, '@' + str(rsp)], 'compile.log'),):
        result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace')
        (out / log).write_text(result.stdout + result.stderr, encoding='utf-8')
        result.check_returncode()
    (out / 'ReviewCases.runtimeconfig.json').write_bytes((root / f'{iid}_checks/CouponPrePayCancellation.runtimeconfig.json').read_bytes())
    result = subprocess.run(['dotnet', str(out / 'ReviewCases.dll')], capture_output=True, text=True, encoding='utf-8', errors='replace')
    (out / 'run.log').write_text(result.stdout + result.stderr, encoding='utf-8')
    print(iid, result.stdout + result.stderr)
    result.check_returncode()
    (out / 'evidence.json').write_text(json.dumps({'iid': iid, 'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'scope': 'real UI/routing/cancel and exact late-paid coupon guard with process-state-loss simulation; not live restart or SDK charge', 'compile_exit': 0, 'run_exit': 0, 'observed_cold_state_loss_risk': True}, ensure_ascii=False, indent=2), encoding='utf-8')

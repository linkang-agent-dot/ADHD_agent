"""X3NEW-4078: run the actual payment tail and guard its Prepare/Buy call sites.

Small offline regression: no server boot, NuGet restore or Unity required.
This does not claim to verify SDK callbacks or full server compilation.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys


def run(args, **kwargs):
    return subprocess.run(args, check=True, text=True, encoding="utf-8", errors="replace", **kwargs)


def method(source, declaration):
    start = source.index(declaration)
    opening = source.index("{", start)
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[start:index + 1]
    raise AssertionError("method closing brace missing")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--baseline", help="Old revision whose actual payment tail must reproduce the Prepare failure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    gift_path = args.root / "server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs"
    coupon_path = args.root / "server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs"
    gift = gift_path.read_text(encoding="utf-8-sig")
    coupon = coupon_path.read_text(encoding="utf-8-sig")
    public_api = method(gift, "public ErrorCode CheckCanBuyGift(")
    purchase = method(gift, "private ErrorCode CheckCanBuyGift(")
    prepare = method(coupon, "private async Task OnPrepareGiftCouponReq(")
    buy = method(gift, "private void ApplyBuyGift(")
    assert "bool checkPayment" not in public_api[:public_api.index("{")], "retain original public three-parameter API"
    assert "CheckCanBuyGift(giftID, cfgID, extraInfo, checkPayment: true)" in public_api, "real purchases must always enter strict payment validation"
    assert prepare.count("CheckCanBuyGift(req.giftID, req.giftCfgID, req.extraInfo, checkPayment: false)") == 2, "new and idempotent Prepare must both skip only payment checks"
    assert "CheckCanBuyGift(giftID, cfgID, req.extarInfo)" in buy, "actual Buy must retain default strict validation"
    assert "checkPayment: false" not in buy, "actual Buy must never opt out of payment"
    assert coupon.count("checkPayment: false") == 2, "loose validation is restricted to the two Prepare sites"
    assert "CheckCanPrepareGiftCoupon" not in coupon, "remove the superseded PayFailed-swallowing helper"
    tail = purchase[purchase.rindex("            if (cfg.UseGem)"):]
    assert "else if (checkPayment)" in tail
    if "CheckBirthdayGiftOnSale" in gift:
        assert "CheckBirthdayGiftOnSale" not in public_api, "Prepare must not bypass a business guard left in the public wrapper"
        assert purchase.index("CheckBirthdayGiftOnSale") < purchase.rindex("if (cfg.UseGem)"), "retain upstream birthday eligibility for both Prepare and Buy"
    for token in ["GetExpectedPackPrice(cfg, extraInfo)", "cfg.BuyCount", "cfg.ColdTime", "cfg.PlayerLv"]:
        assert purchase.index(token) < purchase.rindex("if (cfg.UseGem)"), "business checks must precede the payment-only bypass: " + token
    assert prepare.index("if (activity == null) return;") < prepare.index("ack.errCode = CheckCanBuyGift"), "activity checks must remain before reservation"
    assert prepare.index("GetItemNum(rule.CouponItemID)") < prepare.index("Data.couponPackPurchases.Add"), "coupon availability must remain before reservation"
    unpaid = method(gift, "private static bool IsUnpaidCashPurchase(")
    tail = tail[:tail.rindex("}")]
    source = r'''
using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using System.Threading;
class Config { public bool UseGem; public int GemPrice; public string Price = "normal"; }
class Extra { public string realPackPrice; }
class PayMeta { public bool IsGoldBrickMode; public int Balance; public bool CheckInnerCurrencyEnough(int cost) => Balance >= cost; }
class ResMeta { public int Balance; public int IsResEnough(int _, int cost) => Balance >= cost ? 0 : 1010019; }
static class ResID { public const int GEM = 1; }
static class ServerSwitch { public static bool IS_PUBLIC_VERSION = true; public static bool ENABLE_CHECK_INNER_CURRENCY = true; }
static class ErrCode { public const int ErrCodePayFailed = 2; public const int ErrCodeInnerCurrencyNotEnough = 1010019; }
static class ErrCodeCommon { public const int ErrCodeSuccess = 0; }
class Price { public int Dollar; }
static class CPackPrice { public static Price I(string id) => new Price { Dollar = id == "cheap" ? 50 : 100 }; }
class Probe {
    Config cfg = new Config(); Extra extraInfo = new Extra(); PayMeta pay = new PayMeta(); ResMeta gem = new ResMeta();
    T GetMeta<T>() where T:class => (typeof(T) == typeof(PayMeta) ? (object)pay : gem) as T;
    public int Check(bool checkPayment = true) {
__TAIL__
    }
__UNPAID__
    static int cases;
    void Expect(string name, int expected, bool checkPayment = true) {
        var actual = Check(checkPayment); if(actual != expected) throw new Exception(name + ": expected " + expected + ", got " + actual);
        cases++; Console.WriteLine("PASS " + name);
    }
    public static void Main(string[] args) {
        var p = new Probe();
        p.pay.IsGoldBrickMode = true; p.pay.Balance = 0;
        p.Expect("gold shortage still blocks real purchase", 1010019);
        p.Expect("gold shortage permits Prepare", 0, false);
        p.pay.Balance = 100; p.Expect("exact gold balance buys normally", 0);
        p.pay.Balance = 99; p.Expect("one gold short blocks real purchase", 1010019);
        p.pay.IsGoldBrickMode = false;
        p.Expect("unpaid cash still blocks direct BuyGift", 2);
        p.Expect("cash permits Prepare before platform payment", 0, false);
        p.cfg.UseGem = true; p.cfg.GemPrice = 100;
        p.Expect("gem shortage stays strict during Prepare", 1010019, false);
        p.gem.Balance = 100; p.Expect("sufficient gems retain original route", 0, false);
        p.cfg.UseGem = false; p.pay.IsGoldBrickMode = true; p.extraInfo.realPackPrice = "cheap"; p.pay.Balance = 50;
        p.Expect("actual gold purchase checks selected price", 0);
        p.pay.Balance = 49; p.Expect("selected price shortage stays strict", 1010019);
        foreach(var path in args.Take(2)) {
            var assembly = Assembly.LoadFrom(Path.Combine(args[2], "Microsoft.CodeAnalysis.CSharp.dll"));
            var type = assembly.GetType("Microsoft.CodeAnalysis.CSharp.CSharpSyntaxTree");
            var parse = type.GetMethods().Single(m => m.Name == "ParseText" && m.GetParameters().Length == 5 && m.GetParameters()[0].ParameterType == typeof(string));
            var tree = parse.Invoke(null, new object[] {File.ReadAllText(path), null, path, Encoding.UTF8, CancellationToken.None});
            var diagnostics = (IEnumerable)tree.GetType().GetMethod("GetDiagnostics", new [] {typeof(CancellationToken)}).Invoke(tree, new object[] {CancellationToken.None});
            foreach(var diagnostic in diagnostics) if(diagnostic.GetType().GetProperty("Severity").GetValue(diagnostic).ToString() == "Error") throw new Exception(diagnostic.ToString());
            Console.WriteLine("SYNTAX_PASS " + path);
        }
        Console.WriteLine("PASS_TOTAL " + cases);
    }
}
'''.replace("__TAIL__", tail).replace("__UNPAID__", unpaid.replace("ErrorCode", "int"))
    probe = args.output / "PaymentGateProbe.cs"
    probe.write_text(source, encoding="utf-8")
    sdks = run(["dotnet", "--list-sdks"], capture_output=True).stdout.splitlines()
    sdk_line = next(line for line in reversed(sdks) if line.startswith("8."))
    version, directory = re.match(r"([^ ]+) \[([^]]+)\]", sdk_line).groups()
    dotnet_root = Path(directory).parent
    roslyn = Path(directory) / version / "Roslyn/bincore"
    reference_root = dotnet_root / "packs/Microsoft.NETCore.App.Ref"
    ref = sorted(reference_root.glob("8.*/ref/net8.0"))[-1]
    dll = args.output / "PaymentGateProbe.dll"
    response = args.output / "compile.rsp"
    response.write_text("\n".join(["-nologo", "-target:exe", '-out:"' + str(dll) + '"', *['-r:"' + str(p) + '"' for p in ref.glob("*.dll")], '"' + str(probe) + '"']), encoding="utf-8")
    compiled = run(["dotnet", str(roslyn / "csc.dll"), "@" + str(response)], capture_output=True)
    (args.output / "compile.log").write_text(compiled.stdout + compiled.stderr, encoding="utf-8")
    (args.output / "PaymentGateProbe.runtimeconfig.json").write_text(json.dumps({"runtimeOptions": {"tfm": "net8.0", "framework": {"name": "Microsoft.NETCore.App", "version": "8.0.0"}}}), encoding="utf-8")
    executed = run(["dotnet", str(dll), str(gift_path), str(coupon_path), str(roslyn)], capture_output=True)
    (args.output / "run.log").write_text(executed.stdout + executed.stderr, encoding="utf-8")
    print(executed.stdout)
    print("CONTRACT_PASS Prepare new/retry, default strict Buy, activity/coupon/business guards")
    if args.baseline:
        old = run(["git", "-C", str(args.root), "show", args.baseline + ":server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs"], capture_output=True).stdout
        old_method = method(old, "public ErrorCode CheckCanBuyGift(")
        old_tail = old_method[old_method.rindex("            if (cfg.UseGem)"):]
        old_tail = old_tail[:old_tail.rindex("}")]
        legacy = args.output / "LegacyPaymentGateProbe.cs"
        assert source.count(tail) == 1
        legacy.write_text(source.replace(tail, old_tail), encoding="utf-8")
        legacy_rsp = args.output / "legacy_compile.rsp"
        legacy_rsp.write_text(response.read_text(encoding="utf-8").replace("PaymentGateProbe.dll", "LegacyPaymentGateProbe.dll").replace("PaymentGateProbe.cs", "LegacyPaymentGateProbe.cs"), encoding="utf-8")
        run(["dotnet", str(roslyn / "csc.dll"), "@" + str(legacy_rsp)], capture_output=True)
        (args.output / "LegacyPaymentGateProbe.runtimeconfig.json").write_bytes((args.output / "PaymentGateProbe.runtimeconfig.json").read_bytes())
        failed = subprocess.run(["dotnet", str(args.output / "LegacyPaymentGateProbe.dll")], capture_output=True, text=True, encoding="utf-8", errors="replace")
        (args.output / "legacy_expected_failure.log").write_text(failed.stdout + failed.stderr, encoding="utf-8")
        assert failed.returncode != 0 and "gold shortage permits Prepare: expected 0, got 1010019" in failed.stderr, "old production payment tail must reproduce the actual shortage error"
        print("LEGACY_REPRO_CONFIRMED old production tail returns 1010019 for Prepare")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

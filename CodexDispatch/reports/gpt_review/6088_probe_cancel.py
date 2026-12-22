import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent
parser = argparse.ArgumentParser()
parser.add_argument('--web-source', type=Path, default=root / '6088_source/client/Assets/Scripts/Entity/Player/Gift/GiftMeta.WebPay.cs')
parser.add_argument('--policy-source', type=Path, default=root / '6088_context/client/Assets/Scripts/CSSharedHotfix/Common/Utils/GiftCouponPackHotfixPolicy.cs')
parser.add_argument('--head', default='b39479945ec5d01f6a980260688377832074dae6')
parser.add_argument('--output', type=Path, default=root / '6088_cancel_probe')
args = parser.parse_args()
spec = importlib.util.spec_from_file_location('fixture_runner', root / '6088_source/qa/ClientCouponPayment/run.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
web_path = args.web_source
actual_method = runner.full_method(web_path.read_text(encoding='utf-8-sig'), 'TryShowTokenPayWebSelect')
out = args.output
out.mkdir(exist_ok=True)
program = '''
using System;
enum ErrorCode { PayFailed = 2 }
static class ErrCode { public const ErrorCode ErrCodePayFailed = ErrorCode.PayFailed; }
class CPackCfg { public string Name = "pack"; }
class CWebPriceCfg { public string WebKey = "web"; }
class BuyGiftExtraInfo { public string purchaseToken = "prepared-server-token"; }
class PayMeta { public bool IsTokenWebPayOpen() => true; }
static class SDKPayV3Proxy { public static class Provider { public const string AGGREGATE = "aggregate"; } }
static class LocalizationMgr { public static string Get(string key) => key; }
static class UIHelper { public static string GetGiftFormattedPriceByPrice(bool a, int b, string price) => price; }
class UITokenPayWebSelect { }
class UITokenPayWebSelectData { public string PackName, PackPrice; public Action<bool> OnConfirm; public Action OnCancel; }
static class WndMgr { public static UITokenPayWebSelectData Shown; public static void Show<T>(UITokenPayWebSelectData data) { Shown = data; } }
class GiftMeta {
    public int Payments, CancelRequests, RemovedCounts, FailureCallbacks;
    T GetMeta<T>() where T : new() => new T();
    static CWebPriceCfg FindWebPriceByPackPrice(string id) => new CWebPriceCfg();
    void RemoveClientCount(long id) { RemovedCounts++; }
    void CancelGiftCoupon(BuyGiftExtraInfo extra, string proof) { CancelRequests++; }
    void DoPlatformPay(long id, int cfg, string price, BuyGiftExtraInfo extra, Action<ErrorCode,string> cb,
        string provider = null, string webKey = null, string name = null, string desc = null, string autoPay = null) { Payments++; }
__REAL_METHOD__
    public static void Main() {
        var gift = new GiftMeta();
        var shown = gift.TryShowTokenPayWebSelect(1001, 3740001, "price.199", new CPackCfg(), new BuyGiftExtraInfo(),
            (error, message) => { if (error == ErrorCode.PayFailed) gift.FailureCallbacks++; });
        if (!shown || WndMgr.Shown == null) throw new Exception("payment selection not shown");
        WndMgr.Shown.OnCancel();
        if (gift.Payments != 0 || gift.FailureCallbacks != 1 || gift.CancelRequests != 0 || gift.RemovedCounts != 1)
            throw new Exception("cancel-path observation changed");
        Console.WriteLine("OBSERVED actual selector OnCancel: payments=0 failure_callbacks=1 cancel_requests=0 removed_client_counts=1");
        if (!GameCommon.GiftCouponPackHotfixPolicy.CanAcceptCancelProof("client_aborted_before_pay", 1000, 21000)
            || GameCommon.GiftCouponPackHotfixPolicy.CanAcceptCancelProof("client_aborted_before_pay", 1000, 21001))
            throw new Exception("upstream 20-second cancellation boundary changed");
        Console.WriteLine("PASS actual upstream pre-pay cancellation policy: 20000ms accepted, 20001ms rejected");
    }
}
'''.replace('__REAL_METHOD__', actual_method)
program_path = out / 'CancelSelectorProbe.cs'
program_path.write_text(program, encoding='utf-8')
manifest = json.loads((root / '6088_client_checks/manifest.json').read_text(encoding='utf-8'))
policy = args.policy_source
refs = sorted((Path(manifest['reference_pack']) / 'ref/net8.0').glob('*.dll'))
rsp = ['-nologo', '-target:exe', f'-out:"{out / "CancelSelectorProbe.dll"}"']
rsp += [f'-r:"{ref}"' for ref in refs]
rsp += [f'"{program_path}"', f'"{policy}"']
(out / 'compile.rsp').write_text('\n'.join(rsp), encoding='utf-8')
def run(command, name):
    result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace')
    (out / name).write_text(result.stdout + result.stderr, encoding='utf-8')
    print(result.stdout + result.stderr)
    result.check_returncode()
run(['dotnet', manifest['compiler'], '@' + str(out / 'compile.rsp')], 'compile.log')
(out / 'CancelSelectorProbe.runtimeconfig.json').write_bytes((root / '6088_client_checks/ClientCouponPayment.runtimeconfig.json').read_bytes())
run(['dotnet', str(out / 'CancelSelectorProbe.dll')], 'run.log')
(out / 'evidence.json').write_text(json.dumps({'head': args.head, 'source_path': str(web_path), 'source_sha256': hashlib.sha256(web_path.read_bytes()).hexdigest(), 'real_method': 'TryShowTokenPayWebSelect', 'compiled': True, 'observed_no_cancel_request': True, 'policy_20s_boundary_passed': True, 'scope': 'actual method and policy with boundary stubs; no Unity, server or payment SDK'}, ensure_ascii=False, indent=2), encoding='utf-8')

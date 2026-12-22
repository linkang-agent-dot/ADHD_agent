"""Read-only MR snapshot plus isolated regression; never changes the live checkout."""
import hashlib
import json
import shutil
import subprocess
import sys
import winreg
from pathlib import Path
import requests

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
REPO = Path(r"C:\x3-project")
with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
    token = winreg.QueryValueEx(key, "GITLAB_TAP4FUN_TOKEN")[0]
session = requests.Session()
session.headers["PRIVATE-TOKEN"] = token
BASE = "https://git.tap4fun.com/api/v4/projects/2859"

def get(path, **params):
    response = session.get(BASE + path, params=params, timeout=30)
    response.raise_for_status()
    return response

def raw(path, ref):
    return get("/repository/files/" + requests.utils.quote(path, safe="") + "/raw", ref=ref).text

mr = get("/merge_requests/6001").json()
master = get("/merge_requests/6000").json()
sha = mr["sha"]
snapshot = ROOT / "snapshot"
snapshot.mkdir(exist_ok=True)
paths = [
    "server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs",
    "server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs",
    "server/Tests/GameServer/GiftCouponPackPrepareGuardStructureTest.cs",
    "server/Tests/BI/CashGiftUnpaidPurchaseGuardStructureTest.cs",
    "server/Tests/BI/BISourceReader.cs",
]
sources = {}
for path in paths:
    sources[path] = raw(path, sha)
    dest = snapshot / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(sources[path], encoding="utf-8", newline="")
(snapshot / "server/ServerCommon").mkdir(exist_ok=True)

def method(source, marker):
    start = source.index(marker)
    brace = source.index("{", start)
    depth = 1
    end = brace + 1
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[start:end]

coupon = sources[paths[0]]
gift = sources[paths[1]]
helper = method(coupon, "private ErrorCode CheckCanPrepareGiftCoupon(")
guard = method(gift, "private static bool IsUnpaidCashPurchase(")
project = snapshot / "Regression"
project.mkdir(exist_ok=True)
for path in paths[2:]:
    shutil.copyfile(snapshot / path, project / Path(path).name)
(project / "Regression.csproj").write_text('''<Project Sdk="Microsoft.NET.Sdk">
 <PropertyGroup><TargetFramework>net8.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><IsTestProject>true</IsTestProject></PropertyGroup>
 <ItemGroup><PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.11.1"/><PackageReference Include="xunit" Version="2.9.3"/><PackageReference Include="xunit.runner.visualstudio" Version="2.8.2"/></ItemGroup>
</Project>''', encoding="utf-8")
code = '''using Xunit;
using ErrorCode = System.Int32;
// Actual MR helper and actual unpaid guard are extracted without rewriting their bodies.
// Eligibility/price/Meta are controlled boundaries; this does not simulate SDK or MongoDB.
static class ErrCode { public const int ErrCodePayFailed = 77; }
static class ErrCodeCommon { public const int ErrCodeSuccess = 0; }
static class ServerSwitch { public static bool IS_PUBLIC_VERSION; }
sealed class BuyGiftExtraInfo {}
sealed class PayMeta { public bool IsGoldBrickMode; }
sealed class Price { public int Dollar; }
static class CPackPrice { public static Price I(string id) => id == "paid" ? new Price { Dollar = 999 } : null; }
sealed class Probe
{
 public PayMeta Pay = new(); public int EligibilityError;
 private T GetMeta<T>() where T:class => Pay as T;
 public int CheckCanBuyGift(long giftID,int cfgID,BuyGiftExtraInfo extraInfo) => EligibilityError != 0 ? EligibilityError : IsUnpaidCashPurchase(Pay,"paid") ? ErrCode.ErrCodePayFailed : 0;
 public int Prepare() => CheckCanPrepareGiftCoupon(1,3740001,new());
 public bool UnpaidGuard(string price) => IsUnpaidCashPurchase(Pay,price);
''' + helper + "\n" + guard + '''
}
public class PrepareBehaviorRegression
{
 [Theory]
 [InlineData(true,false,77,0)]
 [InlineData(true,true,0,0)]
 [InlineData(false,false,0,0)]
 [InlineData(false,true,0,0)]
 public void PublicCashPrepareIsAllowedWithoutChangingPurchaseGuard(bool isPublic,bool gold,int buyError,int prepareError)
 {
  ServerSwitch.IS_PUBLIC_VERSION=isPublic;
  var probe=new Probe { Pay=new PayMeta { IsGoldBrickMode=gold } };
  Assert.Equal(buyError,probe.CheckCanBuyGift(1,3740001,new()));
  Assert.Equal(prepareError,probe.Prepare());
  Assert.Equal(buyError,probe.CheckCanBuyGift(1,3740001,new()));
 }
 [Theory]
 [InlineData(1,false)][InlineData(2,false)][InlineData(3,false)][InlineData(4,false)]
 [InlineData(1,true)][InlineData(2,true)][InlineData(3,true)][InlineData(4,true)]
 public void EligibilityFailuresRemainRejected(int error,bool gold)
 {
  ServerSwitch.IS_PUBLIC_VERSION=true;
  var probe=new Probe { EligibilityError=error, Pay=new PayMeta { IsGoldBrickMode=gold } };
  Assert.Equal(error,probe.Prepare());
 }
 [Fact] public void GoldModeDoesNotExemptPayFailure()
 {
  var probe=new Probe { EligibilityError=77,Pay=new PayMeta { IsGoldBrickMode=true } };
  Assert.Equal(77,probe.Prepare());
 }
 [Fact] public void FreeOrMissingPriceDoesNotTriggerUnpaidGuard()
 {
  ServerSwitch.IS_PUBLIC_VERSION=true;
  Assert.False(new Probe().UnpaidGuard("free"));
 }
}
'''
(project / "PrepareBehaviorRegression.cs").write_text(code, encoding="utf-8")
metadata = {"mr6001": {k:mr.get(k) for k in ["iid","state","sha","target_branch","merge_commit_sha","web_url"]},
            "mr6000": {k:master.get(k) for k in ["iid","state","sha","target_branch","web_url"]},
            "snapshot_sha256": {p:hashlib.sha256((snapshot/p).read_bytes()).hexdigest() for p in paths},
            "scope":"5 original structure tests plus 14 helper/guard behavior cases; no SDK/Mongo/runtime delivery claim"}
(ROOT / "mr_snapshot.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
result = subprocess.run(["dotnet","test",str(project/"Regression.csproj"),"--logger","trx;LogFileName=regression.trx","--results-directory",str(ROOT/"results"),"--verbosity","minimal"],cwd=snapshot,capture_output=True,text=True,encoding="utf-8",errors="replace")
(ROOT / "regression.log").write_text(result.stdout+result.stderr,encoding="utf-8")
print(result.stdout)
print(result.stderr)
print("EXIT",result.returncode)
raise SystemExit(result.returncode)

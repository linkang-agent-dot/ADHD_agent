"""Compile unchanged method bodies from the owned client sources against isolated payment/UI doubles.
No Unity, network, SDK or player persistence is involved. This proves branching, not rendered UI.
"""
from pathlib import Path
import hashlib,json,re,subprocess

ROOT=Path(r'C:\x3p-wt-bf-week3-mech-20261030')
OUT=Path(__file__).resolve().parent
UI=ROOT/'client/Assets/Scripts/UI/Gift/UIGiftCouponSelect.cs'
META=ROOT/'client/Assets/Scripts/Entity/Player/Gift/GiftMeta.Coupon.cs'

def extract(source, signature):
    start=source.index(signature)
    mask=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"',lambda m:' '*len(m.group()),source)
    brace=mask.index('{',start)
    arrow=mask.find('=>',start,brace)
    if arrow>=0:return source[start:mask.index(';',arrow)+1]
    depth=1; end=brace+1
    while depth:
        if mask[end]=='{':depth+=1
        elif mask[end]=='}':depth-=1
        end+=1
    return source[start:end]

ui=UI.read_text(encoding='utf-8-sig'); meta=META.read_text(encoding='utf-8-sig')
um=['protected override void OnHidden()', 'private bool IsUsable(', 'private void PrepareSelectedCoupon()',
    'private static bool IsAuthorizationCurrent(', 'private void BuyWithoutCoupon()', 'private void ContinuePurchase(',
    'private void BuildPreview()', 'private bool RefreshPreviewIfChanged()', 'private string CapturePreviewFingerprint()',
    'private static List<EndowItemData> FixedItemPreview(', 'private static bool CollectFixedItems(']
mm=['internal bool RequestGiftCouponPrepare(', 'internal void AbandonGiftCouponPrepare(',
    'internal void ContinueGiftCouponPurchase(', 'private void OnPrepareGiftCouponAck(']
generated='using System;using System.Collections.Generic;using System.Linq;\n'
generated+='partial class UIGiftCouponSelect : UIBase {\n'+'\n'.join(extract(ui,s) for s in um)+'\n}\n'
generated+='partial class GiftMeta {\n'+'\n'.join(extract(meta,s) for s in mm)+'\n}\n'
(OUT/'ActualMethods.cs').write_text(generated,encoding='utf-8')
(OUT/'CouponUiSourceTests.csproj').write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net8.0</TargetFramework><OutputType>Exe</OutputType><ImplicitUsings>enable</ImplicitUsings><Nullable>disable</Nullable></PropertyGroup></Project>',encoding='utf-8')
result=subprocess.run(['dotnet','run','--project',str(OUT/'CouponUiSourceTests.csproj'),'-v:quiet'],capture_output=True,text=True,encoding='utf-8',errors='replace')
(OUT/'test.log').write_text(result.stdout+result.stderr,encoding='utf-8')
summary={'exit_code':result.returncode,'method_bodies_unchanged':um+mm,'sources':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [UI,META]},'log':str(OUT/'test.log'),'scope':'isolated actual-method behavior; not Unity/native components/payment acceptance'}
(OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(result.stdout+result.stderr)
raise SystemExit(result.returncode)

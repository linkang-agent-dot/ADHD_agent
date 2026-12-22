"""Check extended double-coupon windows and current release configuration; read only."""
import csv
import datetime as dt
import io
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
REF = "origin/audit-2026-11-18"

def git(*args):
    return subprocess.check_output(["git","-C",r"C:\x3-project",*args]).decode("utf-8-sig")

def table(name):
    raw = git("show",f"{REF}:gdconfig/tsv/{name}.tsv")
    (ROOT/("coupon_extension_"+name+".tsv")).write_text(raw,encoding="utf-8",newline="")
    rows = list(csv.reader(io.StringIO(raw),delimiter="\t"))
    return {r[0]:dict(zip(rows[5],r)) for r in rows[6:] if r and r[0].isdigit()}

def ms(text):
    return int(dt.datetime.fromisoformat(text+"+00:00").timestamp()*1000)

ao = table("ActvOnline__ActvOnline")
packs = table("Pack__Pack")
coupons = table("ActvGiftCouponPack__ActvGiftCouponPack")
double = {r["ID"] for r in coupons.values() if r["ActivityID"]=="103741"}
original = {coupons[c]["OriginalPackID"] for c in double}
discount = {r["ID"] for r in packs.values() if r.get("Allowance", "").strip() not in ("","0")}
assert len(double)==19
assert all(coupons[c]["CouponItemID"]=="3740000" for c in double)
assert not double & discount
assert all(packs[c].get("Allowance", "").strip() in ("","0") for c in double)
assert all(ao[c]["ItemRecycle"]=="3740000,2100" for c in ("103740","103741"))
assert all("3740000" not in ao[c]["ItemRecycle"] for c in ("103745","103746"))
double_start, double_end = ms("2026-11-21T00:00:00"), ms("2026-12-01T23:59:59")
periods = [("103745","2026-11-26T00:00:00","2026-11-28T23:59:59"),
           ("103746","2026-12-02T00:00:00","2026-12-04T23:59:59")]
windows=[]
for cfg,start,end in periods:
    overlap = max(0,min(double_end,ms(end))-max(double_start,ms(start))+1000)
    windows.append({"discount_ao":cfg,"start_utc":start,"end_utc":end,"overlap_seconds":overlap//1000,
                    "item_recycle":ao[cfg]["ItemRecycle"]})
assert windows[0]["overlap_seconds"]==3*86400
assert windows[1]["overlap_seconds"]==0
assert ms(periods[1][1])-double_end==1000
source = git("show",REF+":server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs")
assert "IsCouponPackOnlyPrice(extra, priceID)" in source and "SequenceEqual(ProtoUtility.MsgToBytes(new BuyGiftExtraInfo { realPackPrice = priceID }))" in source
(ROOT/"coupon_extension_server_guard.txt").write_text("\n".join(f"{i}: {line}" for i,line in enumerate(source.splitlines(),1) if 276<=i<=290),encoding="utf-8")
result={"checked_utc":dt.datetime.now(dt.UTC).isoformat(),"release_ref":REF,"release_sha":git("rev-parse",REF).strip(),
        "duration_days":11,"double_start_ms":double_start,"double_end_ms":double_end,
        "double_end_utc":"2026-12-01 23:59:59","double_end_beijing":"2026-12-02 07:59:59",
        "double_pack_ids":sorted(double,key=int),"discount_pack_count":len(discount),"pack_intersection":sorted(double&discount),
        "original_pack_discount_intersection":sorted(original&discount),"coupon_item":3740000,"recycle_reward":2100,
        "same_window_both_ao":True,"windows":windows,"coupon_price_only_extra_guard":True,
        "conclusion":"一期重叠3天，但SKU/券/回收互不共用；二期首尾相接无重叠。回收随两AO延至12-01结束，原11-28不再回收。静态核查，未提交/未实机。"}
(ROOT/"coupon_extension_checks.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))

"""Verify schedule records across sections, package ownership and rendered artifacts."""
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"gen_christmas_schedule.py"
HTML=ROOT/"圣诞排期总览_20261119.html"
OUT=ROOT/"v0.9_验收_20261119"
OUT.mkdir(exist_ok=True)
tree=ast.parse(SOURCE.read_text(encoding="utf-8-sig"))
wanted={"VER","OUT_DATE","SECTIONS","OWNERS","TICKETS","CHANGES"}
data={node.targets[0].id:ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign)
      and isinstance(node.targets[0],ast.Name) and node.targets[0].id in wanted}
assert data["VER"].startswith("v0.9") and len(data["CHANGES"])==3
sections={name:rows for name,rows in data["SECTIONS"]}
first=next(rows for name,rows in sections.items() if name.startswith("阶段1"))
second=next(rows for name,rows in sections.items() if name.startswith("阶段2"))
third=next(rows for name,rows in sections.items() if name.startswith("阶段3"))
full=sections["贯穿 / 短窗"]
cup=next(row for row in first if row[0].startswith("猜酒杯"))
assert cup[4:6]==(0,7) and "力总" in cup[3] and "优化如果赶不上，先上包装版" in cup[3]
assert not any("猜酒杯" in r[0] or "纪念卡表现优化" in r[0] or "私密皮肤" in r[0] for r in second)
for key in ("纪念卡表现优化","私密皮肤第一个"):
    row=next(row for row in full if key in row[0])
    assert row[4:6]==(0,23) and "12-02" in row[3] and "12-08" in row[3]
assert next(r for r in third if "私密皮肤第二个" in r[0])[4:6]==(18,23)
owners=[r for r in data["OWNERS"] if "猜酒杯" in r[2] or "纪念卡表现优化" in r[2] or "私密皮肤第一个" in r[2]]
assert len(owners)==3 and all(r[3]=="第1包 12-02" and "12-08" in r[4] for r in owners)
assert all("力总" in r[0] if "猜酒杯" in r[2] else "linkang" in r[0] for r in owners)
tickets=[r for r in data["TICKETS"] if "猜酒杯" in r[0] or "纪念卡表现优化" in r[0] or "全程累充" in r[0]]
assert len(tickets)==4 and all("第1包" in r[4] and "12-02" in r[4] for r in tickets)
assert not any("12-21" in str(r) or "第2包" in str(r) for r in owners+tickets)
backups=list(ROOT.glob("圣诞排期总览_20261119_bak_*.html"))
assert backups and any("v0.8" in p.read_text(encoding="utf-8") for p in backups)
isolated=OUT/"isolated"
isolated.mkdir(exist_ok=True)
copy=isolated/HTML.name
shutil.copy2(HTML,copy)
assert copy.read_bytes()==HTML.read_bytes()
results=[]
with sync_playwright() as p:
    opts={"headless":True}
    if not Path(p.chromium.executable_path).is_file():
        candidates=[Path(os.environ.get(k,"C:/Program Files"))/"Microsoft/Edge/Application/msedge.exe" for k in ("ProgramFiles(x86)","ProgramFiles")]
        opts["executable_path"]=str(next(f for f in candidates if f.is_file()))
    browser=p.chromium.launch(**opts)
    for label,target in (("final",HTML),("isolated",copy)):
        page=browser.new_page(viewport={"width":1800,"height":1100},device_scale_factor=1)
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.goto(target.as_uri(),wait_until="load")
        page.evaluate("document.fonts.ready")
        content=page.locator("body").inner_text()
        assert "本次改动 · v0.9" in content and all(change in content for change in data["CHANGES"])
        assert "圣诞包装版放 2b" not in content and "第2包 12-09；👤我（linkang）；海妖纪念卡" not in content
        assert page.locator("table").count()==3
        assert page.locator(".gaps").first.locator("li").count()==3
        assert not errors
        assert page.locator("script[src],link[href],iframe").count()==0
        assert page.locator("img:not([src^='data:image/'])").count()==0
        page.screenshot(path=str(OUT/f"{label}_top.png"))
        page.screenshot(path=str(OUT/f"{label}_full.png"),full_page=True)
        page.locator("table").nth(1).screenshot(path=str(OUT/f"{label}_owners.png"))
        results.append({"path":str(target),"page_errors":errors,"tables":3})
        page.close()
    browser.close()
result={"passed":True,"version":data["VER"],"changes":data["CHANGES"],"owners":owners,"tickets":tickets,
        "stage2":list(sections)[1],"render":results,"source_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "html_sha256":hashlib.sha256(HTML.read_bytes()).hexdigest(),"backups":[str(p) for p in backups]}
(OUT/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))

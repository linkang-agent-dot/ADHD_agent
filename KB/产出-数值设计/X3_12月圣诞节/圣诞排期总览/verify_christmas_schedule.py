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
OUT=ROOT/"v1.0_验收_20261119"
OUT.mkdir(exist_ok=True)
tree=ast.parse(SOURCE.read_text(encoding="utf-8-sig"))
wanted={"VER","OUT_DATE","SECTIONS","OWNERS","TICKETS","CHANGES","DAYS","ASK"}
data={node.targets[0].id:ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign)
      and isinstance(node.targets[0],ast.Name) and node.targets[0].id in wanted}
assert data["VER"].startswith("v1.0") and len(data["CHANGES"])==4 and data["DAYS"]==31
sections={name:rows for name,rows in data["SECTIONS"]}
first=next(rows for name,rows in sections.items() if name.startswith("阶段1"))
second=next(rows for name,rows in sections.items() if name.startswith("阶段2"))
third=next(rows for name,rows in sections.items() if name.startswith("阶段3"))
w4=next(rows for name,rows in sections.items() if name.startswith("W4"))
rotation=next(rows for name,rows in sections.items() if name.startswith("大富翁轮换"))
assert [r[4:6] for r in rotation]==[(2,6),(7,11),(12,16),(17,23)]
assert [r[0] for r in rotation]==["大富翁 · P1 + 通行证 + 集卡册","异族·一期（B 原版完整玩法）","大富翁 · P3 + 通行证 + 集卡册","异族·二期（换配置 + 换包装）"]
assert all(sum(r[4]<=day<=r[5] for r in rotation)==1 for day in range(2,24))
assert "第2包12-09" in rotation[1][3] and "第3包12-23" in rotation[3][3]
assert len(w4)==1 and w4[0][4:6]==(24,30) and "张力" in w4[0][3] and "待定" in w4[0][1]
assert not any("贬值转盘" in r[0] for r in third)
assert not any("异族" in r[0] for r in second)
phase2=next(r for r in data["OWNERS"] if r[2]=="异族二期配置 + 包装")
assert phase2[0]=="林康" and phase2[1]=="开发 / 美术" and phase2[3]=="第3包 12-23" and phase2[4]=="12-25~12-31"
assert "不是纯复用" in phase2[5]
phase2ticket=next(r for r in data["TICKETS"] if "异族二期配置 + 包装" in r[0])
assert "林康" in phase2ticket[1] and "第3包12-23" in phase2ticket[4]
assert all("第 2/3 期" not in ask and "3 个抽奖" not in ask for ask in data["ASK"])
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
assert backups and any("v0.9" in p.read_text(encoding="utf-8") for p in backups)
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
        assert "本次改动 · v1.0" in content and all(change in content for change in data["CHANGES"])
        assert "圣诞包装版放 2b" not in content and "第2包 12-09；👤我（linkang）；海妖纪念卡" not in content
        assert page.locator("table").count()==3
        assert page.locator(".gaps").first.locator("li").count()==4
        assert page.locator(".gantt th.d").count()==31
        assert page.locator(".gantt th.d").last.inner_text()=="D30\n1-7"
        for record in rotation+w4:
            row=page.locator(".gantt tbody tr").filter(has=page.get_by_text(record[0],exact=True))
            indexes=row.locator("td.c").evaluate_all("els=>els.flatMap((e,i)=>e.querySelector('.bar')?[i]:[])")
            assert indexes==list(range(record[4],record[5]+1)),(record[0],indexes)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors
        assert page.locator("script[src],link[href],iframe").count()==0
        assert page.locator("img:not([src^='data:image/'])").count()==0
        page.screenshot(path=str(OUT/f"{label}_top.png"))
        page.screenshot(path=str(OUT/f"{label}_full.png"),full_page=True)
        page.locator("table").nth(1).screenshot(path=str(OUT/f"{label}_owners.png"))
        page.locator("table").nth(2).screenshot(path=str(OUT/f"{label}_tickets.png"))
        wrap=page.locator(".wrap").first
        wrap.evaluate("el=>el.scrollLeft=el.scrollWidth")
        phase2row=page.locator(".gantt tbody tr").filter(has=page.get_by_text("异族·二期（换配置 + 换包装）",exact=True))
        phase2row.evaluate("el=>el.scrollIntoView({block:'center',inline:'nearest'})")
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        page.screenshot(path=str(OUT/f"{label}_rotation.png"))
        w4row=page.locator(".gantt tbody tr").filter(has=page.get_by_text("🆕贬值转盘（P2 搬）",exact=True))
        w4row.evaluate("el=>el.scrollIntoView({block:'center',inline:'nearest'})")
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        page.screenshot(path=str(OUT/f"{label}_w4.png"))
        assert page.locator(".gantt th.d").last.bounding_box()['x']<1800
        results.append({"path":str(target),"page_errors":errors,"tables":3})
        page.close()
    browser.close()
result={"passed":True,"version":data["VER"],"changes":data["CHANGES"],"owners":owners+[phase2],"tickets":tickets+[phase2ticket],
        "stage2":list(sections)[1],"render":results,"source_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "html_sha256":hashlib.sha256(HTML.read_bytes()).hexdigest(),"backups":[str(p) for p in backups]}
(OUT/"validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))

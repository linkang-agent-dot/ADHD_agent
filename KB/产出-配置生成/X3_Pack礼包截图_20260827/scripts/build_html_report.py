from __future__ import annotations

import base64
import json
from pathlib import Path


ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
MANIFEST_PATH = ROOT / "data" / "pack_master_manifest.json"
PROGRESS_PATH = ROOT / "data" / "capture_progress.json"
OUTPUT_PATH = ROOT / "X3_Master_Pack礼包截图总览_20260827_FINAL.html"


def data_uri(path: Path) -> str:
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/webp;base64,{encoded}"


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    progress = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    captures = progress.get("captures", {})
    image_count = 0
    success_count = 0
    failed_count = 0

    groups = []
    for group_index, group in enumerate(manifest["groups"], start=1):
        variants = []
        for variant in group["variants"]:
            pack_id = int(variant["representative_id"])
            capture = captures.get(str(pack_id), {})
            status = capture.get("status", "missing")
            image = ""
            if status == "success" and capture.get("image"):
                image_path = Path(capture["image"])
                if image_path.exists():
                    image = data_uri(image_path)
                    image_count += 1
                    success_count += 1
                else:
                    status = "missing"
            if status == "failed":
                failed_count += 1
            variants.append(
                {
                    "variant_index": variant["variant_index"],
                    "representative_id": pack_id,
                    "pack_ids": variant["pack_ids"],
                    "prices": variant["prices"],
                    "status": status,
                    "error": capture.get("error", ""),
                    "image": image,
                    "bytes": capture.get("bytes", 0),
                    "sha256": capture.get("sha256", ""),
                }
            )
        groups.append(
            {
                "group_index": group_index,
                "group_key": group["group_key"],
                "pack_type": group["pack_type"],
                "ui_type": group["ui_type"],
                "name": group["name"],
                "family_name": group["family_name"],
                "tier_count": group["tier_count"],
                "pack_ids": group["pack_ids"],
                "prices": group["prices"],
                "visual_variant_count": group["visual_variant_count"],
                "variants": variants,
            }
        )

    payload = {
        "meta": {
            "title": "X3 Master Pack 礼包截图总览",
            "source": manifest["source"],
            "master_sha": manifest["master_sha"],
            "master_commit": manifest["master_commit"],
            "grouping_rule": manifest["grouping_rule"],
            "active_pack_count": manifest["active_pack_count"],
            "group_count": manifest["group_count"],
            "visual_variant_count": sum(group["visual_variant_count"] for group in manifest["groups"]),
            "embedded_image_count": image_count,
            "success_count": success_count,
            "failed_count": failed_count,
            "capture_status": progress.get("status", "unknown"),
        },
        "groups": groups,
    }
    data_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    html = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 Master Pack 礼包截图总览</title>
<style>
:root{{--ink:#17202a;--paper:#f4efe4;--panel:#fffaf0;--line:#c9bda5;--gold:#9b6d23;--deep:#20303d;--muted:#6d665b;--danger:#a64235;--ok:#287050}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 "Microsoft YaHei","Noto Sans SC",sans-serif}}
button,input,select{{font:inherit}}
.masthead{{background:var(--deep);color:#f8f2e7;border-bottom:6px solid var(--gold);padding:28px clamp(20px,5vw,72px) 24px}}
.eyebrow{{margin:0 0 8px;color:#e2c17d;font-size:14px;letter-spacing:.18em;text-transform:uppercase}}
h1{{margin:0;font:700 clamp(28px,4vw,48px)/1.16 Georgia,"Microsoft YaHei",serif}}
.lede{{max-width:920px;margin:12px 0 0;color:#d9d4ca;font-size:16px}}
.stats{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;margin:22px 0 0;background:#58636b;border:1px solid #58636b}}
.stat{{background:#263844;padding:14px 16px}}
.stat strong{{display:block;color:#fff;font:700 26px/1.1 Georgia,serif}}
.stat span{{color:#cbd2d6;font-size:14px}}
main{{width:min(1500px,calc(100% - 32px));margin:0 auto 56px}}
.toolbar{{position:sticky;top:0;z-index:10;display:grid;grid-template-columns:minmax(260px,2fr) repeat(2,minmax(150px,1fr)) auto;gap:10px;padding:16px 0;background:var(--paper);border-bottom:1px solid var(--line)}}
.toolbar input,.toolbar select{{width:100%;border:1px solid var(--line);background:#fff;padding:11px 12px;color:var(--ink)}}
.toolbar label{{display:flex;align-items:center;gap:8px;white-space:nowrap;padding:0 8px}}
.resultbar{{display:flex;justify-content:space-between;gap:16px;align-items:center;padding:14px 0;color:var(--muted)}}
.catalog{{display:grid;gap:14px}}
.group-card{{background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--gold);box-shadow:0 3px 0 rgba(23,32,42,.07)}}
.group-head{{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:center;padding:16px 18px}}
.type-badge{{min-width:62px;text-align:center;background:var(--deep);color:#fff;padding:8px 10px;font-weight:700}}
.group-title h2{{margin:0;font-size:20px;line-height:1.25}}
.group-title p{{margin:4px 0 0;color:var(--muted);font-size:14px}}
.countbox{{text-align:right;color:var(--muted);font-size:14px}}
.countbox strong{{display:block;color:var(--ink);font-size:18px}}
.group-card>details{{border-top:1px solid var(--line)}}
.group-card>details>summary{{cursor:pointer;padding:12px 18px;font-weight:700;color:var(--gold);list-style:none}}
.group-card>details>summary::before{{content:"＋";display:inline-block;width:24px}}
.group-card>details[open]>summary::before{{content:"－"}}
.variant-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;padding:4px 18px 18px}}
figure{{margin:0;background:#ebe2d2;border:1px solid #c8b99d}}
figure img{{display:block;width:100%;aspect-ratio:9/16;object-fit:contain;background:#17202a}}
figcaption{{padding:10px 12px;font-size:14px}}
.variant-id{{font-weight:700;font-size:16px}}
.status{{float:right;padding:2px 7px;color:#fff;background:var(--ok);font-size:12px}}
.status.failed,.status.missing{{background:var(--danger)}}
.id-list{{margin-top:8px;border-top:1px dashed #b8a98f;padding-top:8px}}
.id-list summary{{cursor:pointer;color:var(--muted)}}
.chips{{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px;max-height:150px;overflow:auto}}
.chip{{background:#fff7e8;border:1px solid #d4c4a7;padding:2px 6px;font:12px/1.4 Consolas,monospace}}
.error{{color:var(--danger);word-break:break-word}}
.pagination{{display:flex;justify-content:center;align-items:center;gap:10px;margin:24px 0}}
.pagination button{{border:1px solid var(--deep);background:var(--deep);color:#fff;padding:9px 16px;cursor:pointer}}
.pagination button:disabled{{opacity:.35;cursor:not-allowed}}
.empty{{padding:48px;text-align:center;border:1px dashed var(--line);color:var(--muted)}}
.footnote{{margin:28px 0;color:var(--muted);font-size:14px}}
@media(max-width:820px){{.stats{{grid-template-columns:repeat(2,1fr)}}.toolbar{{grid-template-columns:1fr 1fr}}.toolbar input{{grid-column:1/-1}}.group-head{{grid-template-columns:auto 1fr}}.countbox{{grid-column:1/-1;text-align:left}}}}
@media(max-width:520px){{main{{width:min(100% - 20px,1500px)}}.toolbar{{grid-template-columns:1fr}}.toolbar input{{grid-column:auto}}.stats{{grid-template-columns:1fr 1fr}}}}
</style>
</head>
<body>
<header class="masthead">
  <p class="eyebrow">X3 · Config Archive · Master</p>
  <h1>X3 Master Pack 礼包截图总览</h1>
  <p class="lede" id="scope"></p>
  <section class="stats" aria-label="覆盖统计">
    <div class="stat"><strong id="packCount">—</strong><span>启用 Pack ID</span></div>
    <div class="stat"><strong id="groupCount">—</strong><span>合并礼包族</span></div>
    <div class="stat"><strong id="variantCount">—</strong><span>美术变体截图</span></div>
    <div class="stat"><strong id="captureCount">—</strong><span>已内嵌图片</span></div>
  </section>
</header>
<main>
  <section class="toolbar" aria-label="筛选工具">
    <input id="search" type="search" placeholder="搜索礼包名 / Pack ID / 组键">
    <select id="packType"><option value="">全部 PackType</option></select>
    <select id="captureStatus"><option value="">全部截图状态</option><option value="success">仅成功</option><option value="issue">仅失败/缺失</option></select>
    <label><input id="multiOnly" type="checkbox"> 仅多档礼包</label>
  </section>
  <div class="resultbar"><span id="resultText"></span><span id="pageText"></span></div>
  <section id="catalog" class="catalog"></section>
  <nav class="pagination" aria-label="分页"><button id="prev">上一页</button><span id="pager"></span><button id="next">下一页</button></nav>
  <p class="footnote" id="footnote"></p>
</main>
<script id="catalog-data" type="application/json">{data_json}</script>
<script>
const DATA=JSON.parse(document.getElementById('catalog-data').textContent);
const state={{page:1,perPage:40,search:'',packType:'',captureStatus:'',multiOnly:false}};
const $=id=>document.getElementById(id);
const esc=v=>String(v??'');
function setMeta(){{
  const m=DATA.meta;
  $('packCount').textContent=m.active_pack_count.toLocaleString();$('groupCount').textContent=m.group_count.toLocaleString();
  $('variantCount').textContent=m.visual_variant_count.toLocaleString();$('captureCount').textContent=m.embedded_image_count.toLocaleString();
  $('scope').textContent=`真源 ${{m.source}} · ${{m.master_sha.slice(0,12)}}；${{m.grouping_rule}}。`;
  $('footnote').textContent=`Master 提交：${{m.master_commit}}。报告为单文件，全部礼包截图均以 base64 内嵌；截图失败 ${{m.failed_count}} 张。`;
  [...new Set(DATA.groups.map(g=>g.pack_type))].sort((a,b)=>a-b).forEach(type=>{{const o=document.createElement('option');o.value=type;o.textContent=`PackType ${{type}}`; $('packType').append(o);}});
}}
function filtered(){{
  const q=state.search.trim().toLowerCase();
  return DATA.groups.filter(g=>{{
    if(state.packType&&String(g.pack_type)!==state.packType)return false;
    if(state.multiOnly&&g.tier_count<=1)return false;
    if(state.captureStatus){{const ok=g.variants.every(v=>v.status==='success');if(state.captureStatus==='success'&&!ok)return false;if(state.captureStatus==='issue'&&ok)return false;}}
    if(q){{const hay=`${{g.family_name}} ${{g.name}} ${{g.group_key}} ${{g.pack_ids.join(' ')}}`.toLowerCase();if(!hay.includes(q))return false;}}
    return true;
  }});
}}
function chipList(ids){{const wrap=document.createElement('div');wrap.className='chips';ids.forEach(id=>{{const s=document.createElement('span');s.className='chip';s.textContent=id;wrap.append(s);}});return wrap;}}
function variantFigure(v){{
  const fig=document.createElement('figure');
  if(v.image){{const img=document.createElement('img');img.alt=`Pack ${{v.representative_id}} 实机截图`;img.loading='lazy';img.dataset.src=v.image;fig.append(img);}}
  else{{const box=document.createElement('div');box.className='empty';box.textContent='无可用截图';fig.append(box);}}
  const cap=document.createElement('figcaption');
  const line=document.createElement('div');line.className='variant-id';line.textContent=`代表 Pack ${{v.representative_id}}`;
  const status=document.createElement('span');status.className=`status ${{v.status}}`;status.textContent=v.status;line.append(status);cap.append(line);
  const note=document.createElement('div');note.textContent=`此视觉变体覆盖 ${{v.pack_ids.length}} 个档位`;cap.append(note);
  if(v.error){{const err=document.createElement('div');err.className='error';err.textContent=v.error;cap.append(err);}}
  const ids=document.createElement('details');ids.className='id-list';const sum=document.createElement('summary');sum.textContent=`展开 Pack IDs（${{v.pack_ids.length}}）`;ids.append(sum,chipList(v.pack_ids));cap.append(ids);fig.append(cap);return fig;
}}
function groupCard(g){{
  const card=document.createElement('article');card.className='group-card';
  const head=document.createElement('div');head.className='group-head';
  const badge=document.createElement('div');badge.className='type-badge';badge.textContent=`PT ${{g.pack_type}}`;
  const title=document.createElement('div');title.className='group-title';const h=document.createElement('h2');h.textContent=g.family_name;const p=document.createElement('p');p.textContent=`UIType ${{g.ui_type}} · 组键 ${{g.group_key}}`;title.append(h,p);
  const count=document.createElement('div');count.className='countbox';count.innerHTML=`<strong>${{g.tier_count}} 档</strong>${{g.visual_variant_count}} 个视觉变体`;head.append(badge,title,count);
  const details=document.createElement('details');const summary=document.createElement('summary');summary.textContent=`查看 ${{g.visual_variant_count}} 张代表截图与全部 Pack ID`;const grid=document.createElement('div');grid.className='variant-grid';g.variants.forEach(v=>grid.append(variantFigure(v)));details.append(summary,grid);card.append(head,details);return card;
}}
function hydrateImages(){{const io=new IntersectionObserver(entries=>entries.forEach(e=>{{if(e.isIntersecting){{const img=e.target;img.src=img.dataset.src;delete img.dataset.src;io.unobserve(img);}}}}),{{rootMargin:'600px'}});document.querySelectorAll('img[data-src]').forEach(img=>io.observe(img));}}
function render(){{
  const groups=filtered();const pages=Math.max(1,Math.ceil(groups.length/state.perPage));state.page=Math.min(state.page,pages);const start=(state.page-1)*state.perPage;const shown=groups.slice(start,start+state.perPage);
  const catalog=$('catalog');catalog.replaceChildren();shown.forEach(g=>catalog.append(groupCard(g)));if(!shown.length){{const e=document.createElement('div');e.className='empty';e.textContent='没有匹配的礼包组';catalog.append(e);}}
  $('resultText').textContent=`匹配 ${{groups.length}} / ${{DATA.groups.length}} 个礼包族`;$('pageText').textContent=`本页 ${{shown.length}} 组`;$('pager').textContent=`第 ${{state.page}} / ${{pages}} 页`;
  $('prev').disabled=state.page<=1;$('next').disabled=state.page>=pages;hydrateImages();
}}
$('search').addEventListener('input',e=>{{state.search=e.target.value;state.page=1;render();}});$('packType').addEventListener('change',e=>{{state.packType=e.target.value;state.page=1;render();}});$('captureStatus').addEventListener('change',e=>{{state.captureStatus=e.target.value;state.page=1;render();}});$('multiOnly').addEventListener('change',e=>{{state.multiOnly=e.target.checked;state.page=1;render();}});$('prev').addEventListener('click',()=>{{state.page--;render();scrollTo(0,0);}});$('next').addEventListener('click',()=>{{state.page++;render();scrollTo(0,0);}});
setMeta();render();window.__PACK_CATALOG__={{meta:DATA.meta,groupCount:DATA.groups.length}};
</script>
</body>
</html>'''
    OUTPUT_PATH.write_text(html, encoding="utf-8")
    print(json.dumps({
        "output": str(OUTPUT_PATH),
        "bytes": OUTPUT_PATH.stat().st_size,
        "groups": len(groups),
        "images": image_count,
        "success": success_count,
        "failed": failed_count,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

"""Exercise only the approved LA/LW/LZ delta, without modifying production.

Stream local HTML scripts; never compare an online response body with the large
local page. Online comparison uses exact current metadata and decoded image SHA.
No GUI ledger is read or written. Screenshots are produced only after UI checks.
"""
import argparse
import base64
import hashlib
import json
import re
import traceback
from pathlib import Path
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready

ROOT = Path(r"C:\ADHD_agent\KB\竞品节日限定知识库")
ART = ROOT / "美术资产"
CACHE = Path(r"D:\gamelab_cache\skin_catalog_8games_20261117")
TARGET = CACHE / "demo" / "index.html"
OVERLAY = CACHE / "native_appearance_overlays.json"
INDEX = ART / "八款游戏皮肤索引.json"
LA = ART / "交付暂存" / "A主城_20261119"
LZ = ART / "交付暂存" / "LastZ_20261119"
PROTECTED = {"last_asylum-skin-" + x for x in ["1002", "1005", "1013", "1017"]}
URL = "https://demo.tap4fun.com/gamelab-skin-library_c201/"


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def script_blocks(path, wanted):
    """Skip unneeded embedded tags without retaining the whole large HTML."""
    buffer = b""
    active = None
    pieces = []
    with Path(path).open("rb") as stream:
        while True:
            block = stream.read(1024 * 1024)
            buffer += block
            while buffer:
                if active is None:
                    start = buffer.find(b"<script")
                    if start < 0:
                        buffer = buffer[-8:] if block else b""
                        break
                    buffer = buffer[start:]
                    end = buffer.find(b">")
                    if end < 0:
                        break
                    header, buffer = buffer[:end + 1], buffer[end + 1:]
                    match = re.search(rb'\bid=["\']([^"\']+)', header)
                    active = match.group(1).decode() if match else ""
                    pieces = []
                end = buffer.find(b"</script>")
                if end >= 0:
                    if active in wanted:
                        pieces.append(buffer[:end])
                        yield active, b"".join(pieces)
                    active, pieces = None, []
                    buffer = buffer[end + 9:]
                else:
                    if len(buffer) > 9:
                        if active in wanted:
                            pieces.append(buffer[:-9])
                        buffer = buffer[-9:]
                    break
            if not block:
                break


def projection(row):
    image = row.get("image") or {}
    dynamic = row.get("dynamic_review") or {}
    return {"id": row["id"], "name": row["name"], "game": row["game"], "kind": row["kind"],
            "image": {k: image.get(k) for k in ["ref", "label", "width", "height", "frames"]},
            "source_level": row.get("source_level"), "reference_only": row.get("reference_only"),
            "approved_cover_excerpt": row.get("approved_cover_excerpt"),
            "additional_preview_media": row.get("additional_preview_media", []),
            "static_approved": (row.get("static_preview_review") or {}).get("approved"),
            "has_dynamic": row.get("has_dynamic"), "negative_evidence": row.get("negative_evidence", [])}


PROJECTION_JS = """r=>({id:r.id,name:r.name,game:r.game,kind:r.kind,
image:Object.fromEntries(['ref','label','width','height','frames'].map(k=>[k,r.image?.[k]??null])),
source_level:r.source_level??null,reference_only:r.reference_only??null,
approved_cover_excerpt:r.approved_cover_excerpt??null,additional_preview_media:r.additional_preview_media||[],
static_approved:r.static_preview_review?.approved??null,has_dynamic:r.has_dynamic??null,
negative_evidence:r.negative_evidence||[]})"""


def prepare(evidence_dir):
    overlays = load(OVERLAY)
    index = {r["key"]: r for r in load(INDEX)["records"]}
    la_manifest_path = LA / "manifest_LA封面6秒版.json"
    la_rows = [r for r in load(la_manifest_path)["records"] if r["game"] == "Last Asylum"]
    lz_mapping_path = LZ / "网页接库映射_1843.json"
    lz_rows = load(lz_mapping_path)["records"]
    snow_path = LA / "LastWar雪地主城_原静图" / "manifest.json"
    snow_rows = load(snow_path)["records"]
    assert len(la_rows) == 12 and len(lz_rows) == 11 and len(snow_rows) == 2
    # resource-data is the only large metadata block retained; no full-page copy.
    raw = next(content for ident, content in script_blocks(TARGET, {"resource-data"}))
    payload = load_gallery_payload(TARGET)
    del raw
    rows = {r["id"]: r for r in payload["records"]}
    keys = [r["key"] for r in la_rows + snow_rows] + ["lastz-skin-" + r["id"] for r in lz_rows]
    fingerprints = {str(p): sha(p) for p in [TARGET, INDEX, OVERLAY, ROOT / "scripts" / "build_resource_hub.py", ROOT / "scripts" / "appearance_gallery.html.template", la_manifest_path, lz_mapping_path, snow_path]}
    for path in load(evidence_dir/'inspection.json')['targets']:
        fingerprints[path]=sha(path)
    wanted_refs = set()
    media = []
    for r in la_rows:
        key = r["key"]
        current = rows[key]
        expected_sha = r["media_sha256"]
        assert sha(r["media"]) == expected_sha
        fingerprints[r["media"]] = expected_sha
        extra = next(e for e in current["additional_preview_media"] if e["id"] == "la-client-excerpt-6s-" + r["id"])
        assert extra["ref"] == extra["sha256"] == expected_sha
        assert next(e for e in overlays[key]["additional_preview_media"] if e["id"] == extra["id"])["path"] == r["media"]
        wanted_refs.add(expected_sha)
        media.append({"key": key, "id": extra["id"], "sha256": expected_sha})
        if key in PROTECTED:
            preserved = r["existing_primary_resource_gif"]["path"]
            assert sha(overlays[key]["preview_image"]["path"]) == sha(preserved) == current["image"]["ref"]
            assert not current.get("approved_cover_excerpt")
        else:
            assert current["image"]["ref"] == expected_sha and not current["reference_only"]
            policy = current["approved_cover_excerpt"]
            assert policy["approved"] and policy["wholecycle"] is False and policy["complete_original_cycle_approved"] is False
            assert policy["speed_multiplier"] == 1 and "节选" in current["image"]["label"]
    for r in lz_rows:
        key = "lastz-skin-" + r["id"]
        current = rows[key]
        expected_sha = r["gif_sha256"]
        assert sha(r["detail_gif"]) == expected_sha
        fingerprints[r["detail_gif"]] = expected_sha
        extra = next(e for e in current["additional_preview_media"] if e["id"] == "lz-trail-straight-approx-1843-" + r["id"])
        assert extra["ref"] == extra["sha256"] == expected_sha
        light_path=LZ/'封面轻量_2210/网页接库映射_2210.json'
        light=next((x for x in load(light_path)['records'] if x['key']==key),None) if light_path.is_file() else None
        if light and 'cover_encoding_revision' in (current.get('original_world_proof') or {}):
            assert current['image']['ref']==light['cover_gif_sha256']==sha(overlays[key]['preview_image']['path'])
            assert any(e['sha256']==r['cover_gif_sha256'] and e['id']=='lz-original-body-full-'+r['id'] for e in current['additional_preview_media'])
        else:
            assert current["image"]["ref"] == sha(r["cover_gif"]) == r["cover_gif_sha256"]
            assert sha(overlays[key]["preview_image"]["path"]) == r["cover_gif_sha256"]
        assert "基准直线近似" in extra["label"] and not extra["cover_excerpt"]["native_runtime_equivalent"]
        wanted_refs.add(expected_sha)
        media.append({"key": key, "id": extra["id"], "sha256": expected_sha})
    for r in snow_rows:
        key = r["key"]
        current = rows[key]
        assert sha(r["image"]) == r["image_sha256"] == current["image"]["ref"]
        dynamic=current.get('dynamic_review')
        if not dynamic:
            detail_path=TARGET.parent/current['detail_data_url']
            assert sha(detail_path)==current['detail_data_sha256']
            dynamic=load(detail_path)['dynamic_review']
        assert current["static_preview_review"]["approved"] and dynamic["has_dynamic"] == "否"
        assert dynamic["negative_evidence"]
        fingerprints[r["image"]] = r["image_sha256"]
        wanted_refs.add(r["image_sha256"])
    for key in keys:
        assert key in overlays and key in index
        assert rows[key]["version"] == index[key]["version"]
        wanted_refs.add(rows[key]["image"]["ref"])
    assert payload['media_delivery']['mode']=='external_lazy'
    tags = {payload['image_pool'][ref]['url']:ref for ref in wanted_refs}
    for url,ref in tags.items():
        path=TARGET.parent/url
        assert path.is_relative_to(TARGET.parent) and sha(path)==ref, url
    return {"rows": rows, "keys": keys, "metadata": {k: projection(rows[k]) for k in keys}, "fingerprints": fingerprints,
            "refs": sorted(wanted_refs), "media": media, "embedded_tag_hashes_verified": len(tags),
            "source_index": payload.get("source_index")}


def run_browser(args, prepared, result):
    from playwright.sync_api import sync_playwright, expect
    out = args.output_dir
    prefix = "online-" if args.online else ""
    errors = []
    rows = prepared["rows"]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 1080}, accept_downloads=True)
        context.route("https://demo.tap4fun.com/demo-auth/verify", lambda r: r.fulfill(json={"loggedIn": True}))
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        url = gallery_url(TARGET,args.online,verified=False)
        response = page.goto(url, wait_until="load", timeout=120000)
        if args.online:
            assert response.status == 200
        page.wait_for_function('getComputedStyle(document.documentElement).visibility === "visible"')
        # Use the already parsed lexical data, not a 535MB network response body.
        script = "keys=>Object.fromEntries(data.records.filter(r=>keys.includes(r.id)).map(r=>[r.id,(" + PROJECTION_JS + ")(r)]))"
        page.evaluate("keys=>ensureRecords(keys,true)",prepared["keys"])
        actual = page.evaluate(script, prepared["keys"])
        assert actual == prepared["metadata"], "Online/current exact delta metadata differs from local production payload"
        browser_hashes = page.evaluate("""async refs=>{
          const result={};for(const ref of refs){const value=embeddedImage(ref);
          const bytes=await (await fetch(value)).arrayBuffer();
          result[ref]=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');}
          return result;}""", prepared["refs"])
        assert all(key == value for key, value in browser_hashes.items()) and len(browser_hashes) == len(prepared["refs"])
        result["payload_metadata_matches_current"] = True
        result["browser_embedded_image_hashes"] = browser_hashes

        def open_record(key):
            if page.locator("#detail[open]").count():
                page.keyboard.press("Escape")
            r = rows[key]
            if page.locator("#reset").is_visible():
                page.locator("#reset").click()
            else:
                page.locator("#theme").select_option("")
            page.locator("#game").select_option(r["game"])
            page.locator("#kind").select_option(r["kind"])
            page.locator("#query").fill(r["name"])
            # Identical source images are grouped. Open the actual representative
            # card through its UI button, preserving the source key comparison.
            representative = page.evaluate("key=>(gallery.find(r=>r.aliases?.some(a=>a.id===key))||byId.get(key)).id", key)
            card = page.locator('.card[data-resource="' + representative + '"]')
            expect(card).to_be_visible(timeout=30000)
            card.locator(".media").click()
            expect(page.locator("#detail[open] .large-preview")).to_be_visible()
            page.wait_for_function('document.querySelector("#detail .large-preview").complete && document.querySelector("#detail .large-preview").naturalWidth>0')
            return card

        def download(locator, label, expected_sha):
            with page.expect_download() as event:
                locator.click()
            d = event.value
            actual_sha = sha(d.path())
            assert actual_sha == expected_sha, (label, actual_sha, expected_sha)
            result.setdefault("downloads", []).append({"target": label, "sha256": actual_sha, "passed": True})

        def screenshot(name):
            page.locator("#detail").evaluate("e=>e.scrollTop=0")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), "page horizontal overflow"
            assert page.locator("#detail").evaluate("e=>e.scrollWidth<=e.clientWidth+1"), "dialog horizontal overflow"
            assert page.locator("#detail .large-preview").evaluate("e=>e.complete&&e.naturalWidth>0")
            assert not errors, errors
            file = out / (prefix + name + ".png")
            page.screenshot(path=str(file), full_page=False)
            result["views"].append({"view": name, "screenshot": str(file),
                                    "checks": {"bounds": True, "text": True, "resources": True, "interaction_states": True},
                                    "tested_targets": prepared["fingerprints"]})

        cover_key = "last_asylum-skin-1003"
        card = open_record(cover_key)
        assert "节选，完整周期见详情" in card.locator(".badge").inner_text()
        text = page.locator("[data-cover-excerpt]").inner_text()
        assert "6秒原速" in text and "不计完整原资源周期" in text
        download(page.locator('dialog a', has_text="下载当前原图"), cover_key, rows[cover_key]["image"]["ref"])
        screenshot("delta_cover")
        open_record("last_asylum-skin-1002")
        assert page.locator("[data-cover-excerpt]").count() == 0
        download(page.locator('dialog a', has_text="下载当前原图"), "protected1002", rows["last_asylum-skin-1002"]["image"]["ref"])
        screenshot("delta_protected")
        lz_key = "lastz-skin-50002"
        open_record(lz_key)
        extra = next(x for x in rows[lz_key]["additional_preview_media"] if x["id"] == "lz-trail-straight-approx-1843-50002")
        section = page.locator('[data-additional-media="' + extra["id"] + '"]')
        assert section.locator("img").count() == 0, "must remain lazy until expanded"
        section.locator(":scope > summary").click()
        expect(section.locator(".additional-preview")).to_be_visible()
        page.wait_for_function("id=>{const e=document.querySelector('[data-additional-media=\"'+id+'\"] img');return e&&e.complete&&e.naturalWidth>0}", arg=extra["id"])
        assert "基准直线近似" in section.inner_text()
        download(page.locator('[data-additional-download="' + extra["id"] + '"]'), lz_key, extra["sha256"])
        # Keep the expanded, decoded actual detail in the screenshot viewport.
        section.scroll_into_view_if_needed()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert page.locator("#detail").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        assert section.locator(".additional-preview").evaluate("e=>e.complete&&e.naturalWidth>0")
        file = out / (prefix + "delta_detail.png")
        assert not errors
        page.screenshot(path=str(file), full_page=False)
        result["views"].append({"view": "delta_detail", "screenshot": str(file), "checks": dict.fromkeys(["bounds", "text", "resources", "interaction_states"], True), "tested_targets": prepared["fingerprints"]})
        open_record("last_war-skin-17001")
        negative = page.locator('details[data-dynamic-state="否"]')
        expect(negative).to_be_visible()
        negative.locator(":scope > summary").click()
        assert "BuildingShadow" in negative.inner_text() and "SHA256" in negative.inner_text()
        download(page.locator('dialog a', has_text="下载当前原图"), "LW17001", rows["last_war-skin-17001"]["image"]["ref"])
        screenshot("delta_static")
        page.keyboard.press("Escape")
        page.set_viewport_size({"width": 390, "height": 844})
        open_record(cover_key)
        assert "节选" in page.locator("[data-cover-excerpt]").inner_text()
        screenshot("delta_mobile")
        # Separate negative gate test, using the production auth contract only.
        context.unroute("https://demo.tap4fun.com/demo-auth/verify")
        context.route("https://demo.tap4fun.com/demo-auth/verify", lambda r: r.fulfill(json={"loggedIn": False}))
        context.route("https://demo.tap4fun.com/demo-auth/login?**", lambda r: r.fulfill(body="Company sign in required", content_type="text/html"))
        page.goto(url, wait_until="load", timeout=120000)
        page.wait_for_url("**/demo-auth/login?**", timeout=30000)
        assert page.locator(".card").count() == 0
        result["company_gate_positive_and_negative"] = True
        result["page_errors"] = errors
        assert not errors
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    parser.add_argument("--evidence-dir", type=Path, default=ART / "网页验收_动态外显")
    parser.add_argument("--output-dir", type=Path, default=CACHE / "approved_delta4_verification")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output = args.output_dir / ("online-verification.json" if args.online else "verification.json")
    result = {"result": "FAIL", "online": args.online, "scope": "LA12/8excerpts/4protected + LW2 + LZ11 details", "views": [], "production_modified": False, "gui_ledger_modified": False, "evidence_dir": str(args.evidence_dir)}
    try:
        prepared = prepare(args.evidence_dir)
        result["tested_targets"] = prepared["fingerprints"]
        result["local_embedded_tag_hashes_verified"] = prepared["embedded_tag_hashes_verified"]
        result["source_index"] = prepared["source_index"]
        run_browser(args, prepared, result)
        assert all(sha(path) == value for path, value in prepared["fingerprints"].items()), "current production changed during verification"
        required = {"delta_cover", "delta_detail", "delta_mobile"}
        assert required.issubset({v["view"] for v in result["views"]})
        result["result"] = "PASS"
    except Exception as error:
        result["error"] = str(error)
        result["traceback"] = traceback.format_exc()
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": result["result"], "output": str(output), "views": [v["view"] for v in result["views"]], "error": result.get("error")}, ensure_ascii=False))
    return 0 if result["result"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

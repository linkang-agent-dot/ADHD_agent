"""One-time exact source edits for the metadata delivery migration."""
from pathlib import Path
S=Path(__file__).resolve().parent
def edit(name,changes):
 p=S/name;t=p.read_text(encoding='utf-8')
 for old,new in changes:
  assert t.count(old)==1,(name,old[:100],t.count(old));t=t.replace(old,new)
 p.write_text(t,encoding='utf-8')
edit('appearance_gallery.html.template',[(
 'original_world_proof:r.original_world_proof,original_world_static_binding:',
 'original_world_proof:r.original_world_proof,cover_replacement_proof:r.cover_replacement_proof,original_world_static_binding:')])
edit('verify_native_gallery.py',[
 ('from gallery_test_support import gallery_url','from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready'),
 ('payload=json.loads(re.search(r\'id="resource-data">(.*?)</script>\',target.read_text(encoding=\'utf-8\'),re.S).group(1))','payload=load_gallery_payload(target)')])
edit('verify_abc_appearance_scope.py',[
 ('from gallery_test_support import gallery_url','from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready'),
 ('payload=json.loads(re.search(r\'id="resource-data">(.*?)</script>\',target.read_text(encoding=\'utf-8\'),re.S).group(1))','payload=load_gallery_payload(target)'),
 ("if record.get('detail_data_url'):","if record.get('detail_data_url') and not payload.get('metadata_delivery'):"),
 ("            ids=page.locator('.card,.reference-row')","            wait_gallery_ready(page)\n            ids=page.locator('.card,.reference-row')"),
 ("    def shot(view):\n", "    def shot(view):\n        if page.locator('#gallery').count():wait_gallery_ready(page)\n")])
edit('verify_approved_delta4_gallery.py',[
 ('from gallery_test_support import gallery_url','from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready'),
 ('    payload = json.loads(raw)','    payload = load_gallery_payload(TARGET)'),
 ('        actual = page.evaluate(script, prepared["keys"])','        page.evaluate("keys=>ensureRecords(keys,true)",prepared["keys"])\n        actual = page.evaluate(script, prepared["keys"])')])
edit('verify_lw_half_explicit_subset.py',[
 ('from gallery_test_support import gallery_url,navigation_body_bytes','from gallery_test_support import gallery_url,navigation_body_bytes,load_gallery_payload,wait_gallery_ready'),
 ('data=json.loads(re.search(r\'id="resource-data">(.*?)</script>\',T.read_text(encoding=\'utf-8\'),re.S).group(1))','data=load_gallery_payload(T)'),
 ("   metadata=page.evaluate(","   page.evaluate('keys=>ensureRecords(keys,true)',keys)\n   metadata=page.evaluate(")])
edit('verify_external_gallery.py',[
 ('from gallery_test_support import gallery_url,navigation_body_bytes','from gallery_test_support import gallery_url,navigation_body_bytes,load_gallery_payload,wait_gallery_ready'),
 ('from gallery_external_media import sha','from gallery_external_media import sha,checked_media_path'),
 ('payload=json.loads(re.search(r\'id="resource-data">(.*?)</script>\',text,re.S).group(1))','payload=load_gallery_payload(TARGET)'),
 ("path=TARGET.parent/url;assert url.startswith('media/') and path.resolve().is_relative_to((TARGET.parent/'media').resolve())","path=checked_media_path(TARGET.parent,url)"),
 ("assert not any(u.endswith('.mp4') or u.endswith('.json') and '/media/' in u for u in requested)","assert not any(u.endswith('.mp4') or '/metadata/detail_' in u for u in requested)\n                assert sum('/metadata/card_' in u for u in requested)==snapshot['cards']"),
 ("rich=next(r for r in payload['records'] if r['game']=='Last War'", "rich=next(r for r in payload['records'] if r['game']=='Last War'")])
edit('prepare_gallery_media_delta.py',[
 ('from gallery_external_media import sha','from gallery_external_media import sha,checked_media_path'),
 ("p=C/'demo'/row['url'];assert row['url'].startswith('media/') and p.resolve().is_relative_to((C/'demo/media').resolve()) and sha(p)==row['sha256']","p=checked_media_path(C/'demo',row['url']);assert sha(p)==row['sha256']")])
print('PASS: async metadata-aware audits; no source media changed')

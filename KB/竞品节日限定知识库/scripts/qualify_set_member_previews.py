"""Label member references honestly until a combined set presentation exists."""
from pathlib import Path
p=Path(__file__).with_name('appearance_gallery.html.template')
text=p.read_text(encoding='utf-8')
before="esc(r.source_level|| (r.image?.data_uri.startsWith('data:image/gif;')?"
after="esc(isSet?'套装成员参考':r.source_level|| (r.image?.data_uri.startsWith('data:image/gif;')?"
if before in text:
    assert text.count(before)==1;text=text.replace(before,after)
before="${r.kind==='外显套装'?`<p class=\"label\">套装成员原图"
after="${r.kind==='外显套装'?`${!r.image?'<p class=\"warning\">这里展示已取得的成员原图；尚未还原整套组合表现。</p>':''}<p class=\"label\">套装成员原图"
if before in text:
    assert text.count(before)==1;text=text.replace(before,after)
p.write_text(text,encoding='utf-8')
print('Set-member reference label and combined-presentation boundary updated')

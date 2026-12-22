"""One-time exact replacements for the inspected gallery and verifier bindings."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def edit(name,pairs):
    path=ROOT/name;text=path.read_text(encoding='utf-8')
    for old,new in pairs:
        assert old in text,(name,old[:100]);text=text.replace(old,new)
    path.write_text(text,encoding='utf-8')

edit('appearance_gallery.html.template',[
 ("const decodedImages=new Map();\nfunction embeddedImage(ref){if(!decodedImages.has(ref)){const meta=data.image_pool[ref];if(meta.data_uri)decodedImages.set(ref,meta.data_uri);else{const tag=document.getElementById(meta.embedded_id);if(!tag)throw new Error('Missing embedded image '+ref);decodedImages.set(ref,JSON.parse(tag.textContent).data_uri);tag.textContent='';}}return decodedImages.get(ref);}",
  "function embeddedImage(ref){const meta=data.image_pool[ref];if(!meta?.url)throw new Error('Missing external media '+ref);return meta.url;}\nconst imageType=r=>data.image_pool[r.image?.ref]?.mime||'';\nconst galleryObserver=new IntersectionObserver(entries=>{for(const entry of entries){if(!entry.isIntersecting)continue;const img=entry.target;img.loading='eager';img.decoding='async';img.src=img.dataset.src;delete img.dataset.src;galleryObserver.unobserve(img);}},{rootMargin:'0px',threshold:0});"),
 ('<img src="${m.image.data_uri}" alt="${esc(m.name)}" loading="lazy">','<img data-src="${m.image.data_uri}" alt="${esc(m.name)}" loading="lazy">'),
 ('<img src="${r.image.data_uri}" alt="${esc(r.name)}" loading="lazy">','<img data-src="${r.image.data_uri}" alt="${esc(r.name)}" loading="lazy">'),
 ("r.image?.data_uri.startsWith('data:image/gif;')","imageType(r)==='image/gif'"),
 ("r.image.data_uri.startsWith('data:image/gif;')","imageType(r)==='image/gif'"),
 ("$('gallery').querySelectorAll('img').forEach(i=>i.loading='eager');","galleryObserver.disconnect();$('gallery').querySelectorAll('img[data-src]').forEach(i=>galleryObserver.observe(i));"),
 ("video.preload='metadata';video.src=c.data_uri;","video.preload='none';"),
 ('download.href=c.data_uri;','download.href=c.url;'),
 ("$('show-client').onclick=()=>{image.style.display", "$('show-client').onclick=()=>{if(!video.getAttribute('src'))video.src=c.url;image.style.display")
])
edit('verify_native_gallery.py',[
 ("preview.get_attribute('src').startswith('data:image/gif;')","preview.get_attribute('src').endswith('.gif')"),
 ("page.locator('.large-preview').get_attribute('src').startswith('data:image/gif;')","page.locator('.large-preview').get_attribute('src').endswith('.gif')"),
 ("page.locator('.large-preview').get_attribute('src').startswith('data:image/png;')","page.locator('.large-preview').get_attribute('src').endswith('.png')"),
 ('Array.from(document.querySelectorAll("#gallery img, dialog[open] img")).every(i=>i.complete&&i.naturalWidth>0)',
  'Array.from(document.querySelectorAll("#gallery img, dialog[open] img")).filter(i=>i.getBoundingClientRect().top<innerHeight&&i.getBoundingClientRect().bottom>0).every(i=>i.complete&&i.naturalWidth>0)')
])
edit('verify_abc_appearance_scope.py',[
 ('[...document.querySelectorAll("#gallery img,dialog[open] img")].every(i=>i.complete&&i.naturalWidth>0)',
  '[...document.querySelectorAll("#gallery img,dialog[open] img")].filter(i=>i.getBoundingClientRect().top<innerHeight&&i.getBoundingClientRect().bottom>0).every(i=>i.complete&&i.naturalWidth>0)')
])
print('Exact gallery/verifier replacements applied')

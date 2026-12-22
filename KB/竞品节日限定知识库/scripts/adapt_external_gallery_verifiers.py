"""Update legacy assertions to wait for asynchronous proof hydration."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent
for name in ['verify_native_gallery.py','verify_abc_appearance_scope.py']:
    p=ROOT/name;s=p.read_text(encoding='utf-8')
    s=s.replace("page.locator('.media').click();","page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');")
    s=s.replace("get_attribute('src').startswith('data:image/gif;')","get_attribute('src').endswith('.gif')")
    p.write_text(s,encoding='utf-8')
print('Legacy asynchronous detail and external GIF assertions updated')

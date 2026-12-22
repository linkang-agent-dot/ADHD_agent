import requests,io,zipfile,pathlib
for name,v in [('character-procedural','b3235a63'),('character-qa','b4fe1f1b')]:
 z=zipfile.ZipFile(io.BytesIO(requests.get(f'https://demo.tap4fun.com/llm-3d-code-modeling_f72a12a7/assets/{name}.zip?v={v}',timeout=14).content))
 for f in z.namelist():
  if f.endswith(('.py','.md','.js','.mjs','.json')) and '..' not in f and ':' not in f and not f.startswith(('/','\\')):
   p=pathlib.Path('reference_only')/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(f));print(f,len(z.read(f)))

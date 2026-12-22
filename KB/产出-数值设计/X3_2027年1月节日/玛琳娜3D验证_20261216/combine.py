import json,struct,os
doc={'asset':{'version':'2.0','generator':'Marina 33 / simultaneous idle comparison'},'scene':0,'scenes':[{'nodes':[]}],'animations':[{'name':'MarinaIdle','samplers':[],'channels':[]}]}
keys=['nodes','meshes','skins','accessors','bufferViews','images','textures','materials']
for k in keys:doc[k]=[]
blob=bytearray()
for idx,name in enumerate('ABC'):
 raw=open(name+'_Idle.glb','rb').read()
 j=struct.unpack_from('<I',raw,12)[0];d=json.loads(raw[20:20+j]);base={k:len(doc[k]) for k in keys}
 for b in d['bufferViews']:b['byteOffset']+=len(blob)
 for a in d['accessors']+d['images']:a['bufferView']+=base['bufferViews']
 for t in d['textures']:t['source']+=base['images']
 for mat in d['materials']:mat['pbrMetallicRoughness']['baseColorTexture']['index']+=base['textures']
 for m in d['meshes']:
  for p in m['primitives']:
   p['indices']+=base['accessors'];p['material']+=base['materials']
   for k in p['attributes']:p['attributes'][k]+=base['accessors']
 for s in d['skins']:
  s['inverseBindMatrices']+=base['accessors'];s['skeleton']+=base['nodes'];s['joints']=[v+base['nodes'] for v in s['joints']]
 for n in d['nodes']:
  if 'children' in n:n['children']=[v+base['nodes'] for v in n['children']]
  if 'skin' in n:n['skin']+=base['skins'];n['mesh']+=base['meshes']
  n['name']=name+'_'+n['name']
 root=len(doc['nodes'])+len(d['nodes']);doc['scenes'][0]['nodes'].append(root)
 d['nodes'].append({'name':['A | X3','B | Tripo','C | Meshy'][idx],'children':[v+base['nodes'] for v in d['scenes'][0]['nodes']],'translation':[(idx-1)*1.26,0,0]})
 aa=doc['animations'][0];a=d['animations'][0]
 for ch in a['channels']:ch['sampler']+=len(aa['samplers']);ch['target']['node']+=base['nodes']
 for sa in a['samplers']:sa['input']+=base['accessors'];sa['output']+=base['accessors']
 aa['channels']+=a['channels'];aa['samplers']+=a['samplers']
 for k in keys:doc[k]+=d[k]
 blob+=raw[28+j:]
doc['buffers']=[dict(byteLength=len(blob))]
js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
with open('Marina_ABC.glb','wb') as f:
 f.write(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(blob),len(js),0x4E4F534A));f.write(js);f.write(struct.pack('<II',len(blob),0x004E4942));f.write(blob)

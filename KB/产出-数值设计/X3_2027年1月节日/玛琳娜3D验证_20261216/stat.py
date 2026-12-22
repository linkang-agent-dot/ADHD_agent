exec(open('glbinfo.py').read().replace("pathlib.Path('C_Meshy').rglob('*.glb')","[pathlib.Path('C_30k_Wave.glb')]"))
print(d['meshes'][0]['primitives'][0]['attributes'],d['skins'][0]['joints'])
print([(a['type'],a['componentType']) for a in d['accessors'][:9]])
print(d['nodes'][-1])

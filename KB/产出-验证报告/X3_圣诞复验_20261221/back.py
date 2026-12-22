from overlay import *
m=json.loads((bak/'manifest.json').read_text())
p=root/'client/Assets/Scripts/UI/Actv/XmasCannon/UIXmasCannon.cs'
i,sha=m[str(p)]
original=(bak/i).read_bytes()
mid=base/p.relative_to(root)
assert h(mid.read_bytes())==sha
now=p.read_bytes()
if h(now)!=sha and now!=original:
 assert b'flight.Rank = mTier;' in now
 (bak/'concurrent.cs').write_bytes(now)
 result=sp.check_output(['git','merge-file','-p',str(bak/'concurrent.cs'),str(mid),str(bak/i)])
 assert b'flight.Rank = mTier;' in result and b'PlayPreviewAsync' not in result
 (bak/'preserve.cs').write_bytes(result)
 print('preserve diff',len(result)-len(original))
 if 'go' in sys.argv:
  assert p.read_bytes()==now
  p.write_bytes(result)
if 'go' in sys.argv:
 dk=root/'client/Assets/Editor/Config/tableResInfo.txt'
 assert dk.read_bytes()==(bak/'dknew').read_bytes()
 dk.write_bytes((bak/'dkprev').read_bytes())
 restore()

import hashlib, os
P = 'C:/x3-project/client/Assets/Res/Config/ProtoGen/'
X = 'C:/x3p-export-siren-stage-v2/official_export/ProtoGen/'
b = open(P + 'AllTableDataMd5.txt', 'rb').read()
L = b.split(b'\r\n'); n = 0
names = ['MechaSkin.bytes', 'Item.bytes'] + ['i18n' + chr(92) + f for f in os.listdir(X + 'i18n') if f.endswith('.bytes')]
for nm in names:
    m = hashlib.md5(open(X + nm.replace(chr(92), '/'), 'rb').read()).hexdigest()
    hit = [i for i, l in enumerate(L) if l.startswith((nm + ' : ').encode())]
    if len(hit) != 1:
        print('line?', nm, len(hit)); continue
    L[hit[0]] = (nm + ' : ' + m).encode(); n += 1
open(P + 'AllTableDataMd5.txt', 'wb').write(b'\r\n'.join(L))
print('md5 lines', n, 'of', len(names))

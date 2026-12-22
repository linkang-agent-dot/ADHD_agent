from overlay import *
sys.path.insert(0,str(base/'gdconfig/temp_dev/python_pb'))
import ActvCannon_pb2 as pb
import ActvOnline_pb2 as ao
for f in [gs/'ActvOnline.bytes',cl/'ActvOnline.bytes',bak/json.loads((bak/'manifest.json').read_text())[str(gs/'ActvOnline.bytes')][0],base/'gdconfig/temp_dev/ProtoGen/ActvOnline.bytes']:
 a=ao.CActvOnline.FromString(f.read_bytes())
 print(f,10072513 in a.Configs,10072514 in a.Configs)

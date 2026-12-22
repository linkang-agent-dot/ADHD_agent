from overlay import *
sys.path.insert(0,str(base/'gdconfig/temp_dev/python_pb'))
import ActvCannon_pb2 as pb
for f in (cl/'ActvCannon.bytes',gs/'ActvCannon.bytes',Path('E:/CodexTemp/xmas_cannon_stage4/R12_runtime/Assets/Res/Config/ProtoGen/ActvCannon.bytes')):
 c=pb.CActvCannon.FromString(f.read_bytes()).Configs[51301]
 print(f,c.Enabled,c.BaseDamage,c.DayRankID)

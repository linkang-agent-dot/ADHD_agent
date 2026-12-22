"""Generate protocols in a fresh scratch client; only copy reviewed expected files.
The official generator clears output .cs files, so never point it at the working client.
"""
import hashlib,json,subprocess,os
from pathlib import Path
R=Path(os.environ.get('X3_SLOT_REPLAY_EVIDENCE',str(Path(__file__).resolve().parents[1])))
W=Path(os.environ.get('X3_SLOT_REPLAY_WT','D:/X3Worktrees/bf-slot-df-20261105'))
T=Path(os.environ.get('X3_SLOT_PROTOCOL_SCRATCH','D:/X3Export/slot-df-20261105/protocol_client'))
assert not T.exists();T.mkdir(parents=True)
for p in (W/'client/Assets/TFWConfig/Protobuf').glob('*.proto'):
    d=T/'Assets/TFWConfig/Protobuf'/p.name;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(p.read_bytes())
vp='Assets/Scripts/CSShared/Common/Version/VersionControl.cs'
v=T/vp;v.parent.mkdir(parents=True,exist_ok=True);v.write_bytes((W/'client'/vp).read_bytes())
cmd=['dotnet','run','--project',str(W/'server/Tools/ProtogenCli/ProtogenCli.csproj'),'--',str(T)]
q=subprocess.run(cmd,capture_output=True,cwd=W)
(R/'protocol_generation.log').write_bytes(q.stdout+q.stderr)
if q.returncode:raise SystemExit(q.returncode)
expected={'Assets/Scripts/CSSharedHotfix/Common/Protos/activitySlotMachine.cs',
          'Assets/Scripts/CSSharedHotfix/Common/Protos/gift.cs',
          'Assets/Scripts/Protos/activity.cs','Assets/Scripts/Protos/activitySlotMachine.cs',
          'Assets/Scripts/Protos/gift.cs','Assets/TFWConfig/Protobuf/msgid.def',vp}
changed=[];unchanged=[];unexpected=[]
for p in T.rglob('*'):
    if not p.is_file() or not(p.suffix=='.cs' or p.name=='msgid.def'):continue
    rel=p.relative_to(T).as_posix();dest=W/'client'/rel
    normalize=lambda b:b.decode('utf-8-sig').replace('\r\n','\n')
    if dest.exists() and normalize(dest.read_bytes())==normalize(p.read_bytes()):unchanged.append(rel);continue
    (changed if rel in expected else unexpected).append(rel)
result={'command':cmd,'cwd':str(W),'exit_code':q.returncode,'scratch':str(T),
        'changed_expected':changed,'unexpected_changes':unexpected,'unchanged_count':len(unchanged)}
(R/'protocol_generation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not unexpected,unexpected
for rel in changed:
    dest=W/'client'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((T/rel).read_bytes())
print(json.dumps(result,ensure_ascii=False))

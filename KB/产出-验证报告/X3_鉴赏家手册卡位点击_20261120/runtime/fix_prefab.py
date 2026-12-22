"""Apply the one nested-reference repair in an owned worktree, preserving bytes/newlines."""
import argparse,subprocess,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('worktree');ap.add_argument('--remove-onload',action='store_true');a=ap.parse_args()
wt=Path(a.worktree)
prefab=wt/'client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'
raw=prefab.read_bytes();nl=b'\r\n' if b'\r\n' in raw else b'\n'
text=raw.decode('utf-8').replace('\r\n','\n')
assert '9000000000000000001' not in text
needle='''      propertyPath: m_Name
      value: Card
      objectReference: {fileID: 0}
    m_RemovedComponents: []'''
assert text.count(needle)==1
replacement='''      propertyPath: m_Name
      value: Card
      objectReference: {fileID: 0}
    - target: {fileID: 5064700587575075298, guid: 46489831c31926e47b8a6689a94635a0,
        type: 3}
      propertyPath: TriggerListener
      value:
      objectReference: {fileID: 9000000000000000001}
    m_RemovedComponents: []'''
text=text.replace(needle,replacement)
anchor='--- !u!225 &6933431208101754112\n'
assert text.count(anchor)==1
strip='''--- !u!114 &9000000000000000001 stripped
MonoBehaviour:
  m_CorrespondingSourceObject: {fileID: 2370231362753562647, guid: 46489831c31926e47b8a6689a94635a0,
    type: 3}
  m_PrefabInstance: {fileID: 6785922948791558278}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: 8124330479643055401}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: 1da2a900e79078449848779d2f553a64, type: 3}
  m_Name:
  m_EditorClassIdentifier:
'''
text=text.replace(anchor,strip+anchor)
prefab.write_bytes(text.replace('\n',nl.decode()).encode('utf-8'))
if a.remove_onload:
    source=wt/'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
    b=source.read_bytes();lines=b.splitlines(keepends=True)
    kept=[x for x in lines if b'cardTemplate' not in x and '克隆前补齐卡位模板的点击引用'.encode() not in x]
    assert len(lines)-len(kept)==3
    source.write_bytes(b''.join(kept))
print(json.dumps({'worktree':str(wt),'prefab_override':'MiniGameCardItem.TriggerListener -> own nested EventTriggerListener','removed_failed_onload':a.remove_onload},ensure_ascii=False))

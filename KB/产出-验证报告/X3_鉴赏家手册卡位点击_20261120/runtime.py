import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.request
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
ROOT = Path(__file__).parent / 'runtime'
ROOT.mkdir(exist_ok=True)
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge

REPO = Path('C:/x3-project')
UI = REPO / 'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
OWNER = Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json')
SID = '01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498'


def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args], env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'))


def call(code, name):
    payload = {'type': 'MCPForUnity.Editor.Tools.ExecuteCode', 'member': 'HandleCommand', 'kind': 'call',
               'args': [{'action': 'execute', 'code': code, 'safety_checks': False}]}
    req = urllib.request.Request('http://127.0.0.1:21891/invoke',
        data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as response:
        r = json.load(response)
    (ROOT / (name + '.json')).write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False))
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['probe', 'snapshot', 'exec', 'apply', 'restore'])
    ap.add_argument('--code-file')
    ap.add_argument('--name', default='exec')
    a = ap.parse_args()
    if a.mode == 'probe':
        call('var sb=new System.Text.StringBuilder();sb.AppendLine("project="+UnityEngine.Application.dataPath+" play="+UnityEditor.EditorApplication.isPlaying+" compiling="+UnityEditor.EditorApplication.isCompiling+" updating="+UnityEditor.EditorApplication.isUpdating);var gt=System.Type.GetType("Logic.G,GameMainLogic");if(gt!=null){sb.AppendLine("uid="+gt.GetProperty("PlayerID").GetValue(null));sb.AppendLine("mvid="+gt.Assembly.ManifestModule.ModuleVersionId);}var root=UnityEngine.GameObject.Find("UIRoot");if(root!=null){foreach(UnityEngine.Transform t in root.transform){sb.AppendLine(t.name+" active="+t.gameObject.activeInHierarchy);}}return sb.ToString();', a.name)
    elif a.mode == 'exec':
        call(Path(a.code_file).read_text(encoding='utf-8'), a.name)
    elif a.mode == 'snapshot':
        assert not (ROOT / 'original.cs').exists(), 'Do not overwrite existing snapshot'
        (ROOT / 'original.cs').write_bytes(UI.read_bytes())
        (ROOT / 'owner-original.json').write_bytes(OWNER.read_bytes())
        (ROOT / 'status-original.bin').write_bytes(git('status', '--porcelain=v1', '-z', '--untracked-files=all'))
        (ROOT / 'index-original.bin').write_bytes(git('ls-files', '-s', '-z'))
        (ROOT / 'head-original.txt').write_bytes(git('rev-parse', 'HEAD'))
        log = Path(os.environ['LOCALAPPDATA']) / 'Unity/Editor/Editor.log'
        (ROOT / 'baseline.json').write_text(json.dumps({'ui_sha256': hashlib.sha256(UI.read_bytes()).hexdigest(), 'log_offset': log.stat().st_size, 'log_path': str(log)}, indent=2), encoding='utf-8')
        owner = json.loads(OWNER.read_text(encoding='utf-8-sig'))
        owner.update(current_owner=SID, state='handbook_click_runtime_test', recording=False, authority='User approved Unity testing and temporary exact 3-line C# overlay/recompile/restore in this conversation', at=datetime.now().isoformat())
        OWNER.write_text(json.dumps(owner, ensure_ascii=False, indent=2), encoding='utf-8')
        print('snapshot saved; owner claimed under user authorization')
    elif a.mode == 'apply':
        original = (ROOT / 'original.cs').read_bytes()
        assert UI.read_bytes() == original, 'Live source changed; refusing overlay'
        needle = b'            OnAutoLoad();'
        assert original.count(needle) == 1
        newline = b'\r\n' if b'\r\n' in original else b'\n'
        extra = ('\n            // 克隆前补齐卡位模板的点击引用，让普通/黑金页沿用 MiniGameCardItem 的详情入口。\n'
                 '            var cardTemplate = UIHelper.GetComponent<MiniGameCardItem>(m_GoSlot, "Card");\n'
                 '            cardTemplate.TriggerListener = cardTemplate.GetComponent<EventTriggerListener>();').replace('\n', newline.decode()).encode('utf-8')
        patched = original.replace(needle, needle + extra)
        UI.write_bytes(patched)
        (ROOT / 'patched.cs').write_bytes(patched)
        print(json.dumps({'patched_sha256': hashlib.sha256(patched).hexdigest(), 'added_lines': 3}))
    elif a.mode == 'restore':
        assert UI.read_bytes() == (ROOT / 'patched.cs').read_bytes(), 'Later live edit detected; refusing restore'
        assert git('rev-parse', 'HEAD') == (ROOT / 'head-original.txt').read_bytes()
        assert git('ls-files', '-s', '-z') == (ROOT / 'index-original.bin').read_bytes()
        UI.write_bytes((ROOT / 'original.cs').read_bytes())
        print('original source restored byte-for-byte; recompile still required')

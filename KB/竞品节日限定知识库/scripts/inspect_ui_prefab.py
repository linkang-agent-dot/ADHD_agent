"""Export original prefab hierarchy/layout without running Unity or game code."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser(__doc__)
    p.add_argument('bundle', type=Path)
    p.add_argument('--deps', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    sys.path.insert(0, str(args.deps))
    import UnityPy
    env = UnityPy.load(str(args.bundle))
    trees = {}
    errors = []
    for obj in env.objects:
        try:
            trees[obj.path_id] = {'type': obj.type.name, 'tree': obj.read_typetree()}
        except Exception as exc:
            errors.append({'id': obj.path_id, 'type': obj.type.name, 'error': str(exc)[:200]})
    gos = {pid: v['tree'] for pid, v in trees.items() if v['type'] == 'GameObject'}
    transforms = {pid: v['tree'] for pid, v in trees.items() if v['type'] in ['Transform', 'RectTransform']}
    scripts = {pid: v['tree'].get('m_Name') for pid, v in trees.items() if v['type'] == 'MonoScript'}

    def hierarchy(tid):
        t = transforms.get(tid, {})
        go = gos.get(t.get('m_GameObject', {}).get('m_PathID'), {})
        father = t.get('m_Father', {}).get('m_PathID', 0)
        return (hierarchy(father) + '/' if father in transforms else '') + go.get('m_Name', '?')

    nodes = []
    for tid, t in transforms.items():
        gid = t.get('m_GameObject', {}).get('m_PathID')
        go = gos.get(gid, {})
        components = []
        for ref in go.get('m_Component', []):
            ref = ref.get('component', ref)
            pid = ref.get('m_PathID')
            entry = trees.get(pid, {})
            tree = entry.get('tree', {})
            if entry.get('type') not in ['Transform', 'RectTransform']:
                components.append({'id': pid, 'type': entry.get('type'),
                                   'script': scripts.get(tree.get('m_Script', {}).get('m_PathID')),
                                   'fields': tree})
        nodes.append({'id': tid, 'game_object': gid, 'name': go.get('m_Name'),
                      'path': hierarchy(tid), 'active': go.get('m_IsActive'),
                      'transform': t, 'components': components})
    out = {'source': str(args.bundle), 'sha256': hashlib.sha256(args.bundle.read_bytes()).hexdigest(),
           'scope': 'Original serialized positions/anchors/components. Not a runtime screenshot.',
           'objects': len(env.objects), 'nodes': nodes, 'errors': errors,
           'externals': [x.path for x in env.objects[0].assets_file.externals]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'objects': out['objects'], 'nodes': len(nodes), 'errors': len(errors),
                      'sha256': out['sha256'], 'output': str(args.out)}))
    for n in nodes:
        if n['path'].count('/') <= 1 or re.search(r'eggCell|btn_buy|btn_draw|btn_free|day_list|itemList|canDraw|remaining|remainDesc|text_title|btn_preReward', n['name'] or '', re.I):
            widgets = [{k: c['fields'].get(k) for k in ['mWidth', 'mHeight', 'mText', 'm_text', 'mSpriteName'] if k in c['fields']} for c in n['components']]
            print(json.dumps({'path': n['path'], 'active': n['active'],
                              'pos': n['transform']['m_LocalPosition'], 'widgets': widgets}, ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()

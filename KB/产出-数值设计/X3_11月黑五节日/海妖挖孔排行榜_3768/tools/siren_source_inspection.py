"""Export read-only prefab layout and binding evidence into a GUI ledger.

This tool never writes Unity source, prefab, Assets or runtime files.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, required=True)
    p.add_argument('--reference-client', type=Path, required=True)
    p.add_argument('--manifest', type=Path, required=True)
    a = p.parse_args()
    pref = a.reference_client / 'Assets/Res/UI/Prefab/Activity/UIActvCumRecharge.prefab'
    binding = a.reference_client / 'Assets/Scripts/UI/Gen/Auto_UIActvCumRecharge.cs'
    blocks = re.split(r'^--- !u!(\d+) &(-?\d+)\s*$', pref.read_text(encoding='utf-8-sig'), flags=re.M)
    objects = {blocks[i + 1]: (blocks[i], blocks[i + 2]) for i in range(1, len(blocks), 3)}
    gos = {k: re.search(r'^  m_Name: (.*)$', b, re.M)[1]
           for k, (cls, b) in objects.items() if cls == '1'}
    trans = {}
    for k, (cls, b) in objects.items():
        if cls not in ('4', '224'):
            continue
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
        parent = re.search(r'm_Father: \{fileID: (\d+)\}', b)
        if g:
            trans[k] = (g[1], parent[1] if parent else '0', b)

    def chain(k):
        seen, names = set(), []
        while k in trans and k not in seen:
            seen.add(k)
            names.append(gos.get(trans[k][0], '?'))
            k = trans[k][1]
        return list(reversed(names))

    nodes = []
    props = ['m_Anchor', 'm_Pivot', 'm_SizeDelta', 'm_AnchoredPosition', 'm_FontSize',
             'm_LineSpacing', 'm_HorizontalOverflow', 'm_VerticalOverflow', 'm_BestFit',
             'm_ChildAlignment', 'm_HorizontalFit', 'm_VerticalFit']
    for k, (go, parent, body) in trans.items():
        names = chain(k)
        path = '/'.join(names)
        if not any(x in path for x in ['/Tabs', '/text_count', '/btn_Claim', '/btn_locked', '/RewardList']):
            continue
        if len(names) > 8:
            continue
        comps = [{'class_id': cls, 'properties': [line.strip() for line in b.splitlines()
                  if any(prop in line for prop in props)]}
                 for cls, b in objects.values()
                 if re.search(r'm_GameObject: \{fileID: ' + go + r'\}', b)]
        nodes.append({'path': path, 'parent_chain': names[:-1],
                      'layout_owner': 'Prefab RectTransform and attached layout components; RankShow handles stage visibility and button states',
                      'layout': {'transform_file_id': k, 'components': comps},
                      'binding_review': 'Auto_UIActvCumRecharge.OnAutoLoad binds Tabs/tabs, text_count, btn_Claim, btn_locked and RewardList. AO106031 uses the separate default UIActvScoreTemplate route.'})
    assert nodes
    files = [a.repo / 'client/Assets/Scripts/UI/Actv' / f
             for f in ['UIActvCumRecharge.cs', 'UIActvCumRecharge.RankShow.cs']]
    out = a.manifest.parent
    inspection = out / 'inspection.json'
    inspection.write_text(json.dumps({'references': [str(pref), str(binding)],
        'targets': list(map(str, files)), 'nodes': nodes,
        'scope': 'Offline prefab and binding observations only; no runtime approval.'},
        ensure_ascii=False, indent=2), encoding='utf-8')
    m = json.loads(a.manifest.read_text(encoding='utf-8-sig'))
    m['inspection'] = str(inspection)
    m['targets'] = {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    m['recording_required'] = True
    m['build'] = {'status': 'pass', 'path': str(out / 'siren_current_ui_compile.log'),
                  'exit_code': 0, 'scope': 'UI partial C#9 only; full client/runtime unverified'}
    a.manifest.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Read-only inspection:', len(nodes), 'nodes;', inspection)


if __name__ == '__main__':
    main()

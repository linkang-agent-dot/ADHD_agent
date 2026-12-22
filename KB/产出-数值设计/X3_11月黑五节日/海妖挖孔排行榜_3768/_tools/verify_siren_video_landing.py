"""Read-only Siren video/config-chain verification; explicit roots, no Unity calls."""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--source', type=Path, required=True)
    ap.add_argument('--report', type=Path, required=True)
    ap.add_argument('--export-root', type=Path, help='Official export output; defaults to repo/gdconfig/temp_dev')
    ap.add_argument('--head-source', type=Path, help='Optional candidate head PNG to verify without changing its approval status')
    args = ap.parse_args()
    repo = args.repo.resolve()
    client = repo / 'client'
    export_root = args.export_root.resolve() if args.export_root else repo / 'gdconfig/temp_dev'
    assert (repo / '.git').exists() and client.is_dir(), repo
    display = (client / 'Assets/Editor/Config/DisplayKey/Display_Video.asset').read_text(encoding='utf-8-sig')
    path_text = (client / 'Assets/Res/Config/DisplayKey/Path_Video.asset').read_text(encoding='utf-8-sig')
    before, after = path_text.split('    values:', 1)
    path_keys = re.findall(r'^    - (DK_\S+)\s*$', before, re.M)
    path_values = re.findall(r'^    - key: (DK_\S+)\n      objPath: (.+)$', after, re.M)
    assert path_keys == [key for key, _ in path_values], 'Path keys/values index mismatch'
    paths = dict(path_values)
    official_info = repo / 'gdconfig/Tools/table_exporter/tableResInfo.txt'
    client_info = client / 'Assets/Editor/Config/tableResInfo.txt'
    assert official_info.read_bytes() == client_info.read_bytes(), 'tableResInfo not official export'
    info = official_info.read_text(encoding='utf-8-sig').splitlines()
    videos = []
    for i in range(5):
        bare = f'video_siren_gold_tiamat_coronation_{i}'
        dk = 'DK_' + bare
        source = args.source / f'siren_gold_tiamat_coronation_{i}.mp4'
        rel = paths[dk]
        target = client / rel
        assert target.is_file() and target.with_suffix('.mp4.meta').is_file(), target
        assert source.is_file() and sha(source) == sha(target), 'Source/destination mismatch'
        guid = re.search(r'^guid: ([0-9a-f]{32})$', target.with_suffix('.mp4.meta').read_text(), re.M).group(1)
        entries = re.findall(r'^  - key: ' + re.escape(bare) + r'\n    type: Video\n    desc:.*\n    guid: ([0-9a-f]{32})\n    exportCode: (\d+)', display, re.M)
        assert entries == [(guid, '0')], (dk, entries)
        assert info.count(dk) == 1, ('Missing/duplicate official resource whitelist', dk)
        videos.append({'dk': dk, 'path': rel, 'guid': guid, 'sha256': sha(target), 'bytes': target.stat().st_size, 'source_matches': True})
    head = None
    if args.head_source:
        from PIL import Image
        dk = 'DK_Img_C_H_40020203'
        head_display = (client / 'Assets/Editor/Config/DisplayKey/Display_Role.asset').read_text(encoding='utf-8-sig')
        role = (client / 'Assets/Res/Config/DisplayKey/Path_Role.asset').read_text(encoding='utf-8-sig')
        before, after = role.split('    values:', 1)
        role_keys = re.findall(r'^    - (DK_\S+)\s*$', before, re.M)
        role_values = re.findall(r'^    - key: (DK_\S+)\n      objPath: (.+)$', after, re.M)
        assert role_keys == [key for key, _ in role_values], 'Role Path keys/values index mismatch'
        target = client / dict(role_values)[dk]
        guid = re.search(r'^guid: ([0-9a-f]{32})$', Path(str(target)+'.meta').read_text(), re.M).group(1)
        entry = re.findall(r'^  - key: Img_C_H_40020203\n    type: Role\n    desc:.*\n    guid: ([0-9a-f]{32})\n    exportCode: (\d+)', head_display, re.M)
        assert entry == [(guid, '0')]
        im = Image.open(target)
        assert im.size == (256,256) and im.mode == 'RGBA' and im.getchannel('A').getextrema() == (0,255)
        assert sha(target) == sha(args.head_source) and info.count(dk) == 1
        head = {'dk':dk,'path':str(target),'guid':guid,'sha256':sha(target),'role_path_entries_paired':len(role_keys),'source_matches':True,'visual_status':'candidate_for_integration_preview_not_user_approved'}
    sys.path.insert(0, str(export_root / 'python_pb'))
    import MechaSkin_pb2
    from google.protobuf.json_format import MessageToDict
    binary = export_root / 'ProtoGen/MechaSkin.bytes'
    table = MechaSkin_pb2.CMechaSkin()
    table.ParseFromString(binary.read_bytes())
    rows = {str(i): MessageToDict(table.Configs[i], preserving_proto_field_name=True) for i in (40020203, 40020204)}
    higher, ordinary = table.Configs[40020203], table.Configs[40020204]
    keys = [v['dk'] for v in videos]
    assert list(higher.DKBeastVideo) == [keys[0], keys[3]]
    assert list(higher.DKSirenVideo) == [keys[1], keys[4]]
    assert higher.DKSirenActivateVideo == keys[2] and higher.Quality == 4
    assert higher.DKModel == 'DK_Mecha_SeaDragon3'
    assert list(ordinary.DKSirenVideo) == [keys[1]] and ordinary.Quality == 3
    assert not ordinary.DKBeastVideo and not ordinary.DKModel and not ordinary.DKSirenActivateVideo
    if head:
        assert higher.DKHeadIcon == head['dk'] and ordinary.DKHeadIcon == head['dk']
    report = {'checked_utc': datetime.now(timezone.utc).isoformat(), 'repo': str(repo), 'export_root':str(export_root), 'path_entries_paired': len(path_keys), 'videos': videos, 'head':head, 'tableResInfo_sha256': sha(client_info), 'binary_sha256': sha(binary), 'rows': rows, 'runtime_tested': False}
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('PASS: 5 source files + meta GUID + Display + Path + official whitelist + decoded skin rows; runtime untested')


if __name__ == '__main__':
    main()

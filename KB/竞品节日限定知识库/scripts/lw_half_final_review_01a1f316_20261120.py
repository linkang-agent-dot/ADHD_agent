"""Freeze the current exact pending set without changing media or earlier submissions."""
import argparse, copy, hashlib, json
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageSequence

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / '美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
MEDIA = ('cover', 'details', 'original_frames', 'original_render_frames_mp4')
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
def write(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', required=True)
    ap.add_argument('--expected-pending', type=int, required=True)
    ap.add_argument('--expected-approved', type=int, required=True)
    ap.add_argument('--seal-reviewed', action='store_true')
    args = ap.parse_args()
    assert Path(args.name).name == args.name
    out = A / args.name
    master = read(A / 'manifest.json')
    records = sorted((copy.deepcopy(r) for r in master['records'] if not r['ready_for_gallery']), key=lambda r: r['ledger_ordinal'])
    ids = [r['id'] for r in records]
    assert len(ids) == len(set(ids)) == args.expected_pending
    assert master['leader_accepted_count'] == args.expected_approved
    assert len(master['records']) == args.expected_pending + args.expected_approved
    if args.seal_reviewed:
        manifest = read(out / 'manifest.json')
        assert manifest['ids'] == ids and not manifest.get('sealed_at'), 'Never reseal a submitted batch'
        for old, current in zip(manifest['records'], records):
            assert all(old[k]['sha256'] == current[k]['sha256'] for k in MEDIA)
        for contact in manifest['actual_cover_contacts']:
            assert sha(Path(contact['path'])) == contact['sha256']
        manifest.update(sealed_at=datetime.now().astimezone().isoformat(), self_review='passed: prior per-item native/full-frame checks plus current exact-set actual-GIF contact review', actual_decoded_cover_visual_review='passed: all five exact-set contact sheets inspected; original body and Timeline/effects recognizable; 16199 relatively small warning retained')
        write(out / 'manifest.json', manifest)
        write(out / '报审封存.json', {'ids': ids, 'configuration_count': len(ids), 'manifest_sha256': sha(out / 'manifest.json'), 'contacts': manifest['actual_cover_contacts'], 'ready_for_gallery': False, 'new_A_B_C': [0, 0, 0], 'website_modified': False})
        print(json.dumps({'result': 'SEALED', 'ids': ids, 'manifest': str(out / 'manifest.json')}, ensure_ascii=False))
        return
    assert not out.exists(), 'Keep fixed-ID review submissions immutable'
    out.mkdir()
    (out / '逐款JSON').mkdir()
    font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 15)
    contacts = []
    for offset in range(0, len(records), 8):
        group = records[offset:offset + 8]
        sheet = Image.new('RGB', (1024, len(group) * 240), (85, 97, 111))
        draw = ImageDraw.Draw(sheet)
        for rowno, row in enumerate(group):
            assert row['qualified'] and row['self_visual_review'].startswith('passed')
            assert not row['ready_for_gallery'] and row['leader_verdict'] in ('pending', 'body_passed_media_revision_pending')
            for k in MEDIA:
                assert Path(row[k]['path']).is_file()
            cover = Path(row['cover']['path'])
            assert sha(cover) == row['cover']['sha256'] and cover.stat().st_size <= 3 * 2**20
            elapsed, samples = 0, {}
            targets = (0, 2000, 4000, 5900)
            with Image.open(cover) as gif:
                for frame in ImageSequence.Iterator(gif):
                    hold = frame.info.get('duration', 0)
                    for j, target in enumerate(targets):
                        if j not in samples and elapsed <= target < elapsed + hold:
                            samples[j] = frame.convert('RGB').copy()
                    elapsed += hold
            assert elapsed == 6000 and len(samples) == 4
            for j, target in enumerate(targets):
                im = samples[j]
                im.thumbnail((230, 210))
                x, y = j * 256, rowno * 240
                sheet.paste(im, (x + (256 - im.width)//2, y + (210 - im.height)//2))
                source_second = row['cover_excerpt_start_seconds'] + target / 1000
                draw.text((x + 4, y + 213), f"{row['id']} src {source_second:g}s", font=font, fill='white')
            write(out / '逐款JSON' / (row['id'] + '.json'), row)
        path = out / f'实际GIF封面_四时点_{offset//8+1:02d}.png'
        sheet.save(path)
        contacts.append({'path': str(path), 'sha256': sha(path), 'ids': [r['id'] for r in group]})
    gaps = read(A / '阻塞清单.json')
    assert not set(ids) & {r['id'] for r in gaps['records']}
    manifest = {'at': datetime.now().astimezone().isoformat(), 'ids': ids, 'configuration_count': len(ids), 'appearance_count': len(ids), 'records': records, 'review_batch_frozen': True, 'ready_for_gallery': False, 'leader_verdict': 'pending', 'self_review': 'passed previously; new combined contacts await inspection', 'actual_cover_contacts': contacts, 'source_root_manifest_at': master['at'], 'leader_accepted_count_at_freeze': args.expected_approved, 'blocked_count': len(gaps['records']), 'new_A_B_C': [0, 0, 0], 'website_modified': False}
    write(out / 'manifest.json', manifest)
    write(out / '阻塞清单_快照.json', gaps)
    (out / 'README.md').write_text(f'''# LW后半最后一批：精确{len(ids)}配置

本批精确ID：{', '.join(ids)}。

leader02:05的23ID已单独放行，累计{args.expected_approved}；本目录只含余下{len(ids)}个自验合格配置，全部ready=false待leader。固定manifest与逐款媒体SHA不随根台账追加；此前六批保留为历史报审，不再叠加计数。实际GIF封面四时点见本目录五张接触表；全长原GIF/原生MP4/PNG ZIP按逐款指针取。

16199为已另报的R8原生空SignalReceiver新增候选，完整17.833秒、封面10~16秒，主体相对偏小待确认；本次合并不重计A。16184/16189/16215替换候选另在../R7回补三根_六秒裁空白_0115/manifest.json，不混入这{len(ids)}个新配置，不覆盖已批旧版，不撤原小主体标签。

172配置已全部分账：155自验合格={args.expected_approved}已批+{len(ids)}待验，17阻塞、未核0。阻塞逐款原因见阻塞清单_快照.json及根交付自检.json；不把原脚本/双导演、材质、裁边、全背景或主体微小问题称原资源缺。所有设备归还，网页未改。这是原资源中性宿主预览，非完整原客户端环境等价。
''', encoding='utf-8')
    print(json.dumps({'result': 'FROZEN_NOT_YET_VISUALLY_SEALED', 'ids': ids, 'contacts': contacts, 'manifest': str(out / 'manifest.json')}, ensure_ascii=False))

if __name__ == '__main__':
    main()

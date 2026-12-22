"""将星璃三档铭牌的获取文案从福箱更正为老虎机；保留复合 key 中其他功能文本。"""
import argparse
import csv
import io
import json
from pathlib import Path


TITLE_IDS = {'129', '130', '131'}
ITEM_IDS = {'82046', '82047', '82048'}
SOURCE_TERMS = (
    ('黑五福箱', '黑五老虎机'),
    ('Black Friday Lucky Box', 'Black Friday slot machine'),
    ('Caja de la Suerte del Black Friday', 'tragaperras del Black Friday'),
    ('Boîte Chance du Black Friday', 'machine à sous du Black Friday'),
    ('Kotak Keberuntungan Black Friday', 'mesin slot Black Friday'),
    ('Black-Friday-Glücksbox', 'Black-Friday-Spielautomaten'),
    ('블랙 프라이데이 행운 상자', '블랙 프라이데이 슬롯머신'),
    ('黑五福箱', '黑五老虎機'),
    ('счастливого сундука Чёрной пятницы', 'игрового автомата Чёрной пятницы'),
    ("щасливого сундука Чорної п'ятниці", "ігрового автомата Чорної п'ятниці"),
    ('ブラックフライデーラッキーボックス', 'ブラックフライデースロットマシン'),
    ('Scatola Fortunata del Black Friday', 'slot machine del Black Friday'),
    ('Skrzyni Szczęścia Black Friday', 'automatu Black Friday'),
    ('Caixa da Sorte da Black Friday', 'máquina caça-níqueis da Black Friday'),
    ('Kara Cuma Şans Kutusu', 'Kara Cuma slot makinesi'),
    ('กล่องนำโชคแบล็กฟรายเดย์', 'สล็อตแมชชีนแบล็กฟรายเดย์'),
)


def source_rows(path, ids, fields):
    original = path.read_bytes()
    lines = original.decode('utf-8-sig').splitlines(keepends=True)
    header = list(csv.reader(io.StringIO(original.decode('utf-8-sig')), delimiter='\t'))[5]
    indexes = [header.index(field) for field in fields]
    changed = set()
    for pos in range(len(lines)):
        line = lines[pos]
        values = line.rstrip('\r\n').split('\t')
        if values[0] not in ids:
            continue
        for index in indexes:
            assert values[index].count('黑五福箱') == 1, (path, values[0], fields)
            values[index] = values[index].replace('黑五福箱', '黑五老虎机')
        changed.add(values[0])
        lines[pos] = '\t'.join(values) + ('\r\n' if line.endswith('\r\n') else '\n')
    assert changed == ids, (path, changed, ids)
    return ''.join(lines).encode('utf-8')


def localized_rows(path):
    target = ({f'TXT_PlayerTitle_ObtainDesc_{v}' for v in TITLE_IDS}
              | {f'TXT_Item_ObtainTips_{v}' for v in ITEM_IDS}
              | {f'TXT_Item_Desc_{v}' for v in ITEM_IDS})
    seen = set()
    output = []
    original_lines = path.read_bytes().decode('utf-8-sig').splitlines(keepends=True)
    for line in original_lines:
        values = line.rstrip('\r\n').split('\t')
        keys = values[0].split('|')
        selected = [key for key in keys if key in target]
        if not selected:
            output.append(line)
            continue
        assert not (set(selected) & seen), selected
        seen.update(selected)
        untouched = [key for key in keys if key not in target]
        newline = '\r\n' if line.endswith('\r\n') else '\n'
        if untouched:
            output.append('\t'.join(['|'.join(untouched)] + values[1:]) + newline)
        values[0] = '|'.join(selected)
        for index, (old, new) in enumerate(SOURCE_TERMS, 3):
            assert values[index].count(old) == 1, (selected, index, old, values[index])
            values[index] = values[index].replace(old, new)
        output.append('\t'.join(values) + newline)
    assert seen == target, (seen, target)
    return ''.join(output).encode('utf-8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    base = args.repo / 'gdconfig' / 'tsv'
    title = base / 'PlayerTitle__PlayerTitle.tsv'
    item = base / 'Item__Item.tsv'
    text = base / 'i18n' / 'Text__Text.tsv'
    pending = {
        title: source_rows(title, TITLE_IDS, ['ObtainDesc']),
        item: source_rows(item, ITEM_IDS, ['Desc', 'ObtainTips']),
        text: localized_rows(text),
    }
    for path, updated in pending.items():
        print(json.dumps({'path': str(path), 'bytes_before': path.stat().st_size,
                          'bytes_after': len(updated), 'apply': args.apply}, ensure_ascii=False))
    if args.apply:
        for path, updated in pending.items():
            path.write_bytes(updated)


if __name__ == '__main__':
    main()

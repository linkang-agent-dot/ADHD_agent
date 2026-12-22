"""Apply the user's three-round schema, preserving all existing raw TSV cells."""
import csv
import io
from pathlib import Path

work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
def header(path):
    text = path.read_text(encoding='utf-8')
    reader = csv.reader(io.StringIO(text), delimiter='\t')
    rows, ends = [], []
    for _ in range(6):
        rows.append(next(reader)); ends.append(reader.line_num - 1)
    return text.splitlines(), rows, ends

book = work / 'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv'
lines, heads, ends = header(book)
col = heads[5].index('PrestigeMaxRounds')
description = lines[ends[3]].split('\t')
description[-2] = '含首轮的总轮数；默认3，11-20用户定，仍可配置'
lines[ends[3]] = '\t'.join(description)
for index in range(ends[-1] + 1, len(lines)):
    if not lines[index].strip(): continue
    values = lines[index].split('\t')
    values[col] = '3'
    lines[index] = '\t'.join(values)
book.write_bytes(('\n'.join(lines) + '\n').encode('utf-8'))

group = work / 'gdconfig/tsv/CardGallaryGroup__CardGallaryGroup.tsv'
lines, heads, ends = header(group)
extra = ['cs', 'int[]', '', '第3轮起页奖GID列表：索引0=第3轮；奖励待用户定。第2轮仍读RewardsFollow', '第3轮起页奖', 'RewardsFollowExtra']
if 'RewardsFollowExtra' not in heads[5]:
    for index, end in enumerate(ends): lines[end] += '\t' + extra[index]
    for index in range(ends[-1] + 1, len(lines)):
        if lines[index].strip(): lines[index] += '\t[]'
    group.write_bytes(('\n'.join(lines) + '\n').encode('utf-8'))
print('User confirmed total 3 rounds; every switch remains off. R2=RewardsFollow, R3+=RewardsFollowExtra[round-3].')

actv = work / 'gdconfig/tsv/ActvOnline__ActvOnline.tsv'
lines, heads, ends = header(actv)
for line in lines[ends[-1] + 1:]:
    values = line.split('\t')
    if values[0] in ['106113', '106911']:
        print('AO', dict(zip(heads[5], values)))

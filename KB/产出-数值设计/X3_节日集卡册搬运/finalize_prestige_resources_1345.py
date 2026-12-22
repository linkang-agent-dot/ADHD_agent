from pathlib import Path
import json,csv,io
root=Path(__file__).parent;out=root/'续册开发_20261120/定案_1345'
mapping=json.loads((out/'资源配置映射.json').read_text(encoding='utf-8'))
gid=mapping['book_resource_gid']
for name in ['cardbook-prestige-20261120','cardbook-prestige-master-20261120']:
    work=Path(r'D:\X3Worktrees')/name
    p=work/'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv'
    raw=p.read_bytes();lines=raw.decode('utf-8').splitlines(keepends=True);h=list(csv.reader(io.StringIO(raw.decode('utf-8')),delimiter='\t'))[5]
    i=next(i for i,l in enumerate(lines) if l.startswith('1081002\t'))
    row=lines[i].rstrip('\r\n').split('\t');assert row[h.index('PrestigeBookRewards')]=='[]'
    row[h.index('PrestigeBookRewards')]=f'[{gid},{gid}]'
    ending='\r\n' if lines[i].endswith('\r\n') else '\n';lines[i]='\t'.join(row)+ending
    p.write_bytes(''.join(lines).encode('utf-8'))
    p=work/'gdconfig/tsv/Reward__Reward.tsv';raw=p.read_bytes()
    old='黑五续册R2/R3同2R-整本资源-新家具待用户定-未绑定'.encode('utf-8')
    assert raw.count(old)==4;p.write_bytes(raw.replace(old,'黑五续册R2/R3同2R-整本资源-用户确认本轮无家具'.encode('utf-8')))
mapping['book_binding']=[gid,gid];mapping['pending']='None for numeric amount; enable/deploy still requires approval'
mapping['furniture_decision']='User confirmed in this session: no new furniture this release; later whole-book prizes resources only'
(out/'资源配置映射.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
p=root/'续册开发_20261120/CURRENT_TASK.md';s=p.read_text(encoding='utf-8')
s=s.replace('新增家具待用户从候选挑','本会话用户追认更新：本轮不做新家具，只资源')
s=s.replace('家具未定之前册奖绑定保持[]，拒绝开启不完整续轮','册奖已绑定[826188,826188]；只资源，无家具/铭牌')
p.write_text(s,encoding='utf-8')
print('Both branches: R2/R3 book reward bound to',gid,'switch0 preserved')

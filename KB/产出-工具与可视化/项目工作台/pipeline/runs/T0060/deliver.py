from pathlib import Path
import json
r=Path(__file__).parent
out=r/'返工'/'C060.md'
assert out.stat().st_size>500
links=[dict(name='Draft !7966',url='https://git.tap4fun.com/x3/x3-project/-/merge_requests/7966'),dict(name='流水线 #95816',url='https://git.tap4fun.com/x3/x3-project/-/pipelines/95816')]
obj=dict(result='pass',summary='无阻塞\nliyinghe 在 master 6374ca81 新增预览图 40，dev_festival 尚未同步，未见合并删行。上一轮只补白名单，本轮补齐 Display、Path、PNG 和原 meta，单键检查从 1 项未就绪降至 0，已推到 !7966，未合入 https://git.tap4fun.com/x3/x3-project/-/merge_requests/7966 。流水线 #95816 成功，未实机验收，请审查复核，合入后复查 tri_guard，#0 是占位，无需重跑。',artifact=str(out),shots=[],links=links)
mem=r.parents[1]/'bots/ci/MEMORY.md'
line='2026-12-22 C060 C060-01 白名单返工需在源分支提交上用 X3_CLIENT_REPO 指向独立工作树跑 x3_dk_registry_check.py --ref 提交号，确认 Display、Path、GUID 与实体均就绪，不能只比白名单。'
try:
 if line not in mem.read_text('utf-8-sig'):
  with mem.open('a',encoding='utf8') as file:file.write('\n'+line+'\n')
except OSError:obj['memory']=[line]
file=r/'handoff.json'
file.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print(file.read_text('utf8'))

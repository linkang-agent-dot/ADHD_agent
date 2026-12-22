from snapshot import Snapshot,ROOT
import json,re
s=Snapshot('df');d=json.loads((ROOT/'dependencies_df.json').read_text(encoding='utf-8'));out={}
for g in ['985358949ca17e3419f7af9bebbd7bd5','7291f8f9485e9a845ae3c1c46a963e65','4dd239c67e4ea904cb55d583983d5576']:
 r=d['unresolved'][g][0];t=s.text(r['source']);lines=t.splitlines();i=r['line']-1;start=t.rfind('--- !u!',0,sum(len(l)+1 for l in lines[:i]));block=t[start:];end=block.find('\n--- !u!',2);block=block if end<0 else block[:end];fields=[l.strip() for l in block.splitlines() if any(x in l for x in ['m_RenderMode:','m_Mesh:', '_Dissolution','m_Shader:','m_ValidKeywords:'])];out[g]=r|{'renderer_fields':fields};print(g,fields)
(ROOT/'unresolved_context.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');s.close()

"""Fix the proven short-palette index bug only in a new own encoding input."""
import json,os,shutil,hashlib
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof=E/'编码诊断/29201363/原帧调色板长度证据.json';assert read(proof)['root_cause_confirmed']
source=E/'导出输入/ss_back_encode_own_zero1363_diag';out=E/'导出输入/ss_back_encode_own_zero1363_palettefixed';assert not out.exists();shutil.copytree(source,out,copy_function=os.link);shutil.copyfile(proof,out/'palette_padding_source_proof.json')
p=out/'original_gif_codec.py';s=p.read_text(encoding='utf-8');old='data=palette.getpalette()[:765]+list(bg);palette.putpalette(data)';assert s.count(old)==1
s=s.replace(old,'data=palette.getpalette()[:765];palette_bytes_before_padding=len(data);data=data+[0]*(765-len(data))+list(bg);assert len(data)==768;palette.putpalette(data)')
old="'native_exact_background_mask_forced_to_palette_index':255}";assert s.count(old)==1;s=s.replace(old,"'native_exact_background_mask_forced_to_palette_index':255,'palette_bytes_before_padding':palette_bytes_before_padding,'exact_palette_background_index':255}")
compile(s,str(p),'exec');temp=p.with_suffix('.py.new');temp.write_text(s,encoding='utf-8');os.replace(temp,p)
p=out/'encode.py';s=p.read_text(encoding='utf-8');old="(dest/'record.json').write_text";assert s.count(old)==1
s=s.replace(old,"record['GIF_short_palette_fix']={'proof_sha256':sha(Path('palette_padding_source_proof.json')),'scope':'Pad absent palette entries before native background at index255. Original PNGs/timing unchanged; exact decoded10ms timeline guard retained.'}\n  "+old)
compile(s,str(p),'exec');temp=p.with_suffix('.py.new');temp.write_text(s,encoding='utf-8');os.replace(temp,p)
takeover=D/'后处理接管_原批own_zero1363_palettefixed.json';assert not takeover.exists();takeover.write_text(json.dumps(dict(original_batch='own_zero1363_palettefixed',native_job='20261120-083731-ed302d',native_input=str(E/'原生输入/ss_back_zero5b_r10'),ids=['29201363'],postprocessing_owner='01a1f32a',policy='Fix proven sparse-palette background indexing in a new encode input; retain old failed GIF and original source PNGs/timing. Actual GIF review still required.'),ensure_ascii=False,indent=2),encoding='utf-8');print(out)

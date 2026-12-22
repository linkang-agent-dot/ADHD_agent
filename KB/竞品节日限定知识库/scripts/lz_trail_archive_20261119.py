"""Archive the reviewed trail candidates; never promote them to leader accepted."""
import json,hashlib
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/LastZ_20261119'
OUT=ROOT/'地痕补渲_基准直线'
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\lastz\march_motion\native_20261119')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 d=read(OUT/'交付清单.json');rows=d['records'];assert d['count']==11 and len(rows)==11
 assert {r['id'] for r in rows}=={'50002','50003','50004','50006','50007','50008','50010','50011','50012','50014','50015'}
 for r in rows:
  assert sha(Path(r['gif']))==r['gif_sha256']
  assert sha(Path(r['render_evidence']))==r['render_evidence_sha256']
  assert r['decoded_timeline_matches_rendered_quantized_frames'] and r['all_alpha_bounds_inside_canvas'] and r['trail_distinct_phase_images']==10
  assert r['frames']%r['body_original_cycle_frames']==0 and r['frames']%10==0
  assert r['leader_accepted'] is False
 f=read(ROOT/'交付冻结.json');assert len(f['records'])==15 and all(sha(Path(r['path']))==r['sha256'] for r in f['records'])
 s4=read(ROOT/'S4恐龙3款/leader验收_1803.json');assert len(s4['ids'])==3 and s4['library_accepted']
 report={'updated_at':datetime.now().astimezone().isoformat(),'status':'PASS for scoped offline reference candidate; leader acceptance pending','count':11,'combined_frames':sum(r['frames'] for r in rows),'MiB':round(sum(r['gif_bytes'] for r in rows)/2**20,2),'timeline_source':'Fresh encoder asserted every decoded 10ms slice equals quantized composite frames','all_source_pass_alpha_bounds_inside_canvas':True,'native_trail_phases_distinct':10,'original_15_gif_sha_unchanged':True,'s4_leader_1803_accepted_count':3,'visual_review':{'all_11_first_and_middle_sheet':'Reviewed: complete subjects and two visible trailing marks, faded tail, clean background','50002_ten_phase_sheet':'Reviewed all ten UV phases; no static icon substitution','full_cycle_contact_sheets':'Included for leader; not claiming every new contact sheet was visually reviewed'},'scope_limit':'source-reference .9 straight steady march; analytical ribbon and ground/body compositing; not original Unity TrailRenderer execution or actual live path','leader_accepted':False,'website_modified':False,'gif_sha256':{r['id']:r['gif_sha256'] for r in rows}}
 write(OUT/'验收结果.json',report)
 p=OUT/'README.md';text=p.read_text(encoding='utf-8')
 if '## 冷启动复用' not in text:
  text+='\n## 冷启动复用\n\n当前产物为CURRENT候选，leader未验收；原15款主体接库与S4三款18:03通过各自独立记账。早期“没有补成地痕GIF/必须先取得实时路径”的结论已被本目录的明确基准场景替代；并未取得真机路径。\n\n源码：native_20261119/effects_source/trails.json；原WorldTroop.lua反汇编1174～1214（time与切组）、2758～2766（GetSpeed）、原UberFX 0000.glsl（UV与premultiplied输出）。Trail alignment=View，宽度为原world宽度，解析网格朝当前固定相机，非改成地面TransformZ对齐。\n\n脚本在KB/scripts：lz_trail_reference_20261119.py以Blender -b -t 2 --python运行，参数--后可指定50002或精确model；输出D盘trail_reference_r1。lz_trail_delivery_20261119.py编码并写本目录，lz_trail_archive_20261119.py复核与归档。一次只跑1个自有Blender，RAM≥3GiB、D盘≥5GiB。原renderer默认入口/原帧目录不变。\n\n换款只换原ID、world根及原Trail/Material引用；运行时选组与time公式复用。不同shader关键词/UV速度必须重新核分支，不能把11款共用无关键词材质直接套50016。主体周期与UV周期分别取最小公倍数；背景浅灰只为可见性，原材质颜色/Alpha未增强。\n'
  p.write_text(text,encoding='utf-8')
 particle=read(C/'effects_source/particles/50016.json');assert particle['count']==41
 write(ROOT/'50016_粒子本轮卡点.json',{'at':report['updated_at'],'id':'50016','status':'原源齐 / 效果仍待补','count':41,'source':str(C/'effects_source/particles/50016.json'),'source_sha256':sha(C/'effects_source/particles/50016.json'),'original_renderer_modes':[0,1,2,4],'materials':len(particle['materials']),'texture_bindings':sum(len(m['textures']) for m in particle['materials'].values()),'reason':'当前离线求值器只实现原骨骼、原网格及本批单一尾迹shader分支；未实现原PS emission/shape/random/noise/velocity/UV及四种renderer-mode宿主。原客户端唯一重试仍Loading。不是资源缺，未用AI或静态光片替代。','required_next':'有可运行原ParticleSystem宿主后完整载入world prefab并保留原材质/41PS；按原run连续记录。当前窗口不另开共享Unity、不再重试AWM、不下载新APK。','new_particle_gif_count':0})
 (ROOT/'续做_地痕候选_最新交接.md').write_text('# Last Z续做最新交接\n\n接手人关心：11款地痕已形成可审GIF候选；S4三款已通过；50016粒子仍缺。\n\n[S4验收](S4恐龙3款/leader验收_1803.json)：40005/40006/40007，type_gain10，非默认 B，是否在售未证。\n\n[地痕候选](地痕补渲_基准直线/README.md)：11款/3420帧/118.32MiB，原run与原UV共同周期3～18秒，原30fps。全11首中帧已看，主体/双痕完整，渐隐可辨。逐款编码时间轴、全源Alpha边界、十相位变化PASS；详验收结果.json。原15GIF新鲜SHA核实不变。请leader按0.9基准直线、解析尾迹/分层合成的限定验收，未自动抹掉原缺口。网页仅夜班01a1ef08写。\n\n[50016卡点](50016_粒子本轮卡点.json)：41原PS/13材质/18贴图绑定已齐；现离线求值器没有完整原PS宿主，四种模式与随机/发射/Noise/UV等不能拿骨骼run冒充。原客户端唯一AWM重试仍Loading，包已卸、设备已归还。继续标原粒子41待补；不是原资源缺。\n\n下一家已向leader报P&S：[只读摸底](下一家_P&S_只读摸底.json)，默认原walk有完整has_dynamic正证据，65非默认有代码链但原walk集未定位。未新增P&S成品，不拿UI图标替代，DW仍由夜班独占。\n\n本文件与地痕目录覆盖早期续做_20261119_1757_交接.md的“无地痕GIF/需先批准基准路径”状态；早期文件保留作历史。原Lua GetSpeed有MarchInfo时直接用speed，TileSize仅无数据fallback，因此可构造明确基准场景，不需伪称实测路径。\n',encoding='utf-8')
 print(json.dumps(report,ensure_ascii=False)[:1800])
if __name__=='__main__':main()

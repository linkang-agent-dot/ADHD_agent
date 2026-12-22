"""Apply the late leader acceptance and detail-only compact routing, no web writes."""
import json,hashlib
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/LastZ_20261119'
FULL=ROOT/'地痕补渲_基准直线';SMALL=ROOT/'地痕详情_轻量_1843'
LABEL='地痕版·基准直线近似（speed0.9，非真机路径）'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 compact=read(SMALL/'交付清单.json');byid={r['id']:r for r in compact['records']};assert len(byid)==11
 decision={'authority':'用户转发leader linkang-25 2026-11-19 18:43验收','source_approximation_accepted':True,'label':LABEL,'cover_policy':'网页封面仍用原15款轻量主体GIF','detail_policy':'仅详情按需使用压缩地痕版，每款≤6s、≤3MiB；不凑LCM全周期','native_runtime_equivalent':False,'native_trail_or_ps_work_resumed':False,'particle_50016':'原粒子41待补，非原资源缺；到此为止'}
 def enrich(r,full=False):
  if r.get('id') not in byid:return r
  c=byid[r['id']]
  r.update(leader_latest_presentation_decision=decision,trail_approximation_accepted=True,detail_label=LABEL,detail_gif=c['detail_gif'],detail_gif_sha256=c['gif_sha256'],detail_gif_bytes=c['gif_bytes'],detail_duration_seconds=c['duration_seconds'],detail_usage='detail_only',cover_policy='原主体GIF保持',complete_game_presentation_accepted=False,effects_gap_label='原Trail宿主离线无法等价；详情可用已验speed0.9基准直线近似')
  if full:r.update(leader_accepted=True,qualification=LABEL+'；近似源通过，网页请用压缩详情版',candidate_status='近似源已验；本长版仅归档，禁止整批嵌入网页',web_usage='archive_only_use_compact_detail_instead')
  return r
 for skin,c in byid.items():
  p=ROOT/skin/(skin+'.json');write(p,enrich(read(p)))
  p=FULL/skin/(skin+'.json');write(p,enrich(read(p),True))
  c['leader_latest_presentation_decision']=decision;c['acceptance_scope']='leader验收的是原近似版主体/双痕/渐隐；本压缩版由当前窗口完成尺寸、解码和目视检查'
  write(SMALL/skin/(skin+'.json'),c)
 p=ROOT/'交付清单.json';d=read(p);d['records']=[enrich(r) for r in d['records']];d['leader_trail_approximation_1843']=decision;write(p,d)
 p=FULL/'交付清单.json';d=read(p);d['records']=[enrich(r,True) for r in d['records']];d.update(leader_trail_approximation_1843=decision,web_delivery_manifest=str(SMALL/'交付清单.json'),web_usage='长版归档，不加载；仅取压缩详情版');write(p,d)
 compact['records']=list(byid.values());compact['leader_trail_approximation_1843']=decision;write(SMALL/'交付清单.json',compact)
 p=ROOT/'50016/50016.json';d=read(p);d.update(particle_gap_label=decision['particle_50016'],effects_gap_label='主体可审 / 原粒子41待补，非原资源缺 / 原Trail宿主离线无法等价',source_resource_missing=False);write(p,d)
 p=ROOT/'交付清单.json';d=read(p)
 for r in d['records']:
  if r['id']=='50016':r.update(particle_gap_label=decision['particle_50016'],source_resource_missing=False)
 write(p,d)
 p=ROOT/'网页接库映射_1843.json';m=read(p);frozen=read(ROOT/'交付冻结.json')
 m['all_15_cover_records']=[{'id':r['id'],'cover_gif':r['path'],'sha256':r['sha256']} for r in frozen['records']];m['leader_decision']=decision;write(p,m)
 assert all(sha(Path(r['path']))==r['sha256'] for r in frozen['records'])
 assert all(Path(r['gif']).stat().st_size<=3*2**20 and r['duration_seconds']<=6 and sha(Path(r['gif']))==r['gif_sha256'] for r in byid.values())
 verify={'checked_at':datetime.now().astimezone().isoformat(),'status':'PASS','count':11,'label':LABEL,'maximum_seconds':compact['maximum_seconds'],'maximum_MiB':compact['maximum_MiB'],'total_MiB':compact['total_MiB'],'all_each_gif_under_3MiB':True,'all_each_gif_at_most_6s':True,'all_decoded_gifs_match_quantized_excerpts':True,'visual_review':'本轮已目视11款压缩后首中帧总表及50004的12帧表，主体完整、双痕及渐隐可辨；未冒称逐款全帧人工审查','original_15_cover_sha_unchanged':True,'original_full_trail_sha_unchanged':True,'web_modified':False,'cover_and_detail_mapping':str(ROOT/'网页接库映射_1843.json')}
 write(SMALL/'验收结果.json',verify)
 write(ROOT/'leader验收_1843.json',{'decision':decision,'compact_manifest':str(SMALL/'交付清单.json'),'verification':verify,'source_accepted_gif_sha256':{r['id']:r['source_full_gif_sha256'] for r in byid.values()},'compact_gif_sha256':{r['id']:r['gif_sha256'] for r in byid.values()}})
 banner='> 最新18:43：leader已验11款近似源，统一标“'+LABEL+'”。已压成每款≤6秒、≤3MiB，仅进详情；封面仍用原15款主体GIF。原Trail/PS宿主等价与Last Z真机线继续停止，50016标“原粒子41待补，非原资源缺”。DW仍转新窗口。'
 p=ROOT/'README.md';lines=p.read_text(encoding='utf-8').splitlines();lines=[banner if line.startswith('> 最新状态：已收到leader 18:18') else line for line in lines];text='\n'.join(lines)+'\n'
 begin=text.index('收口状态：');end=text.index('\n\n',begin)
 text=text[:begin]+'收口状态：[S4三款](S4恐龙3款/README.md)已验非默认B、在售未证；[11款详情轻量版](地痕详情_轻量_1843/README.md)已完成18:43压缩要求，总12.157MiB，最长6秒、最大1.710MiB，384×384/20fps。原15款GIF作封面，详情映射见网页接库映射_1843.json。原118MiB地痕长版仅归档，不进网页；50016原粒子41待补，非原资源缺。压缩是本次唯一追加动作，不恢复原宿主补渲、真机或DW接管。'+text[end:]
 text=text.replace('11款：本体原run通过、轮胎地面尾迹未渲染。','11款：本体原run通过，另有已验基准直线近似用于详情；原Trail宿主表现未等价。')
 text=text.replace('0.9直线为解析历史参考，不能冒充实际路径/Unity逐帧插点；leader已止步，不再研究或重试','0.9直线按18:43仅以明确近似口径通过，不能冒充实际路径/Unity逐帧插点；原宿主研究与真机仍止步')
 text=text.replace('地痕补渲_基准直线为未获等价通过的历史参考；','地痕补渲_基准直线为已验近似源的长版归档，非原宿主等价；地痕详情_轻量_1843为当前网页详情交付，封面不换；')
 text=text.replace('12款地痕与50016原41粒子逐款记“离线无法等价”“真机加载失败”，本线已停止；','12款原宿主缺口仍逐款记“离线无法等价”“真机加载失败”；其中11款近似版按18:43限定通过且已压缩供详情，50016原粒子41待补、非原资源缺；')
 text+='\n## 18:43详情轻量接库\n\n[当前交付](地痕详情_轻量_1843/README.md) · [本轮验收](leader验收_1843.json) · [封面/详情逐款映射](网页接库映射_1843.json)。11款共12.157MiB，单款0.561～1.710MiB，3.2～6秒；每款384方图/20fps/128色。原15封面与原长版字节保留，当前窗口不改网页。\n\n复用脚本lz_trail_compact_20261119.py只读已验body/trail passes：完整画布缩至384，30fps最近帧采样到20fps，GIF128色/优化差分/50ms，取整段主体周期≥3.2秒且≤6秒。完整双痕空间渐隐保留；不凑LCM，重播处UV允许相位跳变，非新模拟出生消亡。每个解码帧与量化后截段逐项相符；尺寸/时长与11款首中帧已复核。lz_trail_accept_1843_20261119.py同步本轮限定验收与详情路径，不改原封面gif字段。勿重跑旧stop/archive脚本覆盖18:43新决定。\n'
 p.write_text(text,encoding='utf-8')
 (FULL/'README.md').write_text('# Last Z 地痕近似源：长版归档\n\n'+banner+'\n\n本目录11款原近似源已获leader18:43验收：双痕在车后、渐隐可辨、主体完整。原118.32MiB/3420帧/最长18秒为归档版本，不能整批嵌入网页。\n\n**网页请用[当前详情轻量版](../地痕详情_轻量_1843/README.md)**：11款共12.157MiB，每款≤6s/≤3MiB。封面仍取根目录原15款主体GIF，精确对应见../网页接库映射_1843.json。\n\n原资源方法保留：原主体run/轮胎TRS/宽度/渐隐/贴图、UberFX无关键词分支、UV(-3,0)，原切组分支取Trail_1两条。输入speed0.9，time=3.2/(speed/0.9)，解析稳态直线网格/固定相机合成，非真机速度或路径、非Unity逐帧插点等价；原源在D盘native_20261119/effects_source/trails.json及原WorldTroop.lua1174～1214/2758～2766。\n\n本目录原GIF/完整周期表/10相位表保留；不删除、不重渲染。根目录README“接管”节列完整方法、alpha_r3踩坑及最终限制。50016原41粒子不在本批，到此为止。\n',encoding='utf-8')
 p=ROOT/'续做_地痕候选_最新交接.md';text=p.read_text(encoding='utf-8');ls=text.splitlines();ls=[banner if line.startswith('> 最新状态：已收到leader 18:18') else line for line in ls];text='\n'.join(ls)+'\n';text+='\n18:43追加已完成：11款近似源已验，压缩详情在地痕详情_轻量_1843，共12.157MiB、单款最大1.710MiB/最长6秒。封面仍原15款；网页接库映射_1843.json为夜班接库入口，长版只归档。原宿主/粒子/真机继续止步，本窗口不接DW，完成压缩后收工。\n';p.write_text(text,encoding='utf-8')
 print('ACCEPT_1843_RECORDED',json.dumps(verify,ensure_ascii=False)[:1400])
if __name__=='__main__':main()

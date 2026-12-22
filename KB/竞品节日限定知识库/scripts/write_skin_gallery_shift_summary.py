"""Write a current, evidence-bound night-shift handoff after a gallery acceptance."""
import argparse,json,shutil
from datetime import datetime,timedelta
from pathlib import Path
from gallery_external_media import sha

ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
SESSION='01a1ef08-691e-78f2-a20e-5c4421016f27'
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--receipt',type=Path,required=True);args=ap.parse_args()
    r=read(args.receipt);assert r['result']=='PASS' and r['gui']['finish']['passed'] and r['gui']['complete']['passed']
    page=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html');assert sha(page)==r['page_sha256']
    matrix_path=ART/'核心三类_进度矩阵_20261119.json';matrix=read(matrix_path)
    queue_path=ART/'网页接库_待接队列_20261119.json';queue=read(queue_path)
    policy=read(ART/'网页接库_批验收节奏_20261119.json');half_path=Path(read(ART/'LW后半154_当前封面清单_20261120.json')['coverage_receipt']);half=read(half_path)
    totals={c:sum(v['resource_gif_appearances'] for v in matrix['matrix'] if v['category']==c) for c in ['city','march_skin','march_fx']}
    assert totals==r['resource_gif_appearance_totals']
    now=datetime.now().astimezone();base=ART/('夜班总结_'+now.strftime('%Y%m%d')+'_01a1ef08')
    proof={'schema':'skin_gallery_shift_summary_v1','as_of':now.isoformat(),'session':SESSION,'result':'CURRENT_ACCEPTED_SNAPSHOT',
           'latest_receipt':str(args.receipt),'latest_receipt_sha256':sha(args.receipt),'page_sha256':sha(page),
           'matrix_source':str(matrix_path),'matrix_sha256':sha(matrix_path),'matrix_snapshot':matrix,
           'queue_source':str(queue_path),'queue_sha256':sha(queue_path),'queue_snapshot':queue,
           'resource_gif_totals':totals,'free_GiB':{d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in ['C','D','E']}}
    if base.with_suffix('.json').exists():assert read(base.with_suffix('.json'))['session']==SESSION
    base.with_suffix('.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
    rows=[]
    for game in matrix['games']:
        values={v['category']:v for v in matrix['matrix'] if v['game']==game};a,b,c=[values[k] for k in ['city','march_skin','march_fx']]
        rows.append(f"|{game}|{a['source_configurations']} / {b['eligible_source_configurations']} / {c['source_configurations']}|{a['resource_gif_appearances']} / {b['resource_gif_appearances']} / {c['resource_gif_appearances']}|{a['verified_static_appearances']}|{b['default_example_appearances']}|")
    perf=r['performance'];free=proof['free_GiB'];blocked=half['excluded_blocked'];date0=(now-timedelta(days=1)).strftime('%m-%d');date1=now.strftime('%m-%d')
    text=f'''# {date0}至{date1}夜班网页接库总结（截至{now:%Y-%m-%d %H:%M}）

完成：核心三类资源GIF累计 **A{totals['city']} / B{totals['march_skin']} / C{totals['march_fx']}**；主城合格静图另计{r['verified_static_configurations']}配置／{r['verified_static_appearances']}外观。已批待接{queue['approved_pending_keys']}key。最新批本地／线上验收与GUI{r['gui_views']}状态finish/complete通过。[图库](https://demo.tap4fun.com/gamelab-skin-library_c201/) · [最新机器回执]({args.receipt.name}) · [本总结数据快照]({base.with_suffix('.json').name})。

网页已完成媒体懒加载、详情按需读取、元数据分片及同域媒体分卷；原站旧媒体和E盘归档保留。主体{perf[0]['main_resource_body_bytes']/1e6:.2f}MB，冷首屏桌面{perf[0]['cold_first_screen_seconds']}秒、390px {perf[1]['cold_first_screen_seconds']}秒。实测环境为隔离Chromium、登录/剪贴板stub、无带宽限速。主站入口及公司登录设置保持。

按游戏盘点（A主城皮肤／B行军皮肤／C行军特效）：

|游戏|原配置A / 非默认B / C|合格GIF外观A / B / C|A合格静图外观|默认B样例外观，单列|
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

配置分母含同外观多配置；GIF和静图按外观去重，默认行军样例单列。来源为本总结JSON内冻结的进度矩阵。

未完成：八款竞品三类全部收齐的游戏数为{matrix['completed_games']}；C行军特效当前合格GIF为{totals['march_fx']}，其余缺口见上表和矩阵。LW后半已验{half['accepted_appearances']}/{half['source_universe']}，仍有{blocked}条阻塞，[当前覆盖与阻塞清单]({half_path.name})。其他待审候选保留在[接库队列](网页接库_待接队列_20261119.json)，按新明确批准继续接；源产出与网页上线分账。

口径与风险点：手动片段标「原片段手动触发展示·非地图默认自动循环」，保存原字段/片段引用/SHA；源禁用Simple保持禁用与零时钟，仅计获批Timeline/PS。指定及源自带小主体警告保留。仅按原冻结manifest、精确ID和媒体SHA接库，原客户端参考与原资源还原分清来源，已有LA实拍参考仍36段。

下一步：本窗继续负责网页接库与批验，生产由各来源窗口负责；下次第3批或{policy['next_full_web_regression_due_at']}先到跑全站回归。当前基线后{policy['published_batches_since_full_regression']}批，没有后台调度。维护入口：[总接管](原资源动态还原_接管.md)、[媒体分卷](图库媒体分卷_接管_20261120.md)、[元数据分片](图库元数据分片_交付与接管_20261120.md)。

收口磁盘：C余{free['C']}GiB、D余{free['D']}GiB、E余{free['E']}GiB。本次接库设备0、渲染0、删除0。总结按实际时间写入；后续获批批次完成后可用`write_skin_gallery_shift_summary.py --receipt <最新已验回执>`更新当前快照。
'''
    city_effects=[row for row in matrix['matrix'] if row['category']=='city_fx']
    if city_effects:
        d_done=sum(row['verified_appearances'] for row in city_effects);d_sources=sum(row['source_configurations'] for row in city_effects);d_refs=sum(row['client_reference_configurations'] for row in city_effects)
        text=text.replace('核心三类资源GIF累计','A/B/C资源GIF累计')
        text+=f'\nD主城特效现为并列第四类：合格{d_done}款／当前来源{d_sources}条，实拍参考{d_refs}条另计；原表、公开参考、默认／无特效分账，未取到的游戏缺口为未知。[D核查与派工清单](D主城特效_核查与补齐清单_20261120.md)。\n'
        proof['city_effect_progress']=city_effects;proof['D_reference_count']=d_refs
        base.with_suffix('.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
    base.with_suffix('.md').write_text(text,encoding='utf-8')
    print(json.dumps({'result':'PASS','summary':str(base.with_suffix('.md')),'totals':totals,'approved_pending':queue['approved_pending_keys']},ensure_ascii=False))

if __name__=='__main__':main()

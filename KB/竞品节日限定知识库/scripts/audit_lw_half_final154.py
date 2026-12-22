"""Reconcile the five approval batches against154 accepted and18 excluded source IDs."""
import argparse,json
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
from core_appearance_scope import compliant,verified_motion
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';E=A/'网页验收_LW后半最后37_20261120';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
def read(p):
    assert p.is_file(),p
    return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--freeze-blockers',action='store_true');args=ap.parse_args()
    if args.freeze_blockers:
        source=A/'交付暂存/A主城_20261119/LW_后半_01a1f316/阻塞清单.json';raw=source.read_bytes();d=json.loads(raw);assert len(d['records'])==18;path=E/'inputs'/('blocked_'+sha(source)+'.json');path.write_bytes(raw)
        write(E/'blocked_snapshot.json',{'snapshot':str(path),'sha256':sha(path),'source':str(source),'ids':[r['id'] for r in d['records']]});print('{"result":"PASS","frozen_blocked":18}');return
    last_receipt=A/'LW后半最后37_线上交付_20261120.json';last=read(last_receipt);assert last['result']=='PASS' and last['gui']['complete']['passed']
    scope=read(E/'approved_scope.json');master=read(Path(scope['source_manifest_snapshot']));approved={r['key'] for r in master['records']};assert len(approved)==154
    blockers=read(E/'blocked_snapshot.json');blocked=read(Path(blockers['snapshot']))['records'];assert sha(Path(blockers['snapshot']))==blockers['sha256'];blocked_keys={'last_war-skin-'+r['id'] for r in blocked};assert len(blocked_keys)==18 and not approved&blocked_keys
    packets=[('网页验收_LW后半明确8_20261120',8),('网页验收_LW后半第2批20_20261120',20),('网页验收_LW后半第3批20_20261120',20),('网页验收_LW新增13_20261120',13),('网页验收_LW第3批33_20261120',33),('网页验收_LW后半第4批23_20261120',23),('网页验收_LW后半最后37_20261120',37)]
    all_actions={};sources=[]
    for folder,n in packets:
        p=A/folder/'attachment.json';d=read(p);assert d['result']=='PASS' and d['applied'] and len(d['actions'])==n
        assert not set(d['keys'])&set(all_actions)
        all_actions.update({r['key']:r for r in d['actions']});sources.append({'path':str(p),'sha256':sha(p),'count':n,'manifest':d['immutable_manifest']})
    assert set(all_actions)==approved
    assert approved|blocked_keys=={'last_war-skin-'+str(i) for i in range(16146,16318)}
    records={r['key']:r for r in read(A/'八款游戏皮肤索引.json')['records']};warnings={};verified=[]
    for key,action in all_actions.items():
        row=records[key];image=row['preview_image'];proof=row['original_world_proof'];assert compliant(row) and verified_motion(row) and proof['leader_approved'] and proof['accepted_native_display_interval']
        assert row['native_resource_key']==action['root'] and image['sha256']==action['cover']['sha256'] and image['quality_warning']==action['quality_warning']
        source=proof['source_manifest'];assert sha(Path(source['path']))==source['sha256']
        assert 0<action['cover']['duration_ms']<=6000 and action['cover']['bytes']<=3*2**20
        if action['quality_warning']:warnings[key]=action['quality_warning']
        verified.append({'key':key,'name':row['name'],'root':action['root'],'cover_sha256':image['sha256'],'source_manifest_sha256':source['sha256'],'quality_warning':action['quality_warning']})
    assert len({v['root'] for v in verified})==154
    assert {k.rsplit('-',1)[-1] for k in warnings}=={'16184','16189','16215','16255','16309'}
    assert all(not compliant(records[k]) for k in blocked_keys),'Excluded source IDs must not count as accepted'
    policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==0 and policy['last_full_web_regression_page_sha256']==last['page_sha256']
    report={'result':'PASS','at':datetime.now().astimezone().isoformat(),'url':last['url'],'accepted_configurations':154,'accepted_appearances':154,'source_universe':172,'excluded_blocked':18,'logical_approval_batch_counts':[48,13,33,23,37],'actual_upload_partition_counts':[8,20,20,13,33,23,37],'approved_keys':sorted(approved),'blocked_records':blocked,'blocker_snapshot':blockers,'proof_source_packets':sources,'verified_rows':verified,'quality_warnings':warnings,'last_delivery':str(last_receipt),'page_sha256':last['page_sha256'],'page_bytes':(C/'demo/index.html').stat().st_size,'resource_gif_appearance_totals':last['resource_gif_appearance_totals'],'full_web_proofs':policy['full_web_regression_proofs'],'gui':last['gui'],'gui_views':last['gui_views'],'performance':last['performance'],'free_GiB':last['free_GiB'],'notes':'Historical cover SHA values follow immutable per-batch approvals; current rolling manifest is an ID-universe reference only.18 blocked records retain raw-source entries, none accepted. Partial/native-host rendering is not original-client equivalence.'}
    dest=A/'LW后半154_总收口_20261120.json';write(dest,report);doc=A/'LW后半154_总收口与接管_20261120.md'
    blocked_ids='、'.join(r['id'] for r in blocked);warning_ids='、'.join(k.rsplit('-',1)[-1] for k in sorted(warnings))
    doc.write_text(f'''# LW后半154／172：总收口与接管

已按leader五次精确批准48＋13＋33＋23＋37，接完154配置／154外观；18个阻塞未接为合格原资源预览。[图库](https://demo.tap4fun.com/gamelab-skin-library_c201/) · [总机器回执]({dest.name}) · [最后37批](LW后半最后37_交付与接管_20261120.md)。实际上传因首48拆分为8＋20＋20，共7个分批，累计ID无重复、无漏项，覆盖154/172，不写全部172完成。

每款按其原批准批的不可变manifest、原root和封面SHA核对；全部封面≤6秒／3MiB、主体/动态以leader已审原资源版本为准，全长GIF与渲染帧MP4在详情。后来滚动清单改版本或审批字段不会覆盖已批准旧封面。原制作清单的leader_accepted_count当时仍为48，批准真源以五次派单及各批冻结凭据为准，不反填改写制作方源文件。原客户端参考仍36段，LW渲染帧视频不计实拍；中性宿主未重建完整URP场景/后处理，不宣称随机粒子严格LCM回相。

后半小主体待重取景：{warning_ids}，均按各次派单在卡片与详情保留。另两批独立原DLC中的10008/16019警告继续保留，不混入本后半154计数。

阻塞18：{blocked_ids}。逐款原理由与source_scripts/source_directors等仍见总回执blocked_records和原阻塞清单快照；这些ID可以保留既有原表条目，但不计已验GIF，不因本轮总放行误接。只有新的明确修复及验收批次才可变更此状态。

本轮最后37触发并通过第3批全站本地/线上native --check-copy、ABC、既有增量、增量37及性能共9组回归，GUI{last['gui_views']}状态finish/complete PASS；全站基线已重置。全站累计资源GIF A{last['resource_gif_appearance_totals']['city']}/B{last['resource_gif_appearance_totals']['march_skin']}/C{last['resource_gif_appearance_totals']['march_fx']}，静图63配置／62外观；这与“LW后半154”是不同计数范围。页面约{report['page_bytes']/1e6:.2f}MB；当前已批待接0、DW4补件仍待审。

复用入口：[动态还原接管](原资源动态还原_接管.md)、prepare_lw_explicit_batch.py→按源格式选attach_lw_half_explicit_subset.py或attach_lw_native_explicit_batch.py→批量重建→媒体先上传index后上传→增量验收→每3批/2小时全站回归→close_lw_configured_batch.py。本audit_lw_half_final154.py只做该后半收口核对，不用于接新批。不要为旧派单重跑apply或回滚后续key。

媒体实际在C缓存、D旧路径是目录连接；上传tar已改直接E归档，原缓存/旧tar不删。本窗只做网页/接库/批验，设备0、渲染0；后续制作缺口交制作窗口。剩余可行动项：18个原链阻塞、已标小主体的重取景、DW4补件候选，均未因本总收口宣称完成。
''',encoding='utf-8')
    for p,prefix in [(A/'原资源动态还原_接管.md',''),(R/'README.md','美术资产/'),(R/'进度.md','美术资产/')]:
        text=p.read_text(encoding='utf-8-sig');head,rest=text.split('\n',1);marker='lw-half154-final';assert '<!-- '+marker+' -->' not in text
        p.write_text(head+'\n\n<!-- '+marker+' -->\n'+f'**LW后半总收口：154/172已验上线，18阻塞不接。** 五批48＋13＋33＋23＋37逐项对齐、无重复无遗漏；小主体警告及全长详情保留，最后37含16309待重取景。全站9组与GUI{last["gui_views"]}状态PASS，基线重置；累计资源GIF A191/B14/C0。已批待接0、DW4候选仍待审。[总收口与下一步]({prefix}{doc.name}) · [154+18机器清单]({prefix}{dest.name})。以下为各历史批记录。\n<!-- /'+marker+' -->\n'+rest,encoding='utf-8')
    print(json.dumps({'result':'PASS','accepted':154,'blocked':18,'warnings':warnings,'receipt':str(dest)},ensure_ascii=False))
if __name__=='__main__':main()

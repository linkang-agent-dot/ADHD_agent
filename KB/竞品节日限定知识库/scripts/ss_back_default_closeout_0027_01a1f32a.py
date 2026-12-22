"""Close the explicitly reviewed default-form tail; never render or auto-approve."""
from pathlib import Path
import collections
import copy
import datetime
import hashlib
import json
import shutil

from PIL import Image, ImageDraw

B = Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\交付暂存\A主城_20261119\SS_后半_01a1f32a')
D = Path(r'D:\CompetitorRender\SSBack_01a1f32a_20261120')
RAW = D / '交付证据/0027默认首帧_本视觉3_候选'
OUT = B / '报审_0027默认形态1564静图'
NOW = datetime.datetime.now().astimezone().isoformat()


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))


def textwrite(p, content):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(content.encode('utf-8'))


def main():
    assert B.is_dir() and RAW.is_dir() and D.is_dir()
    assert not OUT.exists(), 'Frozen review packet already exists; do not overwrite'
    state_path = B / '范围与进度.json'
    state_bytes = state_path.read_bytes()
    state = read(state_path)
    selected = Path(state['selected_approved_manifest'])
    selected_sha = sha(selected)
    assert state['completed_configuration_count'] == 80
    old5p = B / '待审_尾8获批3后剩5_当前/manifest.json'
    old5sha = sha(old5p)
    old5 = read(old5p)
    assert set(old5['ids']) == {'29201134', '29201053', '29201292', '29201160', '29201386'}
    idx = {str(r['id']): r for r in state['records']}
    item = copy.deepcopy(read(RAW / '29201564/candidate.json'))
    assert item['id'] == '29201564' and item['has_dynamic'] is True
    cover_source = Path(item['cover']['path'])
    assert sha(cover_source) == item['cover']['sha256']
    assert Image.open(cover_source).size == (159, 168)
    assert idx['29201564']['production_hold'] is True
    OUT.mkdir()
    for field, filename in [('cover', 'default_preview.png'), ('original_native_full_png', 'native_frame0.png')]:
        src = Path(item[field]['path'])
        dest = OUT / '29201564' / filename
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(src, dest)
        assert sha(dest) == item[field]['sha256']
        item[field]['path'] = str(dest)
    item.update({
        'key': idx['29201564']['key'],
        'source_world_key': idx['29201564']['resource_key'],
        'source_path': idx['29201564']['original_source_path'],
        'source_sha256': idx['29201564']['original_source_sha256'],
        'dynamic_evidence': idx['29201564']['dynamic_evidence'],
        'qualified': True, 'ready_for_gallery': False, 'completed': False,
        'leader_verdict': 'pending', 'self_review_at': NOW,
        'qualification_scope': 'default visible form only; single native frame at t=0; not complete animation restoration',
        'self_visual_review': '逐款原尺寸看图：霓虹建筑底座、主体、上方圆球与悬浮环完整可辨，保留首帧全部前景与原阴影；159x168原像素，不放大、不改色。仅默认形态静图自验通过，原长区间黑块问题仍未解决。',
        'display_note': '默认形态·部分动态未还原；原尺寸159×168，分辨率偏低。原资源原生宿主首帧，非原客户端世界环境等效；详情MP4仅来源诊断证据。',
        'warnings': ['默认形态·部分动态未还原', '原尺寸159×168·分辨率偏低', '完整动画区间黑块仍未还原'],
        'native_render_production_hold': True,
        'source_diagnostic_record_remains_unqualified': True,
        'authority': str(B / '指令_0027_默认形态收口与夜间尾单.md'),
    })
    write(OUT / '29201564.json', item)
    contact = D / '交付证据/0027默认首帧_本视觉3_候选/1564默认静图_报审接触表.png'
    canvas = Image.new('RGB', (520, 330), '#edf0f4')
    draw = ImageDraw.Draw(canvas)
    draw.text((20, 18), 'SS 29201564 | DEFAULT FORM PNG | REVIEW PENDING', fill='black')
    canvas.paste(Image.open(item['cover']['path']).convert('RGB'), (180, 65))
    draw.text((20, 250), 'Native frame t=0, 159x168. Crop only; no recolor/resize.', fill='black')
    draw.text((20, 275), 'Partial dynamics NOT restored. Full MP4: evidence only.', fill='black')
    canvas.save(contact)
    packet = {'at': NOW, 'ids': ['29201564'], 'records': [item],
              'configuration_count': 1, 'qualified_count': 1, 'leader_pending_count': 1,
              'ready_for_gallery': False, 'new_A_static': 1, 'new_A_GIF': 0,
              'new_A_B_C': [1, 0, 0], 'new_AWM_jobs': 0,
              'contact_sheet': str(contact), 'contact_sheet_sha256': sha(contact),
              'operation': 'New default-form PNG under explicit00:27 scope. Old diagnostic GIF remains unqualified; no new capture/render.'}
    write(OUT / 'manifest.json', packet)
    textwrite(OUT / 'README.md', '# 29201564 默认形态静图待审\n\n仅默认首帧静图自验通过，ready=false待leader。按00:27新口径标「默认形态·部分动态未还原」，原159×168像素有低分辨率警示。原资源has_dynamic=true不变；未修完整动画、未改Shader/材质/阴影，不把旧诊断GIF改合格。\n\n静图与原全幅PNG在29201564目录，原ZIP/诊断MP4和SHA见manifest；MP4仅来源证据。原1336/1387默认首帧仍不合格，保施工中。\n')
    qdir = B / '待审_0027当前6'
    qmanifest = qdir / 'manifest.json'
    q = {'at': NOW, 'ids': old5['ids'] + ['29201564'],
         'records': copy.deepcopy(old5['records']) + [item],
         'configuration_count': 6, 'qualified_count': 6, 'leader_pending_count': 6,
         'ready_for_gallery': False, 'new_A_B_C': [1, 0, 0],
         'existing5_manifest': str(old5p), 'existing5_manifest_sha256': old5sha,
         'new_default_static_manifest': str(OUT / 'manifest.json'),
         'new_default_static_manifest_sha256': sha(OUT / 'manifest.json'),
         'existing5_media_unchanged_not_resubmitted': True,
         'contact_sheets': [old5['contact_sheet'], str(contact)]}
    write(qmanifest, q)
    queue_path = B / '待审队列_0027后_当前6.json'
    write(queue_path, {'at': NOW, 'unique_pending_count': 6, 'ids': q['ids'],
                      'manifest': str(qmanifest), 'manifest_sha256': sha(qmanifest),
                      'previous5_unchanged': True, 'new_static_id': '29201564',
                      'new_A_B_C': [1, 0, 0], 'new_AWM_jobs': 0})
    # Consolidate the historical 16 without reclaiming or changing another owner's work.
    old16p = B / '余量阻塞_20261121_本轮后.json'
    old16 = read(old16p)
    expected = {'29200832','29200848','29200849','29200964','29200690','29201053','29201110','29201111','29201112','29201160','29201233','29201292','29201336','29201386','29201387','29201564'}
    assert set(map(str, old16['remaining_ids'])) == expected
    mesh_root = Path(r'D:\CompetitorRender\SSMesh_01a1f788_20261121')
    night_root = Path(r'D:\CompetitorRender\SSNightSound4_01a1f6a7_20261121')
    mesh_ap = mesh_root / 'leader已批_三龙3_0112/approved_manifest.json'
    night_ap = night_root / 'leader已批_Night2_0149/approved_manifest.json'
    for p in [mesh_ap, night_ap, mesh_root/'README.md', night_root/'README.md']:
        assert p.is_file(), p
    approved = {k: ('01a1f788', mesh_ap) for k in ['29201110','29201111','29201112']}
    approved.update({k: ('01a1f6a7', night_ap) for k in ['29200832','29200690']})
    reasons = {
        '29200848': ('01a1f788', '原活跃MeshBinder/事件动画链未闭合，接手窗确认无合规默认原生静图；不切activeType、不删控制器。', mesh_root/'README.md'),
        '29200849': ('01a1f788', '原活跃MeshBinder/事件动画链未闭合，接手窗确认无合规默认原生静图；不切activeType、不删控制器。', mesh_root/'README.md'),
        '29200964': ('01a1f6a7', '原启用shadowMesh空材质槽，两次失败已停；不补假材质、不归零失败重试。', night_root/'README.md'),
        '29201233': ('01a1f6a7', '原PlaySoundHelper依赖事件/单例注册与回调链未闭合，不用空shim或跳过活跃脚本。', night_root/'README.md'),
        '29201336': ('01a1f32a', '既有默认首帧仍灰暗扁平、主体形态不完整可辨，远投射影拉长画幅；不改色/不删影，停止追查。', RAW/'29201336/candidate.json'),
        '29201387': ('01a1f32a', '既有默认首帧主体过小且远投射影分离，保全前景后136×507画幅仍难辨完整主城；停止追查。', RAW/'29201387/candidate.json'),
    }
    rows = []
    for id_ in map(str, old16['remaining_ids']):
        if id_ in approved:
            owner, p = approved[id_]
            row = {'id': id_, 'state': '他窗已批准完成·不重复计数', 'owner': owner,
                   'source': str(p), 'source_sha256': sha(p)}
        elif id_ in reasons:
            owner, reason, p = reasons[id_]
            row = {'id': id_, 'state': '施工中', 'owner': owner, 'reason': reason,
                   'source': str(p), 'source_sha256': sha(p), 'ready_for_gallery': False,
                   'render_allowed': False, 'automatic_retry_allowed': False,
                   'display_text': '施工中·' + reason, 'diagnostic_image_as_qualified_cover': False}
        else:
            row = {'id': id_, 'state': '待媒体审核·未批准', 'owner': '01a1f32a',
                   'source': str(OUT/'manifest.json' if id_ == '29201564' else old5p),
                   'new_this_round': id_ == '29201564'}
        rows.append(row)
    assert len(rows) == 16 and sum(r['state']=='施工中' for r in rows) == 6
    close_path = B / '0027旧16收口_当前.json'
    write(close_path, {'at': NOW, 'historical16_source': str(old16p), 'historical16_source_sha256': sha(old16p),
                       'records': rows, 'counts': {'other_owner_approved': 5, 'existing_own_pending': 4,
                       'new_own_default_static_pending': 1, 'construction': 6},
                       'own_scope': {'effective': 88, 'approved_complete': 80, 'pending': 6, 'construction': 2},
                       'own_extra_pending_outside_old16': ['29201134'],
                       'no_other_owner_project_or_job_changed': True, 'new_A_B_C': [1,0,0], 'new_AWM_jobs': 0})
    construction_path = B / '夜班施工中_0027收口6.json'
    write(construction_path, {'at': NOW, 'display_only': True, 'website_writer_only': '01a1ef08',
                             'construction_count': 6, 'records': [r for r in rows if r['state']=='施工中'],
                             'do_not_display_already_approved_or_pending_as_construction': True,
                             'source_closeout': str(close_path), 'source_closeout_sha256': sha(close_path)})
    # Native rerender holds remain for all three. Default PNG qualification is a separate scope.
    r = idx['29201564']
    r['historical_full_dynamic_visual_blocker'] = r.get('visual_blocker')
    r.update({'state': 'self_reviewed_leader_pending_default_static', 'qualified': True,
              'ready_for_gallery': False, 'completed': False, 'sprint_status': '默认静图待审',
              'sprint_reason': '默认形态·部分动态未还原；159×168原尺寸偏低；完整区间黑块未解决',
              'qualification_gap': item['display_note'], 'manifest': str(OUT/'manifest.json'),
              'media_record': str(OUT/'29201564.json'), 'current_review_packet': str(qmanifest),
              'default_static_qualification_scope': item['qualification_scope'],
              'next_step': '只待默认静图媒体验收；完整动态原生重录继续hold，不再追光照/Shader。'})
    state.update({'updated_at': NOW, 'qualified_count': 86, 'ready_count': 80,
                  'completed_configuration_count': 80, 'approved_configuration_count': 80,
                  'self_reviewed_current_version_pending_count': 6, 'self_reviewed_unapproved_configuration_count': 6,
                  'remaining_unqualified_count': 2, 'held_unqualified_count': 2,
                  'native_production_hold_count': 3, 'active_unqualified_count': 0, 'untried_configuration_count': 0,
                  'current_work_category': '80 approved complete;6 pending including new default PNG1564;2 construction;native holds3;untried0',
                  'next_work': '现成待审6；1336/1387施工中，默认首帧仍不合格；不重录、不追Shader。其余让渡项保持接手窗收口。',
                  'current_review_queue': str(queue_path), 'current_review_queue_sha256': sha(queue_path),
                  'latest_review_submission': str(OUT/'manifest.json'), 'latest_review_submission_sha256': sha(OUT/'manifest.json'),
                  'last_submitted_review_packet': str(OUT/'manifest.json'), 'last_submitted_review_packet_sha256': sha(OUT/'manifest.json'),
                  'latest_self_reviewed_delivery': str(OUT/'manifest.json'), 'latest_self_reviewed_delivery_sha256': sha(OUT/'manifest.json'),
                  'latest_remaining_blocker_manifest': str(construction_path),
                  'current_review_split_counts': {'existing_GIF': 5, 'new_default_PNG': 1},
                  'tail_batch_exception_granted': True,
                  'latest_0027_closeout': str(close_path)})
    state['state_counts'] = dict(collections.Counter(r['state'] for r in state['records']))
    assert sum(bool(r.get('qualified')) for r in state['records'] if not r.get('delegated_to')) == 86
    assert state_path.read_bytes() == state_bytes, 'Progress changed concurrently; retry integration manually'
    write(state_path, state)
    disk = {'at': NOW, 'free_GiB': {v: round(shutil.disk_usage(v+':\\').free/2**30,3) for v in 'CDE'},
            'new_large_outputs_drive': 'D', 'new_AWM_jobs': 0, 'cleanup_performed_this_round': False}
    disk['below5GiB'] = [v for v,n in disk['free_GiB'].items() if n < 5]
    disk_path = B / '0027收口_磁盘新鲜复核.json'
    write(disk_path, disk)
    awmp = B / 'AWM_本窗规则_当前指针.json'
    awm = read(awmp)
    awm.update({'updated_at': NOW, 'storage_overlay': str(disk_path), 'storage_overlay_sha256': sha(disk_path),
                'latest_received_production_directive': '00:27默认可辨形态静图/部分动态标签；夜间尾单>=1；原生重录hold不自动解除',
                'latest_storage_measurement': disk,
                'previous_storage_alert_resolved_by_fresh_measurement': not disk['below5GiB']})
    if 'latest_storage_alert' in awm:
        awm['latest_storage_alert']['superseded_by_fresh_measurement'] = str(disk_path)
    write(awmp, awm)
    entry = '''# A主城窗当前执行入口

本窗有效SS88：80已批准完成，6待媒体审核（原5款GIF＋新1564默认PNG），2施工中（1336/1387），未试0。原生重录hold仍是1336/1387/1564三款；1564只按00:27新口径交默认首帧静图，不代表完整动画修复。已让渡29不收回，不重复计其他窗的批准。

当前已批选版：范围与进度.json的selected_approved_manifest，80不变。当前待审唯一队列：待审队列_0027后_当前6.json，聚合视图待审_0027当前6/manifest.json。原5款29201134/29201053/29201292/29201160/29201386媒体与原尾8余5完全不变，不重复报审/计新增。

本轮仅新静图29201564：报审_0027默认形态1564静图/manifest.json，ready=false，标「默认形态·部分动态未还原」及原159×168低分辨率。原资源has_dynamic=true；仅复用原生t=0首帧裁空白，不改色/不移除阴影，不称原客户端世界环境等效，不把原诊断GIF变合格，MP4仅来源证据。

旧余16已逐ID分流：0027旧16收口_当前.json，5他窗已批＋4本窗既有待审＋1新默认静图待审＋6施工中。夜班施工中_0027收口6.json为文字映射（848/849/964/1233/1336/1387），他窗结论只读引用，不重开他窗作业。另1134在旧16外但仍属于当前待审6。任何已批或待审核媒体不可当施工中重复展示。

原灯U2D报审十款已按23:06的7＋00:25新3全部闭合；不把“另7已批”扩成尾8余5获批。原始U2D名字栏inactive范围保持，不追UI字体/网格，不延伸到活跃主城脚本。832/690归C窗已批默认日间PNG，原NightUV机制true，不追Shader、不重复计数。

AWM入口KB/scripts/ss_back_awm_D_01a1f32a_20261120.py：上海21:00~次09:00 device1~20款，09:00~21:00最低10/上限20（周末白天最低仍10）。工作日白天配额小时5/窗1/账号3，其余夜间和周末10/2/6；encode本机，不抢job/不新镜像，失败两次停报，在途不强杀，跨整点/09/21提交前fresh重查。规则验证19项通过，当前轮0新job/无新原生采集。

新大产物只D，E停新写；已授权自有已批上线中间件定向清理例外保留，未批未上线/他窗/原源闭包/宿主/成品不动，C uv缓存保留。最新磁盘读0027收口_磁盘新鲜复核.json；旧04:00的E<5告警以此新鲜实测更新，谁清理及因果不作推断。任一盘<5立刻报leader。

1472旧原帧ZIP缺口仍独立保留：成片与原bundle现存，旧SHA不可伪造替代，见bulk004_2040已批6/README.md。原冻结报审/诊断/批准文档不改，当前是否采用看本入口与范围账。复用方法在上级接管_续做.md和SS原世界主城_批准与同源接管.md。
'''
    textwrite(B / '当前执行入口.md', entry)
    header = ('<!-- MAIN_SS_CURRENT_WORK_QUEUE -->\n'
              '00:27默认形态收口：当前唯一入口SS_后半_01a1f32a/当前执行入口.md。有效88=80已批完成+6待审（原5 GIF不变＋新29201564默认PNG）+2施工中1336/1387，未试0。1564只交原生首帧默认静图，标签部分动态未还原/159×168低分辨率，ready=false；原完整动态与原生重录hold三款仍保留。旧16精确分流5他窗已批+4旧待审+1新PNG待审+6施工中，夜班文字映射见SS_后半_01a1f32a/夜班施工中_0027收口6.json。待审唯一队列SS_后半_01a1f32a/待审队列_0027后_当前6.json；已批选版80不变，不重复计批准或新制作。夜间device1~20，其他时段10~20，分时配额不变；新输出D，磁盘看0027收口_磁盘新鲜复核.json，不沿用旧E告警；1472旧ZIP缺口独立保留。')
    for p in [B/'接管_续做.md', B.parent/'接管_续做.md']:
        before = p.read_bytes()
        content = before.decode('utf-8-sig')
        assert content.startswith('<!-- MAIN_SS_CURRENT_WORK_QUEUE -->\n')
        _, rest = content.split('\n\n', 1)
        assert p.read_bytes() == before
        textwrite(p, header + '\n\n' + rest)
    assert sha(selected) == selected_sha and sha(old5p) == old5sha
    write(OUT/'收口回执.json', {'at': NOW, 'new_static': 1, 'new_GIF': 0,
                             'new_AWM_jobs': 0, 'own_counts': [80,6,2],
                             'old5_frozen_sha256': old5sha, 'approved80_frozen_sha256': selected_sha,
                             'current_queue': str(queue_path), 'closeout': str(close_path),
                             'construction': str(construction_path), 'disk': disk})
    print(json.dumps({'manifest': str(OUT/'manifest.json'), 'contact': str(contact),
                      'counts': [80,6,2], 'disk': disk['free_GiB']}, ensure_ascii=False))


if __name__ == '__main__':
    main()

import datetime
import hashlib
import json
from pathlib import Path

base = Path(__file__).parent
routes_path = Path(r'C:\Users\linkang\.agents\skills\igame-skill\igame-routes.json')
history_path = Path(r'C:\Users\linkang\.claude\projects\C--Users-linkang\memory\workflow_x3_bug_dingtalk_loop.md')
frontend_path = base.parents[1] / 'server_query' / 'frontend' / 'index.bbbb5aa0.js'
routes = json.loads(routes_path.read_text(encoding='utf-8'))
selected = []
for group, entries in routes['customer'].items():
    if not isinstance(entries, list):
        continue
    for entry in entries:
        if entry.get('name') in {'ticketProcessing', 'ticketProcessingMct', 'batchAssign', 'batchTurnHuman', 'ticketRemark', 'createWorkOrder', 'restartService', 'replyTicket'}:
            selected.append({'route': 'customer/' + group + '/' + entry['name'], **entry})
history_lines = [ {'line': n, 'text': line} for n, line in enumerate(history_path.read_text(encoding='utf-8').splitlines(), 1) if 'ark_chat_error_10002' in line or ('已结单' in line and '回复接口' in line) ]
frontend = frontend_path.read_text(encoding='utf-8')
snippets = []
for needle in ['/ticket-chat/processing/ticket-message', '/initiative-ticket/batchCreate', '/ticket/batchAssign', '/ticket/batchTurnHumanNotice']:
    position = frontend.find(needle)
    snippets.append({'path': needle, 'found': position >= 0, 'snippet': frontend[max(0, position - 90):position + len(needle) + 150] if position >= 0 else None})
result = {
    'checked_at': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    'phase': 'blocked_chat_ended',
    'ticketId': '6ae5b08cf46a02661098f337',
    'jira_reference_only': 'AI-43902',
    'status': 'BLOCKED_CHAT_ENDED_NOT_SENT',
    'conclusion': '在现役skill路由、Claude已验证经验和已下载官方前端契约中，没有找到已验证可继续或重开同一已结束聊天的能力。不能据此断言平台绝对不存在该能力。',
    'route_metadata': selected,
    'history_evidence': history_lines,
    'frontend_contract_snippets': snippets,
    'semantics': {
        'ticketProcessing': '元数据仅称将ticket标记为跟进中，前端证实POST契约存在；没有已验证恢复已结束聊天的语义，未执行。',
        'assignment_and_turn_human': '分配/转人工只改变工作流；没有证据可恢复聊天，未执行。',
        'initiative_ticket': '创建新的主动工单，不等于继续本单；历史记录当前账号曾报ark_error_10018无权限。本次未检查当前权限、未调用。',
        'restartService': '社交渠道服务重启，与结束聊天重开无关，未执行。'
    },
    'player_recontact': '玩家再次联系支持是已知可等待的可回复会话机会；是否延续原ticket或生成新ticket未核，不能声称只有玩家能重开或保证同单恢复。',
    'actual_actions_this_followup': {'read_local_metadata_and_history': True, 'new_network_calls': 0, 'reopen_or_new_ticket_calls': 0, 'messages_sent': 0, 'business_data_mutated': False},
    'previous_actual_attempt': {'attempt_at': '2026-11-02T10:54:45.045570+08:00', 'response_code': 'ark_chat_error_10002', 'response_message': '聊天结束不能回复消息', 'readback_at': '2026-11-02T10:54:46.164866+08:00', 'message_count_before': 28, 'message_count_after': 28, 'actual_message_id': None, 'player_visible': False},
    'root_next_step': '按blocked_chat_ended告知未回复，保留波兰语草稿；不要因跟进中接口存在便尝试重开，不新建主动工单或换渠道联系。可待玩家再次联系，或取得平台明确支持的同单恢复说明后再判断。',
    'sources': [{'path': str(p), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in [routes_path, history_path, frontend_path]],
}
target = base / 'reply_reopen_capability_20261102.json'
if target.exists():
    raise SystemExit('Refusing to overwrite existing evidence')
target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
md = base / 'reply_reopen_capability_20261102.md'
md.write_text('''# AI-43902 已结束聊天的续聊能力核查

受众重要关心的是：这条已授权回复是否送达，以及现有官方能力能否安全地继续同一会话。

状态：`blocked_chat_ended`。实际回复接口在北京时间2026-11-02 10:54:45拒绝，错误`ark_chat_error_10002 聊天结束不能回复消息`；10:54:46回读仍28条，消息ID为空，玩家不可见。

现役igame-skill路由、Claude已验证历史与官方前端静态契约中，没有找到已验证的同一结束聊天重开能力。`ticketProcessing`只声明“标记为跟进中”，分配与转人工也没有已核实的恢复聊天语义；本次均未执行。`initiative-ticket/batchCreate`是新建主动工单，历史当前账号曾无权限，并非同单续聊。社交渠道restartService无关。

不能把“未定位到能力”说成“平台绝对没有”，也不能说“只有玩家能重开”。玩家再次联系支持可提供新的可回复会话机会，但是否复用原ticket未核。保留波兰语草稿，本单不能标已回复；不自行重开、新建或换渠道联系。

本轮仅读取本地元数据、历史与已下载官方前端代码，无新网络请求、无发消息、无业务数据变更。机器证据和源文件哈希见同名JSON。原回复尝试与回读原件见`reply_api_20261102_105430_*`。
''', encoding='utf-8')
print(json.dumps({'json': str(target), 'md': str(md), 'metadata_entries': len(selected), 'frontend_contracts_found': sum(x['found'] for x in snippets), 'status': result['status']}, ensure_ascii=False))

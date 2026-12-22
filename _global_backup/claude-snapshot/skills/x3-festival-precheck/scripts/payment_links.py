"""Read-only, ref-pinned A--F checks for new festival monetisation.

No checkout/export/GM/submit endpoints. Tables and server code come from the
same immutable commit; iGame evidence is GET-only and pagination is exhaustive.
"""
import collections
import csv
import datetime as dt
import hashlib
import io
import json
import pathlib
import re
import subprocess
import urllib.parse
import urllib.request


def ids(value):
    return [x.strip() for x in re.split(r"[,|;]", str(value or "")) if x.strip().isdigit() and int(x) > 0]


def enabled(row):
    return row.get('IsOn', '1').strip() in ('1', 'true', 'True')


def timestamp(value):
    if value is None or value == '':
        return None
    if isinstance(value, (float, int)) or str(value).isdigit():
        n = int(value)
        return n if n > 10**11 else n * 1000
    s = str(value).strip().replace('Z', '+00:00')
    d = dt.datetime.fromisoformat(s)
    if d.tzinfo is None:
        raise ValueError('时间必须带UTC偏移: ' + s)
    return int(d.timestamp() * 1000)


def utc_now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def config_timestamp(value):
    """TimeCycle absolute strings are UTC by the exporter contract."""
    if value and not str(value).isdigit():
        parsed = dt.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
        if parsed.tzinfo is None:
            return int(parsed.replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
    return timestamp(value)


class GitSource:
    def __init__(self, repo, ref):
        if not ref or not ref.strip():
            raise ValueError('--ref 必须显式传入，推荐 origin/dev_festival')
        p = pathlib.Path(repo).resolve()
        # A nested legacy gdconfig checkout is NOT the source of the subtree.
        if p.name.lower() == 'gdconfig':
            parent = p.parent
            probe = subprocess.run(['git', '-C', str(parent), 'rev-parse', '--show-toplevel'], capture_output=True)
            if probe.returncode == 0:
                self.root = pathlib.Path(probe.stdout.decode().strip())
                self.prefix = p.relative_to(self.root).as_posix() + '/'
            else:
                self.root, self.prefix = p, ''
        else:
            self.root = pathlib.Path(self.git_at(p, 'rev-parse', '--show-toplevel').strip())
            self.prefix = 'gdconfig/' if self.has_path(ref, 'gdconfig/tsv/ActvOnline__ActvOnline.tsv') else ''
        self.requested_ref = ref
        self.commit = self.git('rev-parse', '--verify', ref + '^{commit}').strip()
        self.tables = {}
        self.indexes = {}
        paths = self.git('ls-tree', '-r', '--name-only', self.commit, '--', self.prefix + 'tsv').splitlines()
        self.paths = {p.rsplit('/', 1)[-1][:-4].split('__')[-1]: p for p in paths
                      if p.endswith('.tsv') and '/i18n/' not in p}
        self.by_filename = {p.rsplit('/', 1)[-1]: p for p in paths if p.endswith('.tsv')}

    @staticmethod
    def git_at(root, *args):
        r = subprocess.run(['git', '-C', str(root), *args], capture_output=True)
        if r.returncode:
            raise ValueError('git ' + ' '.join(args[:2]) + ': ' + r.stderr.decode('utf-8', 'replace')[:220])
        return r.stdout.decode('utf-8-sig', 'strict')

    def git(self, *args):
        return self.git_at(self.root, *args)

    def has_path(self, ref, path):
        return subprocess.run(['git', '-C', str(self.root), 'cat-file', '-e', ref + ':' + path], capture_output=True).returncode == 0

    def text(self, path):
        return self.git('show', self.commit + ':' + path)

    def table(self, alias, required=True):
        if alias in self.tables:
            return self.tables[alias]
        path = self.paths.get(alias) or self.by_filename.get(alias)
        if not path:
            if required:
                raise ValueError('ref tip 缺表: ' + alias)
            return None
        rows = list(csv.reader(io.StringIO(self.text(path), newline=''), delimiter='\t'))
        # Locate the actual English header instead of assuming physical line 6.
        hi = next((i for i, r in enumerate(rows[:8]) if r and r[0].strip().lower() == 'id'), None)
        if hi is None:
            raise ValueError('无法识别表头: ' + path)
        columns = ['ID' if x.strip().lower() == 'id' else x.strip() for x in rows[hi]]
        fk = rows[2] if hi >= 3 else []
        data = []
        for raw in rows[hi + 1:]:
            if raw and raw[0].strip().isdigit():
                data.append({k: raw[i].strip() if i < len(raw) else '' for i, k in enumerate(columns) if k})
        result = {'name': alias, 'path': path, 'columns': columns,
                  'fk': {k: fk[i].strip() for i, k in enumerate(columns) if k and i < len(fk) and fk[i].strip()}, 'rows': data}
        self.tables[alias] = result
        return result

    def rows(self, alias, field='ID', value=None, required=True):
        t = self.table(alias, required)
        if t is None:
            return []
        if value is None:
            return t['rows']
        key = (alias, field)
        if key not in self.indexes:
            index = collections.defaultdict(list)
            for r in t['rows']:
                index[r.get(field, '')].append(r)
            self.indexes[key] = index
        return self.indexes[key].get(str(value), [])

    def content_map(self):
        """Read the exporter's real type->content relations without executing it."""
        path = self.prefix + 'Tools/table_exporter/def/actvonline_def.py'
        code = self.text(path)
        constants = {k: v for k, v in re.findall(r'^\s*(ACTV_TYPE_\w+)\s*=\s*(\d+)\b', code, re.M)}
        mapping = collections.defaultdict(list)
        current = []
        for line in code.splitlines():
            if re.match(r'\s*(?:if|elif) ActvType\s*==', line):
                current = [constants[k] for k in re.findall(r'ActvType\s*==\s*(ACTV_TYPE_\w+)', line) if k in constants]
            m = re.search(r'register_depend_config_and_val\("([A-Za-z0-9_.]+)", contentID,', line)
            if m:
                for typ in current:
                    if m[1] not in mapping[typ]:
                        mapping[typ].append(m[1])
        # Fishing's newer post-process route is not in older exporter versions.
        if 'ActvFishingGame' in self.paths:
            mapping['501'] = ['ActvFishingGame']
        elif 'ActvFishingGameCfg' in self.paths:
            mapping['501'] = ['ActvFishingGameCfg']
        # These runtime routes exist although the legacy exporter's contentID
        # dependency chain omits them. Verified against the shipped fund/visit
        # callers and the existing full-chain recharge scanner (820029 incident).
        mapping['82'] = ['ActvBpFund']
        mapping['56'] = ['ActvVisitPack']
        return dict(mapping)


class Exemptions:
    """Exact A/B scope waivers and approved D unit-price exceptions."""
    def __init__(self, path, as_of):
        self.entries = []
        self.used = set()
        if not path:
            return
        data = json.loads(pathlib.Path(path).read_text(encoding='utf-8-sig'))
        if data.get('version') != 1 or not isinstance(data.get('exemptions'), list):
            raise ValueError('豁免文件需要 version=1 和 exemptions 数组')
        for i, x in enumerate(data['exemptions']):
            kinds = {'A': ('cumulative', 'daily'), 'B': ('cumulative', 'daily', 'bp', 'previous'),
                     'D': ('approved_recycle',)}
            if x.get('check') not in kinds or x.get('kind') not in kinds[x['check']]:
                raise ValueError('豁免仅接受A/B对应类别或D approved_recycle')
            for k in ('ao_ids', 'pack_ids') if x['check'] == 'A' else ('ao_ids',):
                if not isinstance(x.get(k), list) or not x[k] or any(not str(v).isdigit() for v in x[k]):
                    raise ValueError('豁免必须列确切 ' + k + '，禁通配符')
            if any(not isinstance(x.get(k), str) or not x[k].strip() for k in ('reason', 'evidence')):
                raise ValueError('豁免必须带 reason + evidence')
            if x['check'] == 'D':
                for k in ('item_id', 'reward_id'):
                    if not isinstance(x.get(k), str) or not x[k].isdigit() or int(x[k]) <= 0:
                        raise ValueError('D豁免必须列确切正整数 ' + k)
                for k in ('approval_quote', 'approval_source'):
                    if not isinstance(x.get(k), str) or not x[k].strip():
                        raise ValueError('D豁免必须带用户批准原话及出处: ' + k)
                unit = x.get('approved_unit')
                if not isinstance(unit, dict) or not unit or any(
                        not str(k).isdigit() or int(k) <= 0 or type(v) is not int or v <= 0
                        for k, v in unit.items()):
                    raise ValueError('D豁免必须锁定 approved_unit 道具和正整数单价')
            if x.get('expires_at') and timestamp(x['expires_at']) < as_of:
                raise ValueError('豁免已过期: ' + str(i))
            self.entries.append(x)

    def match(self, aid, kind, pack=None, check='A'):
        for i, x in enumerate(self.entries):
            if x['check'] == check and str(aid) in map(str, x['ao_ids']) and kind == x['kind'] and (check == 'B' or str(pack) in map(str, x['pack_ids'])):
                self.used.add(i)
                return x
        return None

    def match_recycle(self, aid, item, reward, actual_unit, deterministic):
        for i, x in enumerate(self.entries):
            if (x['check'] == 'D' and str(aid) in map(str, x['ao_ids'])
                    and x['item_id'] == str(item) and x['reward_id'] == str(reward)
                    and deterministic and x['approved_unit'] == actual_unit):
                self.used.add(i)
                return x
        return None


STOP_REFS = {'Item', 'ItemObtain', 'RankCfg', 'TimeCycle', 'PackPrice', 'FunctionUnlock', 'FunctionUnlockTask',
             'ActvOnline', 'ActvGroup', 'MailTemplate', 'RuleTips', 'Hero', 'HeroSkin', 'GuideScroll', 'Server',
             'TaskType', 'ShopGroupCfg', 'MarqueeRuntips', 'UnionGiftCfg', 'Blueprints', 'Building'}
MAIN_TYPES = {'10', '15', '28', '60', '65', '83', '85', '86', '92', '501', '507'}
DRAW_FIELDS = {'Consume', 'ConsumeItem', 'ConsumeItemID', 'CostItem', 'CostItemID', 'KeyItem', 'KeyItemID',
               'TicketItem', 'TicketItemID', 'BaitItemID', 'WelfareConsume', 'LotteryItemID1',
               'LotteryItemID2', 'MagnifierItem', 'RaffleTicketItemId'}


def reference_target(value):
    m = re.fullmatch(r'([A-Za-z]\w*)(?:\.([A-Za-z]\w*))?', value.strip())
    return (m[1], m[2] or ('RewardID' if m[1] == 'Reward' else 'ID')) if m else None


class Audit:
    def __init__(self, source, args, report):
        self.s, self.a, self.rep = source, args, report
        self.as_of = timestamp(args.as_of) if args.as_of else timestamp(utc_now())
        self.exemptions = Exemptions(args.exemptions, self.as_of)
        self.ao = {r['ID']: r for r in source.rows('ActvOnline')}
        self.mapping = source.content_map()
        self.expected = set(ids(args.ao))
        groups = set(ids(args.group))
        self.mine = [r for r in self.ao.values() if r['ID'] in self.expected or r.get('GroupId') in groups]
        self.active = [r for r in self.mine if enabled(r)]
        self.graphs = {}
        self.details = {'requested_ref': source.requested_ref, 'commit': source.commit, 'as_of': self.as_of,
                        'root': str(source.root), 'tables_prefix': source.prefix, 'scope': [r['ID'] for r in self.mine],
                        'pack_sources': {}, 'recharge': [], 'companions': [], 'recycle': [], 'tickets': []}
        self.bindings = collections.defaultdict(set)
        for row in source.rows('ActvGroupSchedule', required=False):
            if enabled(row):
                for child in ids(row.get('ActvID')):
                    self.bindings[child].update(ids(row.get('MainActvID')))
        self.schedule = {}
        if args.schedule_json:
            data = json.loads(pathlib.Path(args.schedule_json).read_text(encoding='utf-8-sig'))
            if not isinstance(data, dict) or not isinstance(data.get('activities'), list):
                raise ValueError('schedule-json 需要 activities 数组')
            for row in data['activities']:
                aid = str(row.get('ao', ''))
                if not aid.isdigit():
                    raise ValueError('排期 ao 无效')
                if row.get('required') is False and not str(row.get('reason', '')).strip():
                    raise ValueError('排期不上线项必须有 reason')
                win = self.parse_window(row)
                self.schedule.setdefault(aid, []).append(dict(row, window=win))

    def emit(self, level, code, message):
        getattr(self.rep, level.lower())(code, message)

    @staticmethod
    def parse_window(row):
        start, end = timestamp(row.get('start', row.get('startTime'))), timestamp(row.get('end', row.get('endTime')))
        if start is None or end is None or end <= start:
            raise ValueError('排期必须有有效带时区起止时间')
        return [start, end]

    def closure_hosts(self, aid, seen=None):
        seen = set() if seen is None else set(seen)
        if aid in seen:
            raise ValueError('活动绑定成环: ' + aid)
        seen.add(aid)
        hosts = self.bindings.get(aid, set())
        if not hosts:
            return {aid}
        return set().union(*(self.closure_hosts(h, seen) for h in hosts))

    def windows(self, aid):
        if aid in self.schedule:
            return [x['window'] for x in self.schedule[aid] if x.get('required') is not False]
        hosts = self.closure_hosts(aid)
        inherited = [w for h in hosts if h != aid for w in self.windows(h)]
        if inherited:
            return inherited
        row = self.ao.get(aid, {})
        tc = self.s.rows('TimeCycle', value=row.get('TimeController'), required=False)
        if tc and tc[0].get('TriggerType') == '1' and tc[0].get('CycleType', '') in ('', '0'):
            try:
                start = config_timestamp(tc[0].get('StartTime'))
                duration = duration_ms(tc[0].get('Duration'))
                if start is not None and duration:
                    return [[start, start + duration]]
            except ValueError:
                pass
        return []

    def graph(self, aid):
        if aid in self.graphs:
            return self.graphs[aid]
        ao = self.ao[aid]
        pending, visited, nodes, packs, rewards, missing = [], set(), [], set(), set(), []
        for relation in self.mapping.get(ao.get('ActvType'), []):
            target = reference_target(relation)
            if target:
                for value in ids(ao.get('ContentID')):
                    pending.append((*target, value, 'AO ' + aid + '.ContentID'))
        for field, alias in [('ChainPackID', 'ChainPack'), ('ActivityBoundPacks', 'Pack'), ('DailyReward', 'Reward')]:
            for value in ids(ao.get(field)):
                pending.append((alias, 'RewardID' if alias == 'Reward' else 'ID', value, 'AO ' + aid + '.' + field))
        # AchievePack.Target is intentionally not an FK; ownership is documented
        # by voyage/dig callers, not by matching arbitrary short numbers globally.
        if ao.get('ActvType') in ('28', '85'):
            for row in self.s.rows('AchievePack', 'Target', ao.get('ContentID'), required=False):
                if enabled(row):
                    pending.append(('AchievePack', 'ID', row['ID'], 'AO ' + aid + ' -> AchievePack.Target'))
        while pending:
            alias, key, value, provenance = pending.pop()
            sig = (alias, key, value)
            if sig in visited:
                continue
            visited.add(sig)
            if len(visited) > 20000:
                raise ValueError('引用链超过20000节点，拒绝把截断结果当通过')
            table = self.s.table(alias, required=False)
            rows = self.s.rows(alias, key, value, required=False)
            if not rows:
                missing.append({'table': alias, 'field': key, 'value': value, 'source': provenance})
                continue
            for row in rows:
                if not enabled(row):
                    continue
                nodes.append((alias, row))
                if alias == 'Pack':
                    packs.add(row['ID'])
                if alias == 'Reward':
                    rewards.add(row.get('RewardID'))
                    continue
                for field, fk in table['fk'].items():
                    # Pack.Ownership/OpenActv/Prepack are not child reward graphs.
                    if alias == 'Pack' and field != 'Content':
                        continue
                    target = reference_target(fk)
                    if not target or target[0] in STOP_REFS:
                        continue
                    if target[0] not in self.s.paths and target[0] not in ('Pack', 'Reward'):
                        continue
                    for child in ids(row.get(field)):
                        pending.append((*target, child, alias + '.' + field + '[' + row['ID'] + ']'))
                if alias == 'ActvGuildRegatta':
                    for field in ('VoyagePackID', 'CaptainPackID'):
                        for child in ids(row.get(field)):
                            pending.append(('Pack', 'ID', child, alias + '.' + field + '[' + row['ID'] + ']'))
        result = {'nodes': nodes, 'packs': packs, 'rewards': rewards, 'missing': missing}
        self.graphs[aid] = result
        return result

    def role(self, row):
        if row.get('ActvType') == '39':
            return 'daily'
        if row.get('ActvType') in ('11', '22', '82'):
            return 'bp'
        if row.get('ActvRechargePoints') not in ('', '0', None):
            return 'cumulative'
        if row.get('ActvType') == '5' and any(r.get('TaskType') in ('900', '902') for r in self.s.rows('ActvTask', 'ContentID', row.get('ContentID'), required=False)):
            return 'cumulative'
        return ''

    def reward_items(self, aid):
        result = set()
        for alias, row in self.graph(aid)['nodes']:
            if alias == 'Reward' and row.get('ItemType') == '1':
                result.update(ids(row.get('ItemID')))
        return result

    def consumed_items(self, aid):
        return set(v for alias, row in self.graph(aid)['nodes'] if alias not in ('Pack', 'Reward')
                   for f in DRAW_FIELDS for v in ids(row.get(f)))

    def check_e(self):
        if not self.mine:
            self.emit('BLOCK', 'PAY-E01 分支tip主活动', '指定Group/AO在tip没有活动行；不能以空范围通过')
        for aid in sorted(self.expected - set(self.ao), key=int):
            local = pathlib.Path(self.a.repo) / 'tsv/ActvOnline__ActvOnline.tsv'
            exists = local.exists() and re.search(r'^' + aid + r'\t', local.read_text(encoding='utf-8-sig'), re.M) is not None
            self.emit('BLOCK', 'PAY-E01 分支tip主活动', 'AO %s 不存在于 %s%s' % (aid, self.s.commit, '；只在工作区存在' if exists else '；工作区也未发现'))
        for row in self.active:
            graph = self.graph(row['ID'])
            for m in graph['missing']:
                # Missing primary content relations also make pack coverage unprovable.
                self.emit('BLOCK', 'PAY-E02 分支tip引用链', 'AO %s -> %s -> %s.%s=%s 在tip缺失' %
                          (row['ID'], m['source'], m['table'], m['field'], m['value']))
            for pid in ids(row.get('RechargePointPackWhitelist')):
                if not self.s.rows('Pack', value=pid):
                    self.emit('BLOCK', 'PAY-E02 分支tip引用链', 'AO %s 白名单Pack %s 在tip缺失' % (row['ID'], pid))
            # BP/privilege unlock packs can legitimately have no Reward Content.
            # Validate every actual FK, never invent a mandatory reward for them.
        self.emit('OK', 'PAY-E00 读取基准', '全部配置及Server代码读取固定commit %s；不读取工作区作为存在性依据' % self.s.commit)

    def check_a(self):
        sources = collections.defaultdict(set)
        for row in self.active:
            for pid in self.graph(row['ID'])['packs']:
                pack = self.s.rows('Pack', value=pid)[0]
                if enabled(pack) and pack.get('Price') not in ('', '0', None) and pack.get('GemPrice') in ('', '0', None):
                    sources[pid].add(row['ID'])
        self.details['pack_sources'] = {p: sorted(a, key=int) for p, a in sorted(sources.items(), key=lambda x: int(x[0]))}
        unknown_windows = set()
        for kind in ('cumulative', 'daily'):
            targets = [r for r in self.active if self.role(r) == kind]
            if sources and not targets:
                self.emit('BLOCK', 'PAY-A01 ' + kind, '%d个在售真金Pack，但范围内没有%s AO，无法计入本节日该类进度' % (len(sources), kind))
            for row in targets:
                aid, wl = row['ID'], set(ids(row.get('RechargePointPackWhitelist')))
                # Empty cumulative whitelist is the runtime global-900 mode.
                # Daily single-purchase tasks (901) never consume a whitelist;
                # a daily group containing 902 still requires its own whitelist.
                mode = 'whitelist_902'
                task_types = set()
                if kind == 'daily':
                    tasks = self.s.rows('ActvKvkTask', 'Group', row.get('ContentID'), required=False)
                    task_types = {t.get('TaskType') for t in tasks}
                    if not tasks:
                        self.emit('BLOCK', 'PAY-A00 daily任务未核', 'AO %s 缺ActvKvkTask Group=%s，不能证明是否消费白名单' % (aid, row.get('ContentID')))
                        continue
                    if '902' not in task_types:
                        mode = 'daily_non_whitelist'
                elif not wl:
                    mode = 'global_900'
                if mode != 'whitelist_902':
                    self.details['recharge'].append({'ao': aid, 'kind': kind, 'mode': mode,
                        'task_types': sorted(task_types), 'whitelist_count': len(wl),
                        'considered': [], 'missing': [], 'exemptions': [], 'window': self.windows(aid)})
                    self.emit('OK', 'PAY-A02 ' + kind, 'AO %s：%s；不按缺白名单包判定' %
                              (aid, '空白名单=全局900，全部真金包计分' if mode == 'global_900' else '每日任务无902（类型%s），不消费白名单' % ','.join(sorted(task_types))))
                    continue
                target_win = self.windows(aid)
                missing, waived, considered = [], [], []
                for pid, owners in sources.items():
                    owner_windows = [w for owner in owners for w in self.windows(owner)]
                    pack = self.s.rows('Pack', value=pid)[0]
                    tc = self.s.rows('TimeCycle', value=pack.get('TimeCycleID'), required=False)
                    # Absolute non-repeating sale windows may narrow the source AO.
                    if tc and tc[0].get('TriggerType') == '1' and tc[0].get('CycleType') in ('', '0'):
                        try:
                            start = config_timestamp(tc[0].get('StartTime'));duration = duration_ms(tc[0].get('Duration'))
                            if start is not None and duration:
                                sale = [start, start + duration]
                                owner_windows = [overlap(x, sale) for x in owner_windows if overlap(x, sale)] if owner_windows else [sale]
                        except ValueError:
                            pass
                    if owner_windows and target_win and not any(overlap(x, y) for x in owner_windows for y in target_win):
                        continue
                    if not owner_windows or not target_win:
                        unknown_windows.add(aid)
                    considered.append(pid)
                    if pid in wl:
                        continue
                    exemption = self.exemptions.match(aid, kind, pid)
                    if exemption:
                        waived.append({'pack': pid, 'reason': exemption['reason'], 'evidence': exemption['evidence']})
                    else:
                        missing.append(pid)
                data = {'ao': aid, 'kind': kind, 'mode': mode, 'task_types': sorted(task_types), 'whitelist_count': len(wl), 'considered': considered, 'missing': sorted(missing, key=int), 'exemptions': waived, 'window': target_win}
                self.details['recharge'].append(data)
                self.emit('BLOCK' if missing else 'OK', 'PAY-A02 ' + kind,
                          'AO %s：在售同窗/待核窗Pack %d，缺白名单 %s，显式豁免%d（逐项原因见JSON）' %
                          (aid, len(considered), ','.join(sorted(missing, key=int)) or '0', len(waived)))
        if unknown_windows:
            self.emit('WARN', 'PAY-A03 售卖窗口未核', 'AO %s 缺绝对排期，未用未知窗口排除任何包；补--schedule-json后可消除跨期误报' % ','.join(sorted(unknown_windows, key=int)))

    def companions(self, main, candidates):
        consumed = self.consumed_items(main['ID'])
        result = collections.defaultdict(list)
        for child in candidates:
            kind = self.role(child)
            if not kind or child['ID'] == main['ID']:
                continue
            if kind == 'cumulative' and child.get('ActvType') != '5':
                continue
            roots = self.closure_hosts(child['ID'])
            reason = None
            if main['ID'] in roots:
                reason = 'ActvGroupSchedule宿主链'
            elif child['ID'] in self.bindings and any(self.ao.get(h, {}).get('ActvType') in MAIN_TYPES for h in roots):
                # A W2 companion bound to W2 is not a W1 companion merely
                # because the same compass currency is reused in both weeks.
                continue
            elif consumed & self.reward_items(child['ID']):
                reason = '实际奖励含主玩法消耗道具' + ','.join(sorted(consumed & self.reward_items(child['ID']), key=int))
            if reason:
                mw, cw = self.windows(main['ID']), self.windows(child['ID'])
                if mw and cw and not any(overlap(x, y) for x in mw for y in cw):
                    continue
                result[kind].append({'ao': child['ID'], 'evidence': reason})
        return dict(result)

    def check_b(self):
        prev_groups = set(ids(self.a.prev_group))
        previous = [r for r in self.ao.values() if enabled(r) and r.get('GroupId') in prev_groups]
        for row in self.active:
            if row.get('ActvType') not in MAIN_TYPES:
                continue
            found = self.companions(row, self.active)
            own_packs = set(self.graph(row['ID'])['packs'])
            consumed = self.consumed_items(row['ID'])
            # Include only other packs already owned by this festival's typed
            # graph, never reverse-scan all historical packs by shared currency.
            for pid in self.details.get('pack_sources', {}):
                pack = self.s.rows('Pack', value=pid)[0]
                output = {v for reward in ids(pack.get('Content')) for r in self.s.rows('Reward', 'RewardID', reward)
                          if r.get('ItemType') == '1' for v in ids(r.get('ItemID'))}
                if consumed & output:
                    own_packs.add(pid)
            paid = {p for p in own_packs for pack in self.s.rows('Pack', value=p)
                    if enabled(pack) and pack.get('Price') not in ('', '0', None) and pack.get('GemPrice') in ('', '0', None)}
            qualifying = [x for x in found.get('cumulative', [])
                          if not ids(self.ao[x['ao']].get('RechargePointPackWhitelist'))
                          or paid & set(ids(self.ao[x['ao']].get('RechargePointPackWhitelist')))]
            missing = [k for k in ('daily', 'bp') if not found.get(k)]
            missing_cumulative = bool(paid) and not qualifying
            missing_for_previous = missing + (['cumulative'] if missing_cumulative else [])
            old = []
            for p in previous:
                if p.get('ActvType') == row.get('ActvType'):
                    old_found = self.companions(p, previous)
                    old.append({'ao': p['ID'], 'present': sorted(k for k, v in old_found.items() if v),
                                'previous_only': [k for k in missing_for_previous if old_found.get(k)]})
            data = {'main_ao': row['ID'], 'content': row.get('ContentID'), 'type': row.get('ActvType'),
                    'found': found, 'paid_packs': sorted(paid, key=int), 'qualifying_cumulative': qualifying,
                    'missing_cumulative': missing_cumulative, 'missing': missing, 'previous': old, 'exemptions': []}
            self.details['companions'].append(data)
            waiver = self.exemptions.match(row['ID'], 'cumulative', check='B') if missing_cumulative else None
            if waiver:
                data['exemptions'].append(waiver)
            self.emit('BLOCK' if missing_cumulative and not waiver else 'OK' if paid else 'WARN', 'PAY-B01 主玩法累充承接',
                      'AO %s Content=%s：真金Pack %s；对应累充且纳入白名单/全局900%s%s' %
                      (row['ID'], row.get('ContentID'), ','.join(sorted(paid, key=int)) or '未检出，付费范围未核',
                       json.dumps(qualifying, ensure_ascii=False) if qualifying else '无',
                       '；显式豁免：' + waiver['reason'] + '；证据' + waiver['evidence'] if waiver else ''))
            for kind in ('daily', 'bp'):
                waiver = self.exemptions.match(row['ID'], kind, check='B') if kind in missing else None
                if waiver:
                    data['exemptions'].append(waiver)
                self.emit('WARN' if kind in missing and not waiver else 'OK', 'PAY-B02 ' + kind + '配套',
                          'AO %s：%s%s' % (row['ID'], json.dumps(found.get(kind, []), ensure_ascii=False) or '无',
                                          '；显式豁免：' + waiver['reason'] if waiver else ''))
            differences = [x for x in old if x['previous_only']]
            waiver = self.exemptions.match(row['ID'], 'previous', check='B') if differences else None
            if waiver:
                data['exemptions'].append(waiver)
            self.emit('WARN' if differences and not waiver else 'OK', 'PAY-B03 上期同玩法差异',
                      'AO %s：%s%s' % (row['ID'], json.dumps(old, ensure_ascii=False), '；显式豁免：' + waiver['reason'] if waiver else ''))
        if not prev_groups:
            self.emit('WARN', 'PAY-B04 上期对比未核', '未传--prev-group，缺上期同玩法对比；不据此报完全覆盖')

    def check_c(self):
        path = 'server/GameServer.Hotfix/ServerActivityMeta/ServerActivityRankMeta.cs'
        constants_path = 'client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs'
        code = strip_cs(self.s.text(path))
        constants = {k: v for k, v in re.findall(r'\bconst\s+int\s+(\w+)\s*=\s*(\d+)\s*;', strip_cs(self.s.text(constants_path)))}
        methods = {}
        for name in ('CheckCanHaveRank', 'HandleActivityRankInfo', 'SendActivityRankReward', 'DeleteActivityRankInfo'):
            body = cs_method(code, name)
            if re.search(r'\bGetLocalSettleRankTypes\s*\(', body):
                body += cs_method(code, 'GetLocalSettleRankTypes')
            methods[name] = {constants.get(x, x) for x in re.findall(r'\bcase\s+(?:ActivityConst\.)?(\w+)\s*:', body)}
        for row in self.active:
            local_ranks = [(alias, r.get('ServerRank')) for alias, r in self.graph(row['ID'])['nodes'] if ids(r.get('ServerRank'))]
            if not local_ranks:
                continue
            missing = [m for m, allow in methods.items() if row.get('ActvType') not in allow]
            if not ids(row.get('RankID')):
                missing.append('MainRankID=0前置守卫')
            self.emit('BLOCK' if missing else 'OK', 'PAY-C01 本服榜结算放行', 'AO %s Type=%s ServerRank=%s；缺放行%s；证据%s@%s' %
                      (row['ID'], row.get('ActvType'), local_ranks, ','.join(missing) or '0（四条路径均有case）', path, self.s.commit))

    def check_d(self):
        # Item IDs are globally unique. Using the actual NeedItem relation here
        # is safe even when a gameplay's embedded shop has no separate AO tab.
        exchange = {v for r in self.s.rows('ActvExchange', required=False) for v in ids(r.get('NeedItem'))}
        purpose = collections.defaultdict(list)
        for r in self.s.rows('ActvExchange', required=False):
            for v in ids(r.get('NeedItem')):
                purpose[v].append('ActvExchange[%s].NeedItem' % r['ID'])
        # Embedded festival stores have no ActvExchange row. An enabled shop
        # item consuming this currency is evidence; names/TopResource are not.
        for r in self.s.rows('ShopItemCfg', required=False):
            shops = self.s.rows('ShopCfg', value=r.get('ShopType'), required=False)
            if enabled(r) and any(enabled(s) for s in shops) and int(r.get('Price') or 0) > 0:
                for v in ids(r.get('ConsumeItem')):
                    exchange.add(v)
                    purpose[v].append('ShopItemCfg[%s].ConsumeItem -> ShopCfg[%s]' % (r['ID'], r.get('ShopType')))
        draw = set()
        for row in self.active:
            draw |= self.consumed_items(row['ID'])
            for alias, r in self.graph(row['ID'])['nodes']:
                if alias == 'ActvExchange':
                    exchange.update(ids(r.get('NeedItem')))
        balances = {}
        if self.a.balances_json:
            stock = json.loads(pathlib.Path(self.a.balances_json).read_text(encoding='utf-8-sig'))
            if not stock.get('as_of') or not stock.get('source'):
                raise ValueError('存量文件必须有as_of与source，不接受无来源敞口')
            balances = stock.get('balances', {})
        seen = set()
        for row in self.active:
            for pair in row.get('ItemRecycle', '').split('|'):
                values = pair.split(',')
                if len(values) != 2 or not all(x.strip().isdigit() for x in values):
                    if pair.strip():
                        self.emit('BLOCK', 'PAY-D00 回收格式', 'AO %s ItemRecycle格式不合法: %s' % (row['ID'], pair))
                    continue
                item, reward = [x.strip() for x in values]
                sig = (row['ID'], item, reward)
                if sig in seen:
                    continue
                seen.add(sig)
                role = 'draw' if item in draw else 'exchange' if item in exchange else 'unknown'
                rows = self.s.rows('Reward', 'RewardID', reward)
                actual = []
                deterministic = True
                for r in rows:
                    lo = int(r.get('MinNum') or 0);hi = int(r.get('MaxNum') or lo)
                    if r.get('ItemType') != '1' or lo != hi or r.get('DropType') != '1' or r.get('DropPara', '') not in ('', '10000'):
                        deterministic = False
                    actual.append({'item': r.get('ItemID'), 'min': lo, 'max': hi, 'type': r.get('ItemType')})
                want = {'1002': 1} if role == 'draw' else {'11001': 1} if role == 'exchange' else None
                totals = collections.Counter()
                for a in actual:
                    totals[a['item']] += a['min']
                valid = bool(rows) and deterministic and want is not None and dict(totals) == want and (role != 'draw' or reward == '2100')
                waiver = self.exemptions.match_recycle(row['ID'], item, reward, dict(totals), bool(rows) and deterministic) if not valid else None
                stock = balances.get(item)
                if stock is not None and (not str(stock).isdigit() or int(stock) < 0):
                    raise ValueError('余额必须是非负整数: ' + item)
                maximum = collections.Counter()
                for a in actual:
                    maximum[a['item']] += a['max']
                exposure = {k: {'min': n * int(stock), 'max': maximum[k] * int(stock)} for k, n in totals.items()} if stock is not None else '未核（无可核查存量）'
                data = {'ao': row['ID'], 'source_item': item, 'role': role, 'reward': reward, 'actual_unit': actual,
                        'expected_unit': want, 'purpose_evidence': purpose.get(item, []),
                        'stock': stock if stock is not None else '未核', 'total_exposure': exposure,
                        'rule_pass': valid, 'exemption': waiver, 'pass': valid or bool(waiver)}
                self.details['recycle'].append(data)
                self.emit('OK' if valid or waiver else 'BLOCK', 'PAY-D01 回收单价', 'AO %s 道具%s 类别%s -> R%s 实际单价%s；规则%s；总敞口%s%s' %
                          (row['ID'], item, role, reward, json.dumps(actual, ensure_ascii=False), want or '未核，须补真实用途链', exposure,
                           '；已批准精确例外：' + waiver['reason'] + '；原话：' + waiver['approval_quote'] + '；出处：' + waiver['approval_source'] if waiver else ''))

    def check_f(self):
        if self.a.igame_snapshot:
            data = json.loads(pathlib.Path(self.a.igame_snapshot).read_text(encoding='utf-8-sig'))
        else:
            data = query_igame(self.a.igame_env)
        if not isinstance(data, dict) or data.get('complete') is not True or not isinstance(data.get('orders'), list):
            raise ValueError('iGame快照必须complete=true、orders数组；禁止把部分分页当缺单')
        if not data.get('captured_at') or not data.get('source'):
            raise ValueError('iGame快照缺captured_at/source')
        if int(data.get('total', -1)) != len(data['orders']):
            raise ValueError('iGame快照总数不完整')
        orders = data['orders']
        self.details['igame_evidence'] = {k: data.get(k) for k in ('source', 'captured_at', 'total', 'pages', 'environment')}
        self.details['igame_snapshot'] = data
        missing_dates = []
        for row in self.active:
            aid, role = row['ID'], self.role(row) or 'main/other'
            own_schedule = self.schedule.get(aid)
            if own_schedule and all(x.get('required') is False for x in own_schedule):
                self.details['tickets'].append({'ao': aid, 'role': role, 'state': 'explicitly-not-scheduled', 'reasons': [x['reason'] for x in own_schedule]})
                continue
            roots = self.closure_hosts(aid)
            must_ticket = aid in self.bindings or row.get('TimeController') in ('', '0') or any(aid in x for x in self.bindings.values())
            if not must_ticket:
                self.details['tickets'].append({'ao': aid, 'role': role, 'state': 'timecycle-auto', 'timecycle': row.get('TimeController')})
                continue
            successes = []
            for host in sorted(roots, key=int):
                if host not in self.ao or not enabled(self.ao[host]):
                    continue
                expected = self.windows(host)
                if not expected:
                    missing_dates.append(host)
                matches = []
                for order in orders:
                    if str(order.get('activityConfigId')) != host:
                        continue
                    created = timestamp(order.get('createdAt'))
                    if created is None or created > self.as_of:
                        continue
                    if int(order.get('status') or 0) not in (2, 4, 5, 7, 17):
                        continue
                    start, end = timestamp(order.get('startTime')), timestamp(order.get('endTime'))
                    if start is None or end is None:
                        continue
                    if expected and not any(abs(start - w[0]) <= 1000 and abs(end - w[1]) <= 1000 for w in expected):
                        continue
                    if not expected and end < self.as_of:
                        continue
                    servers = {str(s) for group in order.get('servers', []) for s in group}
                    # Deployment failure responses must not masquerade as success.
                    failed = False
                    for response in order.get('responses') or []:
                        try:
                            rs = json.loads(response.get('data') or '[]')
                            failed |= isinstance(rs, list) and any(isinstance(x, dict) and x.get('deploy') == 'failed' for x in rs)
                        except (TypeError, ValueError):
                            failed = True
                    if failed:
                        continue
                    matches.append({'id': order['id'], 'start': start, 'end': end, 'status': order.get('status'), 'created_at': created,
                                    'servers': sorted(servers)})
                # Every scheduled occurrence must be represented, including when
                # one AO is reused for several weeks. Union server coverage only
                # within that same window; W1 must never mask a missing W2 order.
                coverage = []
                for window in expected or [None]:
                    matching = [x for x in matches if window is None or
                                (abs(x['start'] - window[0]) <= 1000 and abs(x['end'] - window[1]) <= 1000)]
                    required_servers = {str(s) for plan in self.schedule.get(host, [])
                                        if window is None or plan['window'] == window for s in plan.get('servers', [])}
                    present = {s for match in matching for s in match['servers']}
                    coverage.append({'window': window, 'order_ids': [x['id'] for x in matching],
                                     'missing_servers': sorted(required_servers - present),
                                     'pass': bool(matching) and required_servers <= present})
                if coverage and all(x['pass'] for x in coverage):
                    successes.append({'host': host, 'orders': matches, 'coverage': coverage})
            ok = bool(roots) and len(successes) == len(roots)
            self.details['tickets'].append({'ao': aid, 'role': role, 'host_roots': sorted(roots), 'matched': successes, 'pass': ok})
            self.emit('OK' if ok else 'BLOCK', 'PAY-F01 提单对账 ' + role,
                      'AO %s%s：%s' % (aid, '（由宿主' + ','.join(sorted(roots)) + '带开，禁止重复单提）' if aid in self.bindings else '（AO-09/10b独立提单）',
                                      json.dumps(successes, ensure_ascii=False) if ok else '缺有效已提单/同窗同服单；附属项也逐个列出'))
        if missing_dates:
            self.emit('WARN', 'PAY-F02 提单窗口未核', '未给%s绝对排期，仅证明该AO有未过期的有效单，不能宣称本期起止核对通过；补--schedule-json' % ','.join(sorted(set(missing_dates), key=int)))
        if self.a.as_of:
            self.emit('WARN', 'PAY-F03 历史后台边界', '历史回归按完整留存列表createdAt截断，不重建已删除单或历史状态；此限制不能充当当时已部署的证据')

    def run(self):
        for code, method in [('E', self.check_e), ('A', self.check_a), ('B', self.check_b), ('C', self.check_c), ('D', self.check_d), ('F', self.check_f)]:
            try:
                method()
            except (ValueError, OSError, KeyError, TypeError) as exc:
                self.emit('BLOCK', 'PAY-' + code + '00 数据未核', str(exc))
        unused = [i for i in range(len(self.exemptions.entries)) if i not in self.exemptions.used]
        if unused:
            self.emit('WARN', 'PAY-A04 未使用豁免', '豁免条目索引%s本轮未命中，请核范围/是否已经修好，勿长期当万能豁免' % unused)
        return self.details


def overlap(a, b):
    start, end = max(a[0], b[0]), min(a[1], b[1])
    return [start, end] if start < end else None


def duration_ms(value):
    s = str(value or '').strip()
    if s.isdigit():
        return int(s) * 1000
    m = re.fullmatch(r'(?:(\d+)d\s*)?(\d+):(\d+):(\d+)', s)
    return (int(m[1] or 0) * 86400 + int(m[2]) * 3600 + int(m[3]) * 60 + int(m[4])) * 1000 if m else None


def strip_cs(code):
    return re.sub(r'//[^\r\n]*|/\*[\s\S]*?\*/|@"(?:[^"]|"")*"|"(?:\\.|[^"\\])*"', '', code)


def cs_method(code, name):
    m = re.search(r'\b(?:public|private|protected)\s+(?:static\s+)?[\w<>]+\s+' + re.escape(name) + r'\s*\([^)]*\)\s*\{', code)
    if not m:
        raise ValueError('无法解析服务端方法（拒绝猜放行）: ' + name)
    depth, start = 1, m.end()
    for i in range(start, len(code)):
        depth += (code[i] == '{') - (code[i] == '}')
        if depth == 0:
            return code[start:i]
    raise ValueError('服务端方法花括号不完整: ' + name)


def query_igame(env='prod'):
    auth_path = pathlib.Path.home() / ('.igame-auth.json' if env == 'prod' else '.igame-auth-dev.json')
    auth = json.loads(auth_path.read_text(encoding='utf-8-sig'))
    host = 'https://webgw-cn.tap4fun.com' if env == 'prod' else 'https://ms-inner-gateway-dev.tap4fun.com'
    ui = 'https://igame.tap4fun.com' if env == 'prod' else 'https://igame-dev.tap4fun.com'
    headers = {'accept': '*/*', 'authorization': 'Bearer ' + auth['token'],
               'clientid': auth.get('clientId') or auth.get('clientid'), 'gameid': str(auth.get('gameId', '1090')),
               'regionid': str(auth.get('regionId', '201')), 'origin': ui, 'referer': ui + '/'}
    all_rows, pages, total = {}, [], None
    for page in range(1, 10001):
        url = host + '/ark/activity/list?' + urllib.parse.urlencode({'pageIndex': page, 'pageSize': 300})
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers, method='GET'), timeout=40) as r:
            d = json.load(r)
        if d.get('success') is not True or not isinstance(d.get('data'), list) or not isinstance(d.get('total'), int):
            raise ValueError('iGame返回失败/未识别分页结构；未核，不作缺单证据')
        if total is None:
            total = d['total']
        elif total != d['total']:
            raise ValueError('iGame读取期间total变化，需重新取完整快照')
        before = len(all_rows)
        for row in d['data']:
            all_rows[str(row['id'])] = row
        pages.append({'index': page, 'received': len(d['data'])})
        if len(all_rows) == total:
            return {'source': host + '/ark/activity/list (GET only; all pages)', 'environment': env, 'captured_at': utc_now(),
                    'complete': True, 'total': total, 'pages': pages, 'orders': list(all_rows.values())}
        if len(all_rows) == before or not d['data']:
            raise ValueError('iGame分页不完整/重复页，拒绝按最近300条报缺单')
    raise ValueError('iGame分页超过上限，未核')

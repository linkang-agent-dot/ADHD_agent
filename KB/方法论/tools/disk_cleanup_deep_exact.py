"""Frozen competitor deep-clean adapter. No discovery or recursive deletion.

Invoked only by disk_cleanup.py auto --approved-plan. Baseline plus option A
must be explicitly authorized; all other options remain outside the allowlist.
"""
import collections
import datetime as dt
import gc
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import stat
import time
import urllib.request

from disk_ffmpeg_hardlink_dedupe import locked, digest
from disk_cleanup_exact_media import allocation, acquire_mutex, free

ROOTS = (r'E:\CompetitorRender', r'E:\CompetitorRender_fromD', r'D:\CompetitorRender')
CENTRAL = r'E:\CompetitorRender\_tools'
CACHE = r'D:\gamelab_cache'
REPARSE = stat.FILE_ATTRIBUTE_REPARSE_POINT


def norm(p):
    return os.path.normcase(os.path.abspath(p))


def below(p, root):
    return norm(p).startswith(norm(root) + os.sep)


def sha(p):
    with open(p, 'rb') as f:
        return digest(f)


def load_bound(p, expected):
    data = Path(p).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('frozen SHA mismatch: ' + str(p))
    return json.loads(data)


def meta(p):
    s = os.lstat(p)
    if not stat.S_ISREG(s.st_mode) or s.st_file_attributes & REPARSE:
        raise ValueError('not a direct regular file: ' + str(p))
    return {'object': [str(s.st_dev), str(s.st_ino)], 'bytes': s.st_size,
            'mtime_ns': s.st_mtime_ns, 'nlink': s.st_nlink}


def same(actual, expected):
    return all(actual[k] == expected[k] for k in ('object', 'bytes', 'mtime_ns') if k in expected)


def no_parent_links(p, checked):
    for parent in Path(p).parents:
        k = norm(parent)
        if k in checked:
            break
        if parent.exists():
            s = parent.lstat()
            if not stat.S_ISDIR(s.st_mode) or s.st_file_attributes & REPARSE:
                raise ValueError('parent is junction/symlink: ' + str(parent))
        checked.add(k)


def manifest(plan):
    with urllib.request.urlopen(plan['online_manifest_url'], timeout=30) as r:
        if r.status != 200:
            raise ValueError('manifest HTTP ' + str(r.status))
        h = hashlib.sha256(r.read()).hexdigest()
    if h != plan['online_manifest_sha256']:
        raise ValueError('online manifest changed: ' + h)
    return h


def pagefiles():
    out = {}
    for d in 'CDE':
        try:
            out[d] = os.stat(d + ':\\pagefile.sys').st_size
        except OSError:
            pass
    return out


def keeper_refs(value):
    if isinstance(value, dict):
        if value.get('keeper'):
            yield value['keeper'], value.get('sha256') or value.get('source_package_sha256')
        for v in value.values():
            yield from keeper_refs(v)
    elif isinstance(value, list):
        for v in value:
            yield from keeper_refs(v)


def load(approval):
    if not approval.get('authority') or approval.get('selected_options') != ['A']:
        raise ValueError('explicit baseline + A authority required')
    plan = load_bound(approval['frozen_plan'], approval['frozen_sha256'])
    options = load_bound(approval['options_plan'], approval['options_sha256'])
    if plan['schema'] != 'competitor_deep_review_v1' or options['schema'] != 'competitor_deep_relax_review_v1':
        raise ValueError('unsupported frozen schema')
    # Planning evidence contains many unselected alternatives and repeated notes.
    # They remain immutable on disk but have no role in exact execution.
    needed = {'schema', 'roots', 'online_manifest_url', 'online_manifest_sha256',
              'candidates', 'stage_before_delete', 'tool_mappings', 'protected_paths',
              'hold_scopes', 'source_verification'}
    for key in list(plan):
        if key not in needed:
            del plan[key]
    for key in list(options):
        if key not in {'schema', 'base_frozen_sha256', 'A', 'inventory_sha256'}:
            del options[key]
    plan['protected_paths'] = list(plan['protected_paths'])
    plan['hold_scopes'] = list(plan['hold_scopes'])
    plan['source_verification'] = {'external_sources': plan['source_verification']['external_sources']}
    gc.collect()
    if options['base_frozen_sha256'] != approval['frozen_sha256']:
        raise ValueError('options refer to another baseline')
    if set(map(norm, plan['roots'])) != set(map(norm, ROOTS)):
        raise ValueError('frozen roots changed')
    proofs = load_bound(options['A']['proof_file'], options['A']['proof_sha256'])
    if proofs['errors']:
        raise ValueError('A has unresolved source errors')
    base = [{**c, 'approved_group': 'baseline'} for c in plan['candidates']]
    extra = [{**c, 'action': 'delete_file', 'approved_group': 'A'} for c in options['A']['items']]
    rows = base + extra
    approved = set(map(norm, approval['approved_paths']))
    paths = {norm(c['path']) for c in rows}
    if len(rows) != len(paths) or paths != approved or len(approved) != len(approval['approved_paths']):
        raise ValueError('approval is not the exact disjoint frozen baseline + A union')
    if set(map(norm, options['A']['paths'])) != {norm(c['path']) for c in extra}:
        raise ValueError('A paths/items differ')
    if set(map(norm, proofs['selected_paths'])) != {norm(c['path']) for c in extra}:
        raise ValueError('A proof coverage differs')
    protected = set(map(norm, plan['protected_paths']))
    holds = tuple(norm(p) + os.sep for p in plan['hold_scopes'])
    roots = tuple(norm(p) + os.sep for p in ROOTS)
    for c in rows:
        k = norm(c['path'])
        if (c['action'] != 'delete_file' or not k.startswith(roots) or
                k in protected or k.startswith(holds) or below(k, CENTRAL)):
            raise ValueError('protected or outside exact leaf scope: ' + c['path'])
    stages = {norm(x['path']): x for x in plan['stage_before_delete']}
    if len(stages) != len(plan['stage_before_delete']):
        raise ValueError('duplicate stage destination')
    for s in stages.values():
        if not below(s['path'], CENTRAL) or s['method'] not in ('copy_source', 'hardlink_source', 'hardlink_staged'):
            raise ValueError('invalid canonical stage node')
    sources = {}
    for proof in proofs['proofs']:
        p = proof['source']
        if not below(p, CACHE) or norm(proof['resolved_source']) != norm(p):
            raise ValueError('A source outside direct cache: ' + p)
        sources[norm(p)] = {'path': p, **{k: proof[k] for k in ('sha256', 'bytes', 'mtime_ns')}, 'A_source': True}
    for p, info in plan['source_verification']['external_sources'].items():
        sources.setdefault(norm(p), {'path': p, **info})
    for c in base:
        for p, h in keeper_refs(c['recovery']):
            if norm(p) in paths:
                raise ValueError('recovery keeper is also being deleted: ' + p)
            if norm(p) not in stages:
                sources.setdefault(norm(p), {'path': p, 'sha256': h})
    for c in extra:
        source = sources.get(norm(c['verified_source']))
        if not source or not source.get('A_source') or source['sha256'] != c['sha256']:
            raise ValueError('A exact source proof missing: ' + c['path'])
    if paths & set(sources):
        raise ValueError('recovery source intersects delete union')
    del options['A']
    gc.collect()
    return plan, options, rows, sources


def cleanup_owned_partial(approval, failed_receipt, rules, execute=False):
    """Revert only interrupted copy temps created by this adapter, never inputs."""
    import disk_cleanup as engine
    import psutil
    plan = load_bound(approval['frozen_plan'], approval['frozen_sha256'])
    receipt_path = Path(failed_receipt)
    failed = json.loads(receipt_path.read_bytes())
    if (failed['result'] != 'STOPPED' or failed['deleted_count'] != 0 or
            failed['frozen_sha256'] != approval['frozen_sha256'] or
            failed['options_sha256'] != approval['options_sha256']):
        raise ValueError('not a zero-deletion interrupted staging receipt')
    stage = plan['stage_before_delete'][failed['stage_count']]
    if stage['method'] != 'copy_source' or not below(stage['path'], CENTRAL):
        raise ValueError('failure was not at an owned copy stage')
    started = dt.datetime.fromisoformat(failed['started']).timestamp()
    stopped = receipt_path.stat().st_mtime
    dest = Path(stage['path'])
    actions = []
    for temp in dest.parent.glob(dest.name + '.staging_*'):
        pid_text = temp.name.rsplit('.staging_', 1)[1]
        if not pid_text.isdigit() or psutil.pid_exists(int(pid_text)):
            continue
        m = meta(temp)
        if m['bytes'] > stage['bytes'] or not started - 2 <= temp.stat().st_mtime <= stopped + 2:
            continue
        no_parent_links(temp, set())
        with locked(stage['source'], False) as src, locked(temp, True) as partial:
            while b := partial.read(64 * 1024):
                if src.read(len(b)) != b:
                    raise ValueError('partial does not match original prefix')
            if execute:
                engine.safe_delete(str(temp), rules, [])
        actions.append({'path': str(temp), 'bytes': m['bytes'], 'deleted': execute, 'reason': 'owned interrupted copy, original prefix verified'})
    out = receipt_path.with_name(receipt_path.stem + ('_owned_partial_cleanup.json' if execute else '_owned_partial_review.json'))
    out.write_text(json.dumps({'failed_receipt': str(receipt_path), 'actions': actions}, ensure_ascii=False, indent=1), encoding='utf-8')
    print('OWNED_PARTIAL_CLEANUP', len(actions), sum(x['bytes'] for x in actions), out, flush=True)
    return actions


def run(args, approval, rules):
    import disk_cleanup as engine
    plan, options, rows, sources = load(approval)
    output = Path(approval['evidence_dir'])
    output.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime('%Y%m%d_%H%M%S')
    name = 'deep_' + ('execute_' if args.execute else 'dryrun_') + stamp
    receipt_path = output / (name + '.json')
    journal_path = output / (name + '.jsonl')
    result = {'started': dt.datetime.now().astimezone().isoformat(), 'execute': args.execute,
              'authority': approval['authority'], 'frozen_sha256': approval['frozen_sha256'],
              'options_sha256': approval['options_sha256'], 'approved_count': len(rows),
              'before_free_bytes': free(), 'before_pagefile_bytes': pagefiles(),
              'deleted_count': 0, 'skipped': [], 'stage_count': 0,
              'released_data_bytes': {'D': 0, 'E': 0}, 'new_copy_bytes': 0,
              'source_count': len(sources), 'journal': str(journal_path)}
    parent_cache = set()
    hash_cache = {}
    prior_ok = False
    if approval.get('preflight_receipt'):
        prior = load_bound(approval['preflight_receipt'], approval['preflight_receipt_sha256'])
        if (prior['frozen_sha256'] != approval['frozen_sha256'] or
                prior['options_sha256'] != approval['options_sha256'] or
                prior['preflight_ok'] != len(rows) or prior['deleted_count'] != 0 or prior['skipped']):
            raise ValueError('resume proof is not a complete zero-deletion SHA preflight')
        prior_ok = True
        result['prior_full_SHA_preflight'] = approval['preflight_receipt']
        result['prior_full_SHA_preflight_sha256'] = approval['preflight_receipt_sha256']

    def save():
        result['after_free_bytes'] = free()
        result['after_pagefile_bytes'] = pagefiles()
        result['volume_free_delta_bytes'] = {d: result['after_free_bytes'][d] - result['before_free_bytes'][d] for d in 'CDE'}
        receipt_path.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')

    def verified(p, expected, exclusive=False, reuse_preflight=False):
        no_parent_links(p, parent_cache)
        m = meta(p)
        if not same(m, expected):
            raise ValueError('identity/size/mtime changed: ' + str(p))
        key = (*m['object'], m['bytes'], m['mtime_ns'])
        with locked(p, exclusive) as f:
            if reuse_preflight and prior_ok and key not in hash_cache:
                # A bound complete preflight proved this exact SHA. Reuse it
                # only after same file ID, size, mtime and fresh deny-write open.
                hash_cache[key] = expected['sha256']
            if key not in hash_cache:
                hash_cache[key] = digest(f)
            if expected.get('sha256') and hash_cache[key] != expected['sha256']:
                raise ValueError('SHA changed: ' + str(p))
            if not same(meta(p), m):
                raise ValueError('changed while hashing: ' + str(p))
        return {**m, 'sha256': hash_cache[key]}

    mutex_k, mutex_h = acquire_mutex()
    try:
        with journal_path.open('a', encoding='utf-8') as journal:
            def event(row):
                journal.write(json.dumps(row, ensure_ascii=False) + '\n')
                journal.flush()

            result['manifest_before'] = manifest(plan)
            print('MANIFEST_OK', flush=True)
            # Evidence is read-only; metadata snapshots cover all existing protected
            # inventory leaves. Historical references missing before this run are not
            # invented as present. Never traverse directory links.
            inventory = Path(approval['frozen_plan']).with_name('inventory.sqlite')
            if sha(inventory) != options['inventory_sha256']:
                raise ValueError('inventory SHA mismatch')
            protected_keys = set(map(norm, plan['protected_paths']))
            protected_snapshot = {}
            with sqlite3.connect('file:' + inventory.as_posix() + '?mode=ro', uri=True) as db:
                for (p,) in db.execute('select path from files'):
                    if norm(p) in protected_keys:
                        try:
                            protected_snapshot[p] = meta(p)
                        except FileNotFoundError:
                            pass
            result['protected_snapshot_count'] = len(protected_snapshot)
            result['hold_scope_count'] = len(plan['hold_scopes'])
            for p in plan['hold_scopes']:
                no_parent_links(str(Path(p) / '_placeholder'), parent_cache)
                if not Path(p).is_dir():
                    raise ValueError('held batch directory missing: ' + p)
            source_snapshot = {}
            for i, (k, source) in enumerate(sources.items(), 1):
                source_snapshot[k] = verified(source['path'], source)
                if i % 500 == 0:
                    print('SOURCE_CHECK', i, '/', len(sources), flush=True)
            result['sources_verified'] = len(source_snapshot)
            print('SOURCES_OK', len(source_snapshot), flush=True)
            good = []
            for i, c in enumerate(rows, 1):
                try:
                    engine.check_deletable(c['path'], rules)
                    verified(c['path'], c, exclusive=True, reuse_preflight=True)
                    good.append(c)
                except (OSError, ValueError, engine.Refuse) as e:
                    skip = {'path': c['path'], 'phase': 'preflight', 'reason': str(e)}
                    result['skipped'].append(skip)
                    event({'status': 'skipped', **skip})
                if i % 2000 == 0:
                    print('TARGET_CHECK', i, '/', len(rows), flush=True)
            result['preflight_ok'] = len(good)
            # All stage sources are checked even in dry-run. Every destination is
            # bound by the immutable stage graph, never by directory discovery.
            for s in plan['stage_before_delete']:
                verified(s['source'], {'object': s['source_object'], 'bytes': s['bytes'],
                                      'mtime_ns': s['source_mtime_ns'], 'sha256': s['sha256']})
                no_parent_links(s['path'], parent_cache)
                if Path(s['path']).exists():
                    verified(s['path'], {'bytes': s['bytes'], 'sha256': s['sha256']})
            if not args.execute:
                result['result'] = 'DRYRUN_VERIFIED'
                save()
                print('RECEIPT', receipt_path, flush=True)
                return result
            result['before_mutation_free_bytes'] = free()
            result['manifest_before_mutation'] = manifest(plan)
            save()
            early_deleted = set()

            def delete_one(c, phase='delete'):
                p = c['path']
                try:
                    no_parent_links(p, set())
                    m = meta(p)
                    if not same(m, c):
                        raise ValueError('changed after preflight')
                    with locked(p, True):
                        if not same(meta(p), m):
                            raise ValueError('changed before unlink')
                        allocated = allocation(p)
                        engine.safe_delete(p, rules, [])
                    released = allocated if m['nlink'] == 1 else 0
                    result['deleted_count'] += 1
                    result['released_data_bytes'][Path(p).drive[0]] += released
                    event({'status': 'deleted', 'path': p, 'group': c['approved_group'], 'phase': phase,
                           'sha256': c['sha256'], 'nlink_before': m['nlink'],
                           'allocated_before': allocated, 'released_data_bytes': released})
                    return True
                except (OSError, ValueError, engine.Refuse) as e:
                    skip = {'path': p, 'phase': phase, 'reason': str(e)}
                    result['skipped'].append(skip)
                    event({'status': 'skipped', **skip})
                    return False

            # A raw inputs have independently verified cache recovery and are not
            # tool copies. When the volume cannot hold the approved canonical
            # copies, release only such approved raw leaves for working space.
            # No tool copy is deleted before ALL canonical tools are verified.
            stage_sources = {norm(s['source']) for s in plan['stage_before_delete']}
            remaining_copy = sum(s['bytes'] for s in plan['stage_before_delete']
                                 if s['method'] == 'copy_source' and not Path(s['path']).exists())
            reserve = max(remaining_copy + 96 * 1024**2, 256 * 1024**2)
            if free()['E'] < reserve:
                raw = sorted((c for c in good if c['approved_group'] == 'A' and
                              Path(c['path']).drive.upper() == 'E:' and norm(c['path']) not in stage_sources),
                             key=lambda c: c['bytes'], reverse=True)
                for c in raw:
                    source = c['verified_source']
                    if not same(meta(source), source_snapshot[norm(source)]):
                        raise ValueError('A cache changed before working-space release')
                    if delete_one(c, 'approved_A_working_space'):
                        early_deleted.add(norm(c['path']))
                    if free()['E'] >= reserve:
                        break
                result['early_A_working_space_count'] = len(early_deleted)
                save()
                print('APPROVED_A_WORKING_SPACE', len(early_deleted), 'E_FREE', free()['E'], flush=True)
                if free()['E'] < reserve:
                    raise ValueError('insufficient canonical-copy working space after approved A inputs')
            staged = set()
            for s in plan['stage_before_delete']:
                dest = Path(s['path'])
                source = s['keeper'] if s['method'] == 'hardlink_staged' else s['source']
                no_parent_links(dest, set())
                if not dest.exists():
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    if s['method'] == 'copy_source':
                        # Keep original intact. A dedicated temp name is never a
                        # cleanup candidate; failure leaves it for a later review.
                        temp = dest.with_name(dest.name + '.staging_' + str(os.getpid()))
                        with locked(source, False) as src, temp.open('xb') as dst:
                            shutil.copyfileobj(src, dst, 64 * 1024)
                        if sha(temp) != s['sha256']:
                            raise ValueError('copied canonical SHA mismatch: ' + str(temp))
                        os.rename(temp, dest)
                        result['new_copy_bytes'] += allocation(dest)
                    else:
                        if s['method'] == 'hardlink_staged' and norm(source) not in staged:
                            raise ValueError('stage graph is not topologically ordered')
                        verified(source, {'bytes': s['bytes'], 'sha256': s['sha256']})
                        os.link(source, dest)
                        if not os.path.samefile(source, dest):
                            raise ValueError('canonical hardlink identity mismatch')
                verified(dest, {'bytes': s['bytes'], 'sha256': s['sha256']})
                staged.add(norm(dest))
                result['stage_count'] += 1
                event({'status': 'staged_verified', **s})
            for m in plan['tool_mappings']:
                if norm(m['shared_path']) not in staged:
                    raise ValueError('tool mapping does not point to verified canonical')
                verified(m['shared_path'], {'sha256': m['sha256']})
            mapping_path = Path(CENTRAL) / 'tool_path_map_20261123.json'
            mapping_data = {'authority': approval['authority'], 'frozen_sha256': approval['frozen_sha256'],
                            'mappings': plan['tool_mappings']}
            if mapping_path.exists() and json.loads(mapping_path.read_bytes()) != mapping_data:
                raise ValueError('existing tool map differs; refusing overwrite')
            if not mapping_path.exists():
                mapping_path.write_text(json.dumps(mapping_data, ensure_ascii=False, indent=1), encoding='utf-8')
            result['tool_mapping_path'] = str(mapping_path)
            result['tool_mapping_count'] = len(plan['tool_mappings'])
            print('STAGING_OK', result['stage_count'], 'MAPPINGS', result['tool_mapping_count'], flush=True)
            result['manifest_before_delete'] = manifest(plan)
            # Recheck all recovery paths immediately before deletion. Keeping a
            # source and deleting another hardlink may reduce source nlink; the
            # source identity, contents and timestamp must remain unchanged.
            for k, source in sources.items():
                if not same(meta(source['path']), source_snapshot[k]):
                    raise ValueError('recovery source changed before deletion: ' + source['path'])
            for i, c in enumerate(good, 1):
                if norm(c['path']) not in early_deleted:
                    delete_one(c)
                if i % 1000 == 0:
                    save()
                    print('DELETED', result['deleted_count'], '/', len(good), 'SKIPPED', len(result['skipped']), flush=True)
            # Fresh hashes, not the preflight cache, prove recovery sources remain.
            hash_cache.clear()
            for i, (k, source) in enumerate(sources.items(), 1):
                verified(source['path'], source_snapshot[k])
                if i % 500 == 0:
                    print('SOURCE_POSTCHECK', i, flush=True)
            result['sources_preserved'] = len(sources)
            changes = []
            for p, expected in protected_snapshot.items():
                try:
                    if not same(meta(p), expected):
                        changes.append({'path': p, 'reason': 'metadata changed'})
                except OSError as e:
                    changes.append({'path': p, 'reason': str(e)})
            result['protected_changes'] = changes
            for s in plan['stage_before_delete']:
                verified(s['path'], {'bytes': s['bytes'], 'sha256': s['sha256']})
            result['manifest_after'] = manifest(plan)
            result['finished'] = dt.datetime.now().astimezone().isoformat()
            result['result'] = 'COMPLETED' if not changes else 'COMPLETED_WITH_PROTECTED_CONCURRENT_CHANGES'
            save()
            print('RECEIPT', receipt_path, flush=True)
            print('SUMMARY', json.dumps({k: result[k] for k in ('result', 'deleted_count', 'skipped', 'released_data_bytes', 'volume_free_delta_bytes')}, ensure_ascii=False), flush=True)
            return result
    except BaseException as e:
        result['result'] = 'STOPPED'
        result['error'] = repr(e)
        save()
        print('STOPPED_RECEIPT', receipt_path, repr(e), flush=True)
        raise
    finally:
        mutex_k.CloseHandle(mutex_h)

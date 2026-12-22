"""Read-only value/exposure audit for an X3 Type29 progress daily-pack instance.

Uses frozen Git objects from the caller's own worktree, a declared unit-price
model, and explicit window assumptions. Never exports, checks out, or mutates
configuration. Output must be outside the worktree. Price/quantity/cadence
evidence remains separate from hypothetical deployment and participation.
"""
import argparse
import csv
import datetime
from decimal import Decimal as D
import hashlib
import io
import json
import pathlib
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--ref', required=True)
    parser.add_argument('--ao', type=int, required=True)
    parser.add_argument('--source-ref', required=True)
    parser.add_argument('--source-ao', type=int, required=True)
    parser.add_argument('--transition-ref')
    parser.add_argument('--units', required=True)
    parser.add_argument('--days', type=int, default=7)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    repo = pathlib.Path(args.repo).resolve()
    out = pathlib.Path(args.out).resolve()
    assert not out.is_relative_to(repo), 'Audit output must be outside the worktree'
    assert args.days > 0
    units_path = pathlib.Path(args.units)
    model = json.loads(units_path.read_text(encoding='utf-8'))
    units = {str(k): D(v['usd']) for k, v in model['items'].items()}
    gpu = D(model['diamonds_per_usd'])
    assert gpu == D(500), 'This case explicitly uses the approved 500-diamond USD model'
    out.mkdir(parents=True, exist_ok=True)
    inputs = {}

    def git(*a):
        return subprocess.check_output(['git', '-C', str(repo), *a])

    def table(ref, name):
        key = f'{ref}:{name}'
        if key in inputs:
            return inputs[key]['rows']
        raw = git('show', f'{ref}:gdconfig/tsv/{name}')
        rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))
        i = next(i for i, row in enumerate(rows) if row and row[0] in ('ID', 'Id'))
        data = [dict(zip(rows[i], row)) for row in rows[i+1:] if row and row[0].isdigit()]
        inputs[key] = {'sha256': hashlib.sha256(raw).hexdigest(), 'rows': data}
        return data

    def reward(ref, group):
        selected = [r for r in table(ref, 'Reward__Reward.tsv') if r['RewardID'] == str(group)]
        assert selected, f'Missing Reward group {group}'
        result = []
        for row in selected:
            assert row['DropType'] == '1' and row['DropPara'] == '10000', 'Not a deterministic direct reward'
            assert not row['MaxNum'] or row['MaxNum'] == row['MinNum'], 'Random quantity requires a separate model'
            item = row['ItemID']
            assert item in units, f'No declared value for item {item}'
            quantity = D(row['MinNum'])
            result.append({'row_id': row['ID'], 'group': str(group), 'item': item,
                           'quantity': quantity, 'unit_usd': units[item],
                           'total_usd': quantity*units[item], 'total_diamonds': quantity*units[item]*gpu})
        return result

    def total(lines):
        return sum((r['total_usd'] for r in lines), D(0))

    def snapshot(ref, aid):
        ao = next(r for r in table(ref, 'ActvOnline__ActvOnline.tsv') if r['ID'] == str(aid))
        assert ao['ActvType'] == '29'
        ap = next(r for r in table(ref, 'ActvPack__ActvPack.tsv') if r['ID'] == ao['ContentID'])
        ids = ap['PackList'].split('|')
        assert len(ids) == len(set(ids))
        allpack = {r['ID']: r for r in table(ref, 'Pack__Pack.tsv')}
        prices = {r['Id']: r for r in table(ref, 'Pack__PackPrice.tsv')}
        packages = []
        for day_index, pid in enumerate(ids):
            pack = allpack[pid]
            assert pack['BuyCount'] == '1' and not pack['TimeCycleID'] and not pack['RepeatTrigger']
            price = prices[pack['Price']]
            lines = reward(ref, pack['Content'])
            cost = D(price['Dollar'])/D(100)
            packages.append({'pack': pid, 'unlock_elapsed_day': day_index,
                             'buy_limit': 1, 'reward_group': pack['Content'],
                             'price_usd': cost, 'recharge_points': int(price['Points']),
                             'guild_gift': pack['GuildGift'], 'lines': lines,
                             'value_usd': total(lines), 'shared_roi': total(lines)/cost})
        assert not ao['PackDailyRefresh'] and not ao['ChainPackID'], 'Daily-reset chain requires a different cadence'
        final = reward(ref, ap['FinalReward'])
        free = reward(ref, ao['DailyReward']) if ao['DailyReward'] else []
        paid_total = sum((p['value_usd'] for p in packages), D(0)) + total(final)
        cost_total = sum((p['price_usd'] for p in packages), D(0))
        amounts = {}
        for line in [line for p in packages for line in p['lines']] + final:
            amounts[line['item']] = amounts.get(line['item'], D(0)) + line['quantity']
        return {'ref': ref, 'ao': str(aid), 'ao_fields': {k: ao.get(k) for k in
                 ['ContentID','TimeController','PackDailyRefresh','ChainPackID','DailyReward','MailID']},
                'actv_pack': {k: ap[k] for k in ['ID','PackList','FinalReward']},
                'packages': packages, 'final': final, 'free_per_reset_day': free,
                'paid_item_totals': amounts, 'paid_value_usd': paid_total,
                'paid_value_diamonds': paid_total*gpu, 'paid_cost_usd': cost_total,
                'shared_roi': paid_total/cost_total}

    current = snapshot(args.ref, args.ao)
    original = snapshot(args.source_ref, args.source_ao)
    transition = snapshot(args.transition_ref, args.ao) if args.transition_ref else None
    assert len(current['packages']) <= args.days
    free_value = total(current['free_per_reset_day'])
    cumulative = {}
    schedule = []
    cost = D(0)
    value = D(0)
    for day in range(args.days):
        today = []
        package = current['packages'][day] if day < len(current['packages']) else None
        if package:
            today += package['lines']
            cost += package['price_usd']
        grant_final = day == len(current['packages'])-1
        if grant_final:
            today += current['final']
        today += current['free_per_reset_day']
        for line in today:
            cumulative[line['item']] = cumulative.get(line['item'], D(0)) + line['quantity']
        value += total(today)
        schedule.append({'activity_day': day+1, 'new_paid_pack': package['pack'] if package else None,
                         'grant_final_once': grant_final, 'day_value_usd': total(today),
                         'cumulative_cost_usd': cost, 'cumulative_value_usd': value,
                         'cumulative_items': dict(cumulative)})
    paid_difference = current['paid_value_usd']-original['paid_value_usd']
    # Original full bundle contains 125 items2022. Expose, do not silently change,
    # this inherited unit constant's influence on the replacement conclusion.
    vip_quantity = original['paid_item_totals'].get('2022', D(0))
    original_without_vip = original['paid_value_usd']-vip_quantity*units.get('2022',D(0))
    vip_break_even = ((current['paid_value_usd']-original_without_vip)/vip_quantity) if vip_quantity else None
    sensitivity = [{'vip_item_usd': v, 'original_paid_value_usd': original_without_vip+vip_quantity*v,
                    'new_minus_original_usd': current['paid_value_usd']-(original_without_vip+vip_quantity*v)}
                   for v in [D(0), D('0.2'), D('0.4')]] if vip_quantity else []
    report = {'created_at': datetime.datetime.now().astimezone().isoformat(), 'repo':str(repo),
              'frozen_ref': git('rev-parse',args.ref).decode().strip(), 'unit_model':model,
              'unit_model_sha256':hashlib.sha256(units_path.read_bytes()).hexdigest(),
              'source_identity':'original actual festival-template AO, not a fictitious historical P3 row',
              'current':current, 'original_festival_template':original, 'transition':transition,
              'window_days_assumed':args.days,
              'cadence':'one instance: five gifts created once with day=i; BuyCount1; final flag once; no daily paid reset',
              'window_assumption':'seven effective daily-free reset claim opportunities; actual deployment not queried',
              'free_claims_assumed':args.days,'free_window_value_usd':free_value*args.days,
              'paid_plus_free_value_usd':current['paid_value_usd']+free_value*args.days,
              'paid_plus_free_item_totals':cumulative,'earliest_full_purchase_schedule':schedule,
              'comparison':{'new_minus_original_usd':paid_difference,
                            'new_minus_original_percent':paid_difference/original['paid_value_usd']*100,
                            'new_minus_transition_usd':current['paid_value_usd']-transition['paid_value_usd'] if transition else None,
                            'key_normalized_025_original_usd':original['paid_value_usd']+original['paid_item_totals'].get('1242',D(0))*(D('0.25')-units.get('1242',D(0)))},
              'vip_sensitivity':{'kind':'hypothetical sensitivity, not alternate factual unit-price assertions',
                                 'break_even_usd_per_item2022':vip_break_even,'scenarios':sensitivity},
              'audience_exposure':{'N_full_purchase_players':{'paid_items_per_N':current['paid_item_totals'],
                                     'paid_and_free_items_per_N':cumulative,
                                     'paid_shared_value_usd_per_N':current['paid_value_usd'],
                                     'paid_and_free_shared_value_usd_per_N':current['paid_value_usd']+free_value*args.days},
                                   'actual_player_count':'not supplied; not presented as a forecast'},
              'side_channels':{'guild201_purchase_triggers':len(current['packages']),
                               'global900_and_eligible902_recharge_points':sum(p['recharge_points'] for p in current['packages']),
                               'scope':'side-channel item and phase evidence must be reported separately; not silently counted as zero'},
              'limitations':['shared budget units are declared comparison conventions, not a unique intrinsic market valuation',
                             'seven-day duration is not a hard config limit: AO TimeController0 uses externally deployed start/end',
                             'nonaligned seven-times24h window may intersect eight daily reset dates: free claims need boundary verification',
                             'another activity instance/refund/reopen is outside the one-instance normal-purchase cap',
                             'no gameplay, deployment, payment, or reward receipt was executed'],
              'input_table_hashes':{k:v['sha256'] for k,v in inputs.items()}}
    def encode(value):
        if isinstance(value,D):
            return format(value,'f')
        raise TypeError(type(value).__name__)
    (out/'calculation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=encode)+'\n',encoding='utf-8')
    print(json.dumps({'paid_value_usd':current['paid_value_usd'],'original_template_value_usd':original['paid_value_usd'],
                      'paid_difference_usd':paid_difference,'paid_plus_free_value_usd':report['paid_plus_free_value_usd'],
                      'paid_item_totals':current['paid_item_totals'],'output':str(out/'calculation.json')},default=encode))


if __name__ == '__main__':
    main()

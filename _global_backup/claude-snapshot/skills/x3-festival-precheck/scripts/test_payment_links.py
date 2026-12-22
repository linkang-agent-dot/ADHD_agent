"""Focused regression tests. Fixture artifacts are retained, not cleaned up."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import types
import unittest
import uuid

from payment_links import Audit, Exemptions, GitSource, cs_method, strip_cs


ARTIFACTS = Path(os.environ.get('PRECHECK_TEST_ARTIFACTS', Path(__file__).parent / 'test-artifacts')) / uuid.uuid4().hex[:8]
ARTIFACTS.mkdir(parents=True)


class Report:
    def __init__(self): self.items = []
    def block(self, code, msg): self.items.append(('BLOCK', code, msg))
    def warn(self, code, msg): self.items.append(('WARN', code, msg))
    def ok(self, code, msg): self.items.append(('OK', code, msg))


class Source:
    root, prefix, requested_ref, commit = ARTIFACTS, '', 'fixture-tip', 'fixture-sha'
    def __init__(self, tables, fks=None, code=''):
        self.data = tables
        self.fks = fks or {}
        self.paths = {name: name for name in tables}
        self.code = code
    def content_map(self): return {'15': ['ActvCrafting'], '86': ['ActvMarble'], '85': ['ActvDigKeys'], '82': ['ActvBpFund']}
    def rows(self, alias, field='ID', value=None, required=True):
        rows = self.data.get(alias, [])
        return rows if value is None else [r for r in rows if str(r.get(field, '')) == str(value)]
    def table(self, alias, required=True):
        return {'rows': self.rows(alias), 'fk': self.fks.get(alias, {})} if alias in self.data else None
    def text(self, path):
        return 'public const int TRIGGER_TYPE_MARBLE = 86;' if path.endswith('ActivityConst.cs') else self.code


def ao(i, typ='15', **kw):
    return dict({'ID': str(i), 'GroupId': '1', 'IsOn': '1', 'ActvType': typ, 'ContentID': str(i), 'TimeController': '0'}, **kw)


def args(**kw):
    return types.SimpleNamespace(**dict({'group': '1', 'ao': '', 'ref': 'fixture-tip', 'prev_group': '',
        'as_of': '2026-11-13T00:00:00Z', 'exemptions': '', 'schedule_json': '',
        'balances_json': '', 'igame_snapshot': '', 'igame_env': 'prod', 'repo': str(ARTIFACTS)}, **kw))


def file(name, data):
    p = ARTIFACTS / (uuid.uuid4().hex[:6] + '-' + name)
    p.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    return str(p)


def audit(tables, fks=None, code='', **kw):
    rep = Report(); a = Audit(Source(tables, fks, code), args(**kw), rep)
    return a, rep


def pack_tables():
    return {'ActvOnline': [ao(1, ActivityBoundPacks='101|102'),
        ao(20, '5', ActvRechargePoints='1', RechargePointPackWhitelist='101'),
        ao(21, '5', ActvRechargePoints='1', RechargePointPackWhitelist='102'),
        ao(22, '39', RechargePointPackWhitelist='101|102')], 'ActvCrafting': [{'ID': '1'}],
        'Pack': [{'ID': str(i), 'IsOn': '1', 'Price': '105', 'GemPrice': '', 'Content': '100'} for i in [101, 102]],
        'Reward': [{'ID': '1001', 'RewardID': '100', 'ItemID': '901', 'ItemType': '1'}],
        'ActvGroupSchedule': [], 'TimeCycle': [],
        'ActvKvkTask': [{'ID': '1', 'Group': '22', 'TaskType': '902'}]}


class PaymentLinkTests(unittest.TestCase):
    def test_cli_requires_explicit_ref_before_any_network(self):
        r = subprocess.run([sys.executable, str(Path(__file__).with_name('precheck.py')), '--repo', str(ARTIFACTS), '--group', '1'], capture_output=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn(b'--ref', r.stderr)

    def test_git_ref_reads_tip_not_working_tree_or_nested_repo(self):
        root = ARTIFACTS / 'git-parent';(root / 'gdconfig/tsv').mkdir(parents=True)
        def git(*xs, cwd=root):
            r = subprocess.run(['git', '-C', str(cwd), *xs], capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout.decode().strip()
        git('init');git('config', 'user.name', 'Fixture');git('config', 'user.email', 'fixture@localhost')
        path=root/'gdconfig/tsv/ActvOnline__ActvOnline.tsv'
        path.write_text('cs\tcs\nint\tint\n\t\n\t\n编号\t组\nId\tGroupId\n1\t1\n', encoding='utf-8')
        git('add', '.');git('commit', '-m', 'fixture tip');tip=git('rev-parse', 'HEAD')
        path.write_text(path.read_text()+'999\t1\n', encoding='utf-8')
        git('init', cwd=root/'gdconfig')
        src=GitSource(root/'gdconfig', tip)
        self.assertEqual([r['ID'] for r in src.rows('ActvOnline')], ['1'])
        self.assertEqual(src.root, root)

    def test_cumulative_whitelist_union_cannot_mask_two_missing_rows(self):
        a, rep = audit(pack_tables());a.check_a()
        bad=[x for x in rep.items if x[0]=='BLOCK' and x[1]=='PAY-A02 cumulative']
        self.assertEqual(len(bad), 2)
        self.assertFalse(any(x[0]=='BLOCK' and x[1]=='PAY-A02 daily' for x in rep.items))

    def test_daily_checked_separately_and_gem_only_excluded(self):
        data=pack_tables();data['ActvOnline'][3]['RechargePointPackWhitelist']=''
        data['Pack'][1]['GemPrice']='10'
        a, rep=audit(data);a.check_a()
        self.assertEqual(set(a.details['pack_sources']), {'101'})
        self.assertTrue(any(x[0]=='BLOCK' and x[1]=='PAY-A02 daily' for x in rep.items))

    def test_bp_fund_server_unlock_pack_not_just_direct_pass_packs(self):
        data={'ActvOnline':[ao(1,'82',ContentID='820004'),ao(2,'5',ActvRechargePoints='1',RechargePointPackWhitelist='820041|820042')],
              'ActvBpFund':[{'ID':'820004','Pack':'820041|820042','ServerRewardGroup':'8205'}],
              'ActvBpFundServerReward':[{'ID':'820501','RewardGroup':'8205','UnlockPack':'820029'}],
              'Pack':[{'ID':p,'IsOn':'1','Price':'105'}for p in ['820041','820042','820029']]}
        fks={'ActvBpFund':{'Pack':'Pack','ServerRewardGroup':'ActvBpFundServerReward.RewardGroup'},'ActvBpFundServerReward':{'UnlockPack':'Pack'}}
        a,rep=audit(data,fks);a.check_a()
        self.assertEqual(set(a.details['pack_sources']),{'820041','820042','820029'})
        self.assertTrue(any(x[0]=='BLOCK' and '820029'in x[2]for x in rep.items))

    def test_sale_window_disjoint_is_excluded(self):
        data=pack_tables();schedule={'activities':[
            {'ao':'1','start':'2026-11-20T00:00:00Z','end':'2026-11-21T00:00:00Z'},
            *[{'ao':str(i),'start':'2026-11-13T00:00:00Z','end':'2026-11-14T00:00:00Z'}for i in [20,21,22]]]}
        a, rep=audit(data, schedule_json=file('schedule.json',schedule));a.check_a()
        self.assertFalse(any(x[0]=='BLOCK' for x in rep.items))

    def test_precise_exemption_removes_only_targeted_gap(self):
        data=pack_tables();e={'version':1,'exemptions':[{'check':'A','kind':'cumulative','ao_ids':['20'],'pack_ids':['102'],'reason':'单模块礼包不计该累充','evidence':'approved fixture decision'}]}
        a, rep=audit(data, exemptions=file('exemptions.json',e));a.check_a()
        bad=[x for x in rep.items if x[0]=='BLOCK']
        self.assertEqual(len(bad),1);self.assertIn('AO 21',bad[0][2]);self.assertEqual(len(a.details['recharge'][0]['exemptions']),1)

    def test_wildcard_or_reasonless_exemptions_rejected(self):
        for e in [{'check':'A','kind':'daily','ao_ids':['*'],'pack_ids':['101'],'reason':'why','evidence':'decision'},
                  {'check':'A','kind':'daily','ao_ids':['22'],'pack_ids':['101'],'reason':'','evidence':'decision'}]:
            with self.assertRaises(ValueError):Exemptions(file('invalid.json',{'version':1,'exemptions':[e]}),0)

    def test_b_missing_cumulative_blocks_daily_and_bp_only_warn(self):
        data=pack_tables();data['ActvOnline']=data['ActvOnline'][:1]
        a,rep=audit(data);a.check_a();a.check_b()
        self.assertTrue(any(x[0]=='BLOCK' and x[1]=='PAY-B01 主玩法累充承接'for x in rep.items))
        self.assertTrue(any(x[0]=='WARN' and x[1]=='PAY-B02 daily配套'for x in rep.items))
        self.assertTrue(any(x[0]=='WARN' and x[1]=='PAY-B02 bp配套'for x in rep.items))
        exemptions={'version':1,'exemptions':[{'check':'B','kind':k,'ao_ids':['1'],'reason':'批准该玩法不设此配套','evidence':'fixture decision'}for k in ['cumulative','daily','bp']]}
        a,rep=audit(data,exemptions=file('b-exemption.json',exemptions));a.check_a();a.check_b()
        self.assertFalse(any(x[0]in ['WARN','BLOCK'] and x[1].startswith(('PAY-B01','PAY-B02'))for x in rep.items))

    def test_missing_expected_ao_and_pack_in_tip_block(self):
        data=pack_tables();data['Pack']=data['Pack'][:1]
        a,rep=audit(data,ao='999');a.check_e()
        self.assertTrue(any(x[0]=='BLOCK' and '999'in x[2] for x in rep.items))
        self.assertTrue(any(x[0]=='BLOCK' and '102'in x[2] for x in rep.items))

    def test_b_other_period_bound_cumulative_cannot_mask_missing_own(self):
        data=pack_tables();data['ActvOnline']=[ao(1,ActivityBoundPacks='101'),ao(3),
            ao(20,'5',ActvRechargePoints='1',RechargePointPackWhitelist='101',DailyReward='100')]
        data['ActvCrafting']=[{'ID':'1','Consume':'901'},{'ID':'3','Consume':'901'}]
        data['ActvGroupSchedule']=[{'ID':'1','IsOn':'1','MainActvID':'3','ActvID':'20'}]
        a,rep=audit(data);a.check_a();a.check_b()
        self.assertTrue(any(x[0]=='BLOCK' and x[1]=='PAY-B01 主玩法累充承接' and 'AO 1 Content'in x[2]for x in rep.items))

    def test_b_daily_via_own_cumulative_is_not_another_gameplay(self):
        data=pack_tables();data['ActvCrafting']=[{'ID':'1','Consume':'901'}]
        data['ActvOnline'][3]['DailyReward']='100'
        data['ActvGroupSchedule']=[{'ID':'1','IsOn':'1','MainActvID':'20','ActvID':'22'}]
        a,rep=audit(data);a.check_a();a.check_b()
        self.assertTrue(any(x[0]=='OK' and x[1]=='PAY-B02 daily配套'for x in rep.items))

    def test_c_server_wrapper_and_comment_false_case(self):
        data={'ActvOnline':[ao(1,'86',RankID='999')],'ActvMarble':[{'ID':'1','ServerRank':'2033'}]}
        method=lambda n,body: 'public void '+n+'(){'+body+'}'
        switch='switch(cfg.ActvType){case ActivityConst.TRIGGER_TYPE_MARBLE: break;}'
        code='public bool CheckCanHaveRank(){'+switch+'return true;}'+''.join(method(n,switch)for n in ['HandleActivityRankInfo','DeleteActivityRankInfo'])+method('SendActivityRankReward','GetLocalSettleRankTypes();')+'private IEnumerable<int> GetLocalSettleRankTypes(){'+switch+'yield break;}'
        a,rep=audit(data,code=code);a.check_c();self.assertFalse(any(x[0]=='BLOCK'for x in rep.items))
        code=code.replace('case ActivityConst.TRIGGER_TYPE_MARBLE:', '/* case ActivityConst.TRIGGER_TYPE_MARBLE: */')
        a,rep=audit(data,code=code);a.check_c();self.assertTrue(any(x[0]=='BLOCK'for x in rep.items))

    def test_d_exchange_not_diamond_and_draw_exact_reward(self):
        data={'ActvOnline':[ao(1,ItemRecycle='901,2100|902,2101')],
              'ActvCrafting':[{'ID':'1','Consume':'901'}], 'ActvExchange':[{'ID':'2','NeedItem':'902'}],
              'Reward':[{'ID':'1','RewardID':'2100','ItemType':'1','ItemID':'1002','MinNum':'1','DropType':'1','DropPara':'10000'},
                        {'ID':'2','RewardID':'2101','ItemType':'1','ItemID':'1002','MinNum':'25','DropType':'1','DropPara':'10000'}]}
        a,rep=audit(data);a.check_d();self.assertEqual([x[0]for x in rep.items],['OK','BLOCK'])
        self.assertEqual(a.details['recycle'][1]['role'],'exchange');self.assertIn('未核',a.details['recycle'][1]['total_exposure'])
        data['Reward'][1].update(ItemID='11001',MinNum='1')
        a,rep=audit(data);a.check_d();self.assertTrue(all(x[0]=='OK'for x in rep.items))

    def test_d_random_drop_is_not_a_deterministic_unit(self):
        data={'ActvOnline':[ao(1,ItemRecycle='901,2100')],'ActvCrafting':[{'ID':'1','Consume':'901'}],
              'Reward':[{'ID':'1','RewardID':'2100','ItemType':'1','ItemID':'1002','MinNum':'1','DropType':'1','DropPara':'5000'}]}
        a,rep=audit(data);a.check_d();self.assertEqual(rep.items[0][0],'BLOCK')

    def test_empty_cumulative_is_global_900_but_nonempty_stays_exact(self):
        data=pack_tables();data['ActvOnline'][1]['RechargePointPackWhitelist']=''
        a,rep=audit(data);a.check_a()
        global_row=next(r for r in a.details['recharge'] if r['ao']=='20')
        self.assertEqual(global_row['mode'],'global_900');self.assertEqual(global_row['missing'],[])
        bad=[r for r in rep.items if r[0]=='BLOCK']
        self.assertEqual(len(bad),1);self.assertIn('AO 21',bad[0][2])

    def test_daily_901_does_not_consume_whitelist_even_when_nonempty(self):
        for wl in ['', '101']:
            data=pack_tables();data['ActvOnline'][3]['RechargePointPackWhitelist']=wl
            data['ActvKvkTask'][0]['TaskType']='901'
            a,rep=audit(data);a.check_a()
            self.assertFalse(any(r[0]=='BLOCK' and 'daily' in r[1] for r in rep.items))
            self.assertEqual(next(r for r in a.details['recharge'] if r['ao']=='22')['mode'],'daily_non_whitelist')
            data['ActvKvkTask'].append({'ID':'2','Group':'22','TaskType':'902'})
            a,rep=audit(data);a.check_a()
            self.assertTrue(any(r[0]=='BLOCK' and r[1]=='PAY-A02 daily' for r in rep.items))

    def test_daily_missing_task_group_is_unverified_not_a_waiver(self):
        data=pack_tables();data['ActvKvkTask']=[]
        a,rep=audit(data);a.check_a()
        self.assertTrue(any(r[0]=='BLOCK' and r[1]=='PAY-A00 daily任务未核' for r in rep.items))

    def test_b_corresponding_global_900_accepts_but_unbound_global_does_not(self):
        data=pack_tables();data['ActvOnline']=data['ActvOnline'][:2]
        data['ActvOnline'][1].update(RechargePointPackWhitelist='',DailyReward='100')
        data['ActvCrafting']=[{'ID':'1','Consume':'901'}]
        a,rep=audit(data);a.check_a();a.check_b()
        self.assertTrue(any(r[0]=='OK' and r[1]=='PAY-B01 主玩法累充承接' for r in rep.items))
        data['ActvOnline'][1]['DailyReward']=''
        a,rep=audit(data);a.check_a();a.check_b()
        self.assertTrue(any(r[0]=='BLOCK' and r[1]=='PAY-B01 主玩法累充承接' for r in rep.items))

    def recycle_exception(self):
        return {'check':'D','kind':'approved_recycle','ao_ids':['1'],'item_id':'8501002','reward_id':'850310',
                'approved_unit':{'1008':1},'reason':'用户批准冒险阅历回收','evidence':'commit fixture',
                'approval_quote':'用户已定：打捞币回收到冒险阅历1008×1','approval_source':'fixture session / timestamp'}

    def test_d_approved_exception_requires_exact_ao_item_reward_and_unit(self):
        data={'ActvOnline':[ao(1,ItemRecycle='8501002,850310')],
              'ActvExchange':[{'ID':'1','NeedItem':'8501002'}],
              'Reward':[{'ID':'1','RewardID':'850310','ItemType':'1','ItemID':'1008','MinNum':'1','DropType':'1','DropPara':'10000'}]}
        for field,value in [(None,None),('ao_ids',['2']),('item_id','8501003'),('reward_id','850311'),('approved_unit',{'1008':2})]:
            e=self.recycle_exception()
            if field:e[field]=value
            a,rep=audit(data,exemptions=file('d.json',{'version':1,'exemptions':[e]}));a.check_d()
            self.assertEqual(rep.items[0][0],'OK' if field is None else 'BLOCK')
            self.assertFalse(a.details['recycle'][0]['rule_pass'])
        e=self.recycle_exception();data['Reward'][0]['MinNum']='2'
        a,rep=audit(data,exemptions=file('d-change.json',{'version':1,'exemptions':[e]}));a.check_d()
        self.assertEqual(rep.items[0][0],'BLOCK')

    def test_d_exception_missing_quote_source_or_wildcard_fails_closed(self):
        for field,value in [('approval_quote',''),('approval_source',''),('reason',''),('evidence',''),
                            ('item_id','*'),('reward_id','*'),('ao_ids',['*']),('approved_unit',{}),
                            ('approved_unit',{'1008':True})]:
            e=self.recycle_exception();e[field]=value
            with self.assertRaises(ValueError):Exemptions(file('d-invalid.json',{'version':1,'exemptions':[e]}),0)

    def test_d_shop_currency_is_exchange_only_with_enabled_consumption_chain(self):
        data={'ActvOnline':[ao(1,ItemRecycle='230015,82062012')],
              'ShopItemCfg':[{'ID':'1603001','IsOn':'1','ShopType':'1603','ConsumeItem':'230015','Price':'30'}],
              'ShopCfg':[{'ID':'1603','IsOn':'1'}],
              'Item':[{'ID':'230015','Name':'节日兑换货币'}],
              'Reward':[{'ID':'1','RewardID':'82062012','ItemType':'1','ItemID':'11001','MinNum':'1','DropType':'1','DropPara':'10000'}]}
        a,rep=audit(data);a.check_d();self.assertEqual(rep.items[0][0],'OK')
        self.assertEqual(a.details['recycle'][0]['role'],'exchange')
        self.assertTrue(a.details['recycle'][0]['purpose_evidence'])
        data['Reward'][0]['ItemID']='1002'
        a,rep=audit(data);a.check_d();self.assertEqual(rep.items[0][0],'BLOCK')
        data['Reward'][0]['ItemID']='11001'
        for alias in ['ShopItemCfg','ShopCfg']:
            disabled=copy.deepcopy(data);disabled[alias][0]['IsOn']='0'
            a,rep=audit(disabled);a.check_d();self.assertEqual(rep.items[0][0],'BLOCK')
            self.assertEqual(a.details['recycle'][0]['role'],'unknown')

    def ticket_case(self, orders, activities=None, child=False):
        data={'ActvOnline':[ao(1)]}
        if child:
            data['ActvOnline'].append(ao(2,'39'));data['ActvGroupSchedule']=[{'ID':'1','IsOn':'1','MainActvID':'1','ActvID':'2'}]
        snap={'source':'test GET snapshot','captured_at':'2026-11-13T00:00:00Z','complete':True,'total':len(orders),'orders':orders}
        kw={'igame_snapshot':file('igame.json',snap)}
        if activities:kw['schedule_json']=file('schedule.json',{'activities':activities})
        a,rep=audit(data,**kw);a.check_f();return a,rep

    def order(self, **kw):
        return dict({'id':10,'activityConfigId':1,'status':5,'createdAt':1794355200000,
                     'startTime':1794528000000,'endTime':1794614400000,'servers':[['1','2']]},**kw)

    def test_f_host_covers_child_and_missing_host_blocks_both(self):
        a,rep=self.ticket_case([self.order()],child=True);self.assertTrue(all(x['pass']for x in a.details['tickets']))
        a,rep=self.ticket_case([],child=True);self.assertEqual(sum(x[0]=='BLOCK'for x in rep.items),2)

    def test_f_must_cover_every_occurrence(self):
        acts=[{'ao':'1','start':1794528000000,'end':1794614400000,'servers':['1','2']},
              {'ao':'1','start':1795132800000,'end':1795219200000,'servers':['1','2']}]
        a,rep=self.ticket_case([self.order()],acts);self.assertFalse(a.details['tickets'][0]['pass'])
        a,rep=self.ticket_case([self.order(),self.order(id=11,startTime=1795132800000,endTime=1795219200000)],acts)
        self.assertTrue(a.details['tickets'][0]['pass'])

    def test_f_shared_child_cannot_pass_when_only_one_host_is_submitted(self):
        data={'ActvOnline':[ao(1),ao(3),ao(2,'39')], 'ActvGroupSchedule':[
            {'ID':'1','IsOn':'1','MainActvID':'1','ActvID':'2'},
            {'ID':'2','IsOn':'1','MainActvID':'3','ActvID':'2'}]}
        snap={'source':'test GET','captured_at':'2026-11-13T00:00:00Z','complete':True,'total':1,'orders':[self.order()]}
        a,rep=audit(data,igame_snapshot=file('multi-host.json',snap));a.check_f()
        child=next(x for x in a.details['tickets']if x['ao']=='2')
        self.assertFalse(child['pass'])

    def test_f_future_created_failed_or_wrong_servers_not_accepted(self):
        act=[{'ao':'1','start':1794528000000,'end':1794614400000,'servers':['1','2']}]
        for order in [self.order(createdAt=1794700800000),self.order(status=14),self.order(servers=[['1']]),
                      self.order(responses=[{'data':'[{"deploy":"failed"}]'}])]:
            a,rep=self.ticket_case([order],act);self.assertFalse(a.details['tickets'][0]['pass'])

    def test_f_partial_snapshot_never_means_no_orders(self):
        p=file('partial.json',{'source':'fixture','captured_at':'2026-11-13T00:00:00Z','complete':False,'total':100,'orders':[]})
        a,rep=audit({'ActvOnline':[ao(1)]},igame_snapshot=p)
        with self.assertRaises(ValueError):a.check_f()


if __name__=='__main__':
    print('retained test artifacts:',ARTIFACTS,flush=True)
    unittest.main(verbosity=2)

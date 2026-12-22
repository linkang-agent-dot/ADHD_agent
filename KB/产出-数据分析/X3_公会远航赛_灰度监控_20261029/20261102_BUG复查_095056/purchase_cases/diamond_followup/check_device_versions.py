import pathlib,json,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8');r=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056\purchase_cases\diamond_followup')
raw=json.loads((r/'client_version_2026-11-01.json').read_text(encoding='utf8'));targets=[]
for x in raw['rows']:
 if '->LoginReq:' not in x['line']:continue
 if not any(s in x['timestamp'] for s in ['T21:30:','T21:40:','T21:44:','T22:01:']):continue
 q=json.loads(x['line'].split('->LoginReq:',1)[1]);ci=q['cInfo']
 keys=['openUDID','newOpenUDID','v1OpenUDID','deviceID','androidID','googleAid','idfa','idfv','thirdPartDeviceID','deviceName','osVersion','cDate','platform','bundleID']
 targets.append({'at_bjt':x['timestamp'],'patchVer':ci['patchVer'],'identity':{k:{'present':bool(ci.get(k)),'sha256':hashlib.sha256(str(ci[k]).encode('utf8')).hexdigest() if ci.get(k) else None} for k in keys},'explicit_install_fields':{k:hashlib.sha256(str(v).encode('utf8')).hexdigest() for k,v in ci.items() if 'install' in k.lower()}})
targets.sort(key=lambda x:x['at_bjt']);assert len(targets)==4
keys=targets[0]['identity'];consistency={k:{'all_present':all(x['identity'][k]['present'] for x in targets),'distinct_hashes':len(set(x['identity'][k]['sha256'] for x in targets)),'identical_in_four_logins':len(set(x['identity'][k]['sha256'] for x in targets))==1} for k in keys}
result={'comparison':'11/1 21:30 high4710 → 21:40/21:44 low4654 →22:01 high4710','logins':targets,'consistency':consistency,'explicit_install_id_available':any(x['explicit_install_fields'] for x in targets),'interpretation':'四次登录的设备标识是否一致见consistency；同一设备关联身份不能单独证明同一安装版本回滚，独立install ID不可用时仍保留同设备重装/安装状态改变可能。'}
(r/'device_version_consistency.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'consistency':consistency,'explicit_install_id_available':result['explicit_install_id_available']},ensure_ascii=False))

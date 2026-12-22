import collections,hashlib,json,os,re,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookJump_CertPreview_重做5416';setup=json.loads((HERE/'worktree.json').read_text(encoding='utf-8'));inv=json.loads((HERE/'inventory.json').read_text(encoding='utf-8'));wt=Path(setup['wt'])
main=(wt/inv['files'][0]).read_text(encoding='utf-8');hand=(wt/inv['files'][1]).read_text(encoding='utf-8')
direct=main.index('            if (IsDirectWindowTab(mActivityDatas[index]))');guard=main.index('if (mAutoSwitchingTab)',direct);fish=main.index('ActvDirectWindowTab.Is(',direct);book=main.index('UIActvCardBookFestivalEntry.OpenFestivalAlbum();',direct)
assert direct<guard<fish<book
assert 'mTabGroupControllerContent.RefreshChildCount(mActivityDatas.Count);' in main and 'mTabGroupControllerContent.SwitchTab(mSelectTabIndex);' in main
assert 'private static readonly (int id, int num)[] CertPreview' not in hand
assert 'EndowHelper.GetPreviewEndowItems(cfg.BpFirstGotRewards)' in hand and 'new List<int>(firstSeen)' in hand
assert hand.index('while (slots.transform.childCount < preview.Count)') < hand.index('view.Refresh(preview[i].id, preview[i].num)')
assert hand.index('            SetCertificateVisible(true);',hand.index('private void OpenCert')) < hand.index('                FitCertPreviewRow(slots,',hand.index('private void OpenCert'))
assert 'layout.enabled = true;' in hand and 'layout.childScaleWidth = true;' in hand
assert 'templateRect.rect.width * Mathf.Abs(templateRect.localScale.x)' in hand
config=json.loads((HERE/'config_preview_proof.json').read_text(encoding='utf-8'));assert config['preview_order_totals']==[[52003,1],[230017,1],[230020,31],[230019,32],[7001,3],[11004,2]]
inspection=json.loads((HERE/'inspection.json').read_text(encoding='utf-8'));node=next(n for n in inspection['nodes'] if n['path'].endswith('/Paper/Rewards'));layout=node['layout'];assert layout['m_Enabled']=='0' and layout['initial_child_count']==4
overrides=layout['nested_prefab_overrides'];assert all(d['m_SizeDelta.x']=='200' and d['m_LocalScale.x']=='0.62' for d in overrides)
geometry=[]
for count in [0,1,4,6,12]:
    spacing=16 if count>4 else 40;total=count*200*.62+max(0,count-1)*spacing;scale=min(1,800/total) if total>0 else 1;assert total*scale<=800.000001
    geometry.append({'count':count,'effective_slot_width_before_row_scale':124,'spacing':spacing,'row_scale':scale,'content_width':total*scale})
(HERE/'static_regression.json').write_text(json.dumps({'auto_guard_before_all_direct_open_paths':True,'latest_fishing_path_retained':True,'preview_config_54_cards_6_items':config['preview_order_totals'],'shared_endow_cache_only_read':True,'clone_before_binding':True,'layout_after_panel_visible':True,'disabled_layout_enabled_with_child_scale':True,'geometry_cases':geometry,'scope':'static code/config/layout proof, not Unity runtime'},ensure_ascii=False,indent=2),encoding='utf-8')
out=Path(r'D:\X3Export\cardbook-jump-certpreview-df-20261112\client_build');assert not out.exists()
cmd=[sys.executable,r'C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py','--root',str(wt),'--out',str(out)]
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env);output=p.stdout.decode('utf-8','replace');(HERE/'compile_wrapper.log').write_text(output,encoding='utf-8');assert p.returncode==0,output[-5000:]
c=json.loads(next(x for x in output.splitlines() if x.startswith('{')));assert c['errors']==0
log=Path(c['log']).read_text(encoding='utf-8');codes=collections.Counter(re.findall(r'\bwarning\s+([A-Z]+\d+)',log));c.update(command=cmd,cwd=str(wt),process_exit=p.returncode,warnings_total=sum(codes.values()),warning_codes=dict(codes),base=inv['base'],source_sha256={f:hashlib.sha256((wt/f).read_bytes()).hexdigest() for f in inv['files']})
(HERE/'compile_receipt.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(c,ensure_ascii=False),flush=True)

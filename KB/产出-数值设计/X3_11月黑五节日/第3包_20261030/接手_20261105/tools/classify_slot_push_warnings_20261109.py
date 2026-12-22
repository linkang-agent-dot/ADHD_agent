from pathlib import Path
import os,sys,subprocess,json,csv,io
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');os.chdir(W);sys.path.insert(0,str(W/'gdconfig/scripts'));import i18n_check as ic
target='c45d33f0dd744490d7cd854998bd5d1f0c66ba7a';env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def raw(path):return subprocess.check_output(['git','-C',str(W),'show',target+':gdconfig/'+path],env=env).decode('utf-8-sig')
text=ic.TEXT_TSV_REL;current_rows=ic.read_tsv(str(W/'gdconfig'/text));target_rows=list(csv.reader(io.StringIO(raw(text),newline=''),delimiter='\t'));current_keys,current_bad=ic.collect_text_keys_from_rows(current_rows);target_keys,target_bad=ic.collect_text_keys_from_rows(target_rows);allow=ic.load_allowlist(ic.DEFAULT_ALLOWLIST);cb={k for _,k in current_bad if k not in allow};tb={k for _,k in target_bad if k not in allow};assert not(cb-tb),cb-tb
refs=ic.check_refs(ic.TSV_DIR,current_keys)['explicit'];proof=[];cache={}
for item in refs:
 filename,line,column,row_id,missing,cell=item
 if filename not in cache:
  tr=list(csv.reader(io.StringIO(raw(filename),newline=''),delimiter='\t'));cr=ic.read_tsv(str(W/'gdconfig'/filename));cache[filename]=(tr,cr)
 tr,cr=cache[filename];ti=tr[5].index(column);ci=cr[5].index(column);tv=next(r for r in tr[6:] if r and r[0]==row_id)[ti].strip();cv=next(r for r in cr[6:] if r and r[0]==row_id)[ci].strip()
 assert tv==cv and missing not in target_keys,(filename,row_id,column,missing,tv,cv)
 proof.append({'file':filename,'ID':row_id,'column':column,'current_line':line,'missing_key':missing,'same_reference_in_fixed_target':True,'key_already_missing_in_fixed_target':True})
out={'current_bad_keys_after_allowlist':len(cb),'target_bad_keys_after_allowlist':len(tb),'new_bad_keys_vs_fixed_target':sorted(cb-tb),'current_explicit_missing_refs':len(refs),'all_missing_refs_inherited_from_fixed_target':True,'reference_proofs':proof,'target':target,'new_unexplained_i18n_issues':0};(O/'推送全量i18n软警告_目标归因.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False),flush=True)

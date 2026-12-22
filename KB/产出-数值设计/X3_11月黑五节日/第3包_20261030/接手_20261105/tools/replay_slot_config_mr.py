"""Split a frozen mixed slot candidate onto a fresh target without touching UI/code.

Dry-run is default. Replay changed TSV cells against their ancestor, retaining
target records verbatim. Text aliases are compared individually; UI keys stay
with their code owner. Exporter prerequisites are explicit cell-independent edits.
"""
import argparse,csv,io,json,hashlib,subprocess
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'数值配置_v1_1502'/'配置MR拆分'
BASE='3632a379b6e160a12cc19377ee3330d533cc080b'
SOURCE='0aec46ef2d0d6afaf8f601b0eec282cfecbd36c8'
DEST=Path('D:/X3Worktrees/bf-slot-config-df-20261106')
BRANCH='feature/bf-slot-config-dev_festival-20261106'

def git(*args):return subprocess.check_output(['git','-C',str(DEST),*args])
def blob(ref,path):
    p=subprocess.run(['git','-C',str(DEST),'show',ref+':'+path],capture_output=True)
    return p.stdout if p.returncode==0 else None
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(row):
    f=io.StringIO();csv.writer(f,delimiter='\t',lineterminator='\n').writerow(row);return f.getvalue()

class Records:
    def __init__(self,raw):
        self.raw=raw;lines=raw.decode('utf-8-sig').splitlines(keepends=True)
        self.rows=[];self.records=[];last=0
        reader=csv.reader(lines,delimiter='\t')
        for row in reader:
            self.rows.append(row);self.records.append(''.join(lines[last:reader.line_num]));last=reader.line_num
    def append(self,row):
        if self.records and not self.records[-1].endswith('\n'):self.records[-1]+='\n'
        self.rows.append(row);self.records.append(enc(row))
    def change(self,i,row):self.rows[i]=row;self.records[i]=enc(row) if row else ''
    def bytes(self):return (b'\xef\xbb\xbf' if self.raw.startswith(b'\xef\xbb\xbf') else b'')+''.join(self.records).encode()
    def ids(self,start=6):
        result={}
        for i,r in enumerate(self.rows[start:],start):
            if r and r[0]:
                assert r[0] not in result,('duplicate business row',r[0])
                result[r[0]]=i
        return result

def text_aliases(t):
    aliases={}
    for i,row in enumerate(t.rows):
        if row and row[0].startswith(('TXT_','Text_','LC_','lc_')):
            for k in row[0].split('|'):aliases.setdefault(k,[]).append((i,row[1:]))
    return aliases

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--apply',action='store_true');args=ap.parse_args()
    assert git('branch','--show-current').decode().strip()==BRANCH
    target=git('rev-parse','HEAD').decode().strip()
    paths=git('diff','--name-only',BASE,SOURCE,'--','gdconfig/tsv').decode().splitlines()
    outputs={};audit=[];conflicts=[];ui=[]
    for path in paths:
        if path.endswith('LocalLanguage__配置.tsv'):
            ui.append({'path':path,'reason':'GiftCoupon UI source strings owned by ed'});continue
        braw=blob(BASE,path);sraw=blob(SOURCE,path);draw=blob(target,path)
        assert sraw is not None
        if braw is None:
            if draw not in (None,sraw):conflicts.append([path,'new table collision']);continue
            outputs[path]=sraw;audit.append({'path':path,'new_table':True,'source_equal':True});continue
        assert draw is not None,path
        b,s,d=map(Records,[braw,sraw,draw]);changes=[]
        if path.endswith('Text__Text.tsv'):
            ba,sa,da=map(text_aliases,[b,s,d]);changed={}
            for k in set(ba)|set(sa):
                bv=[v for _,v in ba.get(k,[])];sv=[v for _,v in sa.get(k,[])]
                if bv==sv:continue
                if not k.startswith('TXT_') or k=='TXT_SlotMachine_Title_3791':
                    ui.append({'key':k,'reason':'UI key; transfer to ed/eb'});continue
                assert len(sv)==1,('changed alias duplicated',k)
                dv=[v for _,v in da.get(k,[])]
                if dv not in (bv,sv):conflicts.append([path,k,'target alias changed']);continue
                if dv!=sv:changed[k]=sv[0]
            for i,row in list(enumerate(d.rows)):
                if not row:continue
                keys=row[0].split('|');hit=set(keys)&set(changed)
                if not hit:continue
                keep=[k for k in keys if k not in hit]
                if len(keys)==1:
                    k=keys[0];d.change(i,[k]+changed.pop(k));changes.append([k,'text values'])
                else:
                    d.change(i,[('|'.join(keep))]+row[1:] if keep else [])
            for k,v in sorted(changed.items()):d.append([k]+v);changes.append([k,'new/split alias'])
            after=text_aliases(d)
            for k in set(ba)|set(sa):
                if k.startswith('TXT_') and k!='TXT_SlotMachine_Title_3791' and [v for _,v in ba.get(k,[])]!=[v for _,v in sa.get(k,[])]:
                    if [v for _,v in after.get(k,[])]!=[v for _,v in sa.get(k,[])]:conflicts.append([path,k,'owned alias not identical to source'])
            owned={x[0] for x in changes}
            for k,v in da.items():
                if k not in owned:assert [x[1] for x in after.get(k,[])]==[x[1] for x in v],('unowned alias changed',k)
        else:
            assert b.rows[5]==s.rows[5]==d.rows[5],('header mismatch',path)
            bm,sm,dm=b.ids(),s.ids(),d.ids();headers=d.rows[5]
            for k in sorted(set(bm)|set(sm)):
                br=b.rows[bm[k]] if k in bm else None;sr=s.rows[sm[k]] if k in sm else None;dr=d.rows[dm[k]] if k in dm else None
                if br==sr or dr==sr:continue
                if br is None:
                    if dr is None:d.append(sr.copy());changes.append([k,'insert'])
                    else:conflicts.append([path,k,'new row ID collision'])
                elif sr is None:
                    if dr==br:d.change(dm[k],[]);changes.append([k,'delete'])
                    else:conflicts.append([path,k,'delete overlap'])
                elif dr is None:conflicts.append([path,k,'missing destination row'])
                else:
                    row=dr.copy()
                    for col in range(max(len(br),len(sr))):
                        bv=br[col] if col<len(br) else '';sv=sr[col] if col<len(sr) else '';dv=row[col] if col<len(row) else ''
                        if bv==sv or dv==sv:continue
                        field=headers[col] if col<len(headers) else str(col)
                        if dv!=bv:conflicts.append([path,k,field,bv,dv,sv]);continue
                        while len(row)<=col:row.append('')
                        row[col]=sv;changes.append([k,field])
                    if row!=dr:d.change(dm[k],row)
        result=d.bytes()
        if result!=draw:outputs[path]=result
        audit.append({'path':path,'source_changes_replayed':changes,'destination_before':sha(draw),'after':sha(result)})
    # Remap only the owned AO rows; reserve proof is kept alongside this plan.
    p='gdconfig/tsv/ActvOnline__ActvOnline.tsv';t=Records(outputs[p]);m=t.ids();ci=t.rows[5].index('ActvType')
    for aid,old,new in [('103791','504','507'),('103792','505','508')]:
        r=t.rows[m[aid]].copy();assert r[ci]==old;r[ci]=new;t.change(m[aid],r)
    outputs[p]=t.bytes()
    # New table validators/docs are configuration infrastructure, never game code.
    prereq=git('diff','--name-only',BASE,SOURCE,'--','gdconfig/Tools','gdconfig/schemas').decode().splitlines()
    for p in prereq:
        if blob(BASE,p) is None:
            assert blob(target,p) in (None,blob(SOURCE,p)),p
            outputs[p]=blob(SOURCE,p)
    # Union additions on target, retaining the parallel server-recharge validator.
    p='gdconfig/Tools/table_exporter/def/actvonline_def.py';raw=blob(target,p);txt=raw.decode()
    anchor='ACTV_TYPE_UNION_RECHARGE_BARGAIN = 503'
    pos=txt.index(anchor);txt=txt[:pos]+('ACTV_TYPE_SLOT_MACHINE = 507  # X3NEW-3791; x3-docs a5fa0b6 registered\nACTV_TYPE_SLOT_MACHINE_DAILY = 508  # daily collector shell; same ContentID\n')+txt[pos:]
    anchor='\tACTV_TYPE_WINE_CUP,\n';assert txt.count(anchor)==1;txt=txt.replace(anchor,anchor+'\tACTV_TYPE_SLOT_MACHINE,\n\tACTV_TYPE_SLOT_MACHINE_DAILY,\n')
    anchor='\telif ActvType == ACTV_TYPE_WINE_CUP:\n';assert txt.count(anchor)==1
    txt=txt.replace(anchor,'\telif ActvType == ACTV_TYPE_SLOT_MACHINE:\n\t\tregister_depend_config_and_val("ActvSlotMachine", contentID, SHEET_NAME)\n\t\tregister_depend_config_and_val("ActvTask.ContentID", contentID, SHEET_NAME)\n\telif ActvType == ACTV_TYPE_SLOT_MACHINE_DAILY:\n\t\tregister_depend_config_and_val("ActvSlotMachine", contentID, SHEET_NAME)\n'+anchor)
    outputs[p]=txt.encode()
    p='gdconfig/Tools/table_exporter/PostProcessData.py';txt=blob(target,p).decode();lines=txt.splitlines(keepends=True)
    ix=next(i for i,v in enumerate(lines) if v.startswith('from actvonline_def import '));lines[ix]=lines[ix].rstrip()+', ACTV_TYPE_SLOT_MACHINE, ACTV_TYPE_SLOT_MACHINE_DAILY\n';txt=''.join(lines)
    anchor='\tSKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_SERVER_RECHARGE_BARGAIN)\n';assert txt.count(anchor)==1
    outputs[p]=txt.replace(anchor,anchor+'\tSKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_SLOT_MACHINE)\n\tSKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_SLOT_MACHINE_DAILY)\n').encode()
    receipt={'goal':'config-only WIP MR preserving target changes and handing UI keys to ed','base':BASE,'source':SOURCE,'target':target,'branch':BRANCH,'type_remap':{'504':507,'505':508},'audit':audit,'ui_owned_excluded':ui,'conflicts':conflicts,'outputs':{p:sha(v) for p,v in outputs.items()}}
    OUT.mkdir(exist_ok=True);(OUT/'replay_plan.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'tables':len(audit),'output_files':len(outputs),'excluded_ui_keys':len(ui),'conflicts':conflicts},ensure_ascii=False))
    if conflicts:raise SystemExit(2)
    if args.apply:
        for p,v in outputs.items():
            dst=DEST/p;original=blob(target,p)
            assert not dst.exists() or dst.read_bytes()==original,('worktree changed since target',p)
            dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(v)
        print('APPLIED configuration only; old mixed WT untouched')

if __name__=='__main__':main()

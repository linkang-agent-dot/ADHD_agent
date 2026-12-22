"""Read package/version/launcher identity from the actual binary Android manifest."""
import argparse,json,struct,zipfile
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
def parse_manifest(apk):
    with zipfile.ZipFile(apk) as archive:
        b=archive.read('AndroidManifest.xml')
        abis=sorted({n.split('/')[1] for n in archive.namelist() if n.startswith('lib/') and n.endswith('.so') and len(n.split('/'))>=3})
    strings=[];events=[];stack=[];off=8
    def u32(x):return struct.unpack_from('<I',b,x)[0]
    def string(i):return strings[i] if i!=0xffffffff else None
    while off<len(b):
        kind,header,size=struct.unpack_from('<HHI',b,off)
        assert size>=header and size>0
        if kind==1:
            count,styles,flags,start,style_start=struct.unpack_from('<5I',b,off+8)
            offsets=struct.unpack_from('<'+'I'*count,b,off+header)
            def length8(pos):
                v=b[pos];return (((v&127)<<8)|b[pos+1],pos+2) if v&128 else (v,pos+1)
            def length16(pos):
                v=struct.unpack_from('<H',b,pos)[0];return (((v&32767)<<16)|struct.unpack_from('<H',b,pos+2)[0],pos+4) if v&32768 else (v,pos+2)
            for pos in offsets:
                pos+=off+start
                if flags&0x100:
                    _,pos=length8(pos);n,pos=length8(pos);strings.append(b[pos:pos+n].decode('utf-8'))
                else:
                    n,pos=length16(pos);strings.append(b[pos:pos+n*2].decode('utf-16le'))
        elif kind==0x0102:
            ns,name,attr_start,attr_size,attr_count=struct.unpack_from('<IIHHH',b,off+16)
            attrs={}
            for i in range(attr_count):
                pos=off+16+attr_start+i*attr_size;ans,aname,raw=struct.unpack_from('<III',b,pos);typ=b[pos+15];value=u32(pos+16)
                attrs[string(aname)]=string(raw) if raw!=0xffffffff else string(value) if typ==3 else bool(value) if typ==0x12 else value
            events.append({'tag':string(name),'attrs':attrs,'parent':stack[-1] if stack else None})
            stack.append(len(events)-1)
        elif kind==0x0103:
            assert stack and events[stack[-1]]['tag']==string(u32(off+20))
            stack.pop()
        off+=size
    manifest=next(e['attrs'] for e in events if e['tag']=='manifest')
    launchers=[]
    for i,e in enumerate(events):
        if e['tag'] not in ['activity','activity-alias']:continue
        for j,f in enumerate(events):
            if f['parent']!=i or f['tag']!='intent-filter':continue
            actions={x['attrs'].get('name') for x in events if x['parent']==j and x['tag']=='action'}
            categories={x['attrs'].get('name') for x in events if x['parent']==j and x['tag']=='category'}
            if 'android.intent.action.MAIN' in actions and 'android.intent.category.LAUNCHER' in categories:
                name=e['attrs']['name'];name=manifest['package']+name if name.startswith('.') else name if '.' in name else manifest['package']+'.'+name
                launchers.append(name)
    return {'package':manifest['package'],'versionName':manifest.get('versionName'),'versionCode':manifest.get('versionCode'),'manifest':manifest,'application':next((e['attrs'] for e in events if e['tag']=='application'),{}),'native_abis':abis,'launcher_activities':launchers,'launch_related':[e for e in events if e['tag'] in ['activity','activity-alias','action','category'] and (e['tag'] in ['activity','activity-alias'] or e['attrs'].get('name') in ['android.intent.action.MAIN','android.intent.category.LAUNCHER'])]}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--apk',type=Path,default=P/'last_asylum_base.apk');ap.add_argument('--out',type=Path,default=P/'apk_identity.json');args=ap.parse_args()
    result=parse_manifest(args.apk)
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False)[:3000])
if __name__=='__main__':main()

import subprocess,csv,io,sys,json
sha='f6c7136e730eebc837eb6152f41d4e798a064cd2';path=sys.argv[1]
s=subprocess.check_output(['git','-C','C:/x3-project','show',sha+':'+path]).decode('utf-8-sig');reader=csv.reader(io.StringIO(s),delimiter='\t');rows=[];last=0
for row in reader:rows.append((last+1,row));last=reader.line_num
header_index=next(i for i,(_,row) in enumerate(rows) if row and row[0].strip().casefold()=='id');header=rows[header_index][1]
if len(sys.argv)==2:print(json.dumps({'columns':header},ensure_ascii=False));raise SystemExit
mode,key,value=sys.argv[2:5];fields=sys.argv[5].split(',') if len(sys.argv)>5 else header;column=header.index(key)
for no,row in rows[header_index+1:]:
 if len(row)<=column:continue
 if (mode=='eq' and row[column]==value) or (mode=='contains' and value in row[column]) or (mode=='ids' and row[column] in value.split(',')):
  print(str(no)+': '+json.dumps({k:row[header.index(k)] if header.index(k)<len(row) else '' for k in fields if k in header},ensure_ascii=False))

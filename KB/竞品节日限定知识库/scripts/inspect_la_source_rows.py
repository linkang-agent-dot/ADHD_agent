from build_eight_skin_catalog import read,old,new
rows=read(old('last_asylum','mapskininfo'));mt={r['id']:r for r in read(new('last_asylum','modelconfigbase'))}
for r in rows:
 if r['id'] in ['1002','1005','1013','1017']:print('SKIN',r,'MODEL',mt.get(r['model']))

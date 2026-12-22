from base import *
import concurrent.futures as futures
probe=d/'probe'
probe.mkdir(exist_ok=True)
(probe/'probe.csproj').write_bytes((d.parent/'T0050/probe/probe.csproj').read_bytes())
def read(f):return (a/f).read_bytes().decode('utf8')
def save(f,v):(a/f).write_bytes(v.encode('utf8'))
def call(name,args,cwd):
 with (d/(name+'.log')).open('wb') as log:
  ret=sp.call(args,cwd=cwd,stdout=log,stderr=sp.STDOUT)
 (d/(name+'.exit')).write_text(str(ret))
 print(name,ret,flush=True)
 return ret
key='lc_cardbook_xmas_collection_received'
def test(name):
 x,y=read(f1),read(f3)
 cap=x[x.index('int dataCount ='):x.index('for (int i = 0; i < dataCount;')]
 titles=re.findall(r'm_TFWTextTitle.text\s*=\s*([^;]+);',y)
 helper=y[y.index('private static string GetCardTitle'):y.index('private void RefreshOne')] if 'private static string GetCardTitle' in y else ''
 assert len(titles)==2
 txt=read(ft).splitlines()
 sale=next(l for l in read(f2).splitlines() if l.startswith('10072161\t')).split('\t')[33]
 row=next((l.split('\t')[3:19] for l in txt if l.startswith(key+'\t')),[])
 print('sale',sale,'languages',len(row))
 src="""class D { public static D I=new(); public int errors; public void Error(string msg){errors++;}}
 class CardMgr {public static CardMgr Instance=new(); public int GetCardBookIdByCardId(int id)=>id==11233701?1081003:1081001;}
 class LocalizationMgr {public static string Get(string k)=>k;}
 class Program {
 class Args {public int ID;public List<int> RewardIDs;}
 """+helper+"""
 static int Count(List<int> cardShopItemList){"""+cap+"""return dataCount;}
 static string One(bool isCard,Args m_Data)=>"""+titles[0]+""";
 static string More(Args m_Data)=>"""+titles[1]+""";
 static int Main(){int fail=0;
 void Check(string label,bool ok){Console.WriteLine(label+" "+ok);if(!ok)fail++;}
 foreach(int n in new[]{0,2,3,6}) Check("slots"+n,Count(new List<int>(new int[n]))==Math.Min(n,3)&&D.I.errors==0);
 var x=new Args{ID=11233701,RewardIDs=new(){11233701,11233701}};
 var other=new Args{ID=1,RewardIDs=new(){1,1}};
 string k="lc_cardbook_xmas_collection_received",old="lc_minigame_get_collection_card";
 Check("one",One(true,x)==k); Check("multiple",More(x)==k);
 Check("other",One(true,other)==old&&More(other)==old);
 Check("unlock",One(false,x)=="lc_minigame_unlock_card_album_title");
 Check("sale",SALE);Check("locale",LANG);return fail;}}"""
 (probe/'Program.cs').write_text(src.replace('SALE',str(sale=='1057').lower()).replace('LANG',str(len(row)==16 and all(row) and row[0]=='获得藏品').lower()),encoding='utf8')
 return call(name,['dotnet','run'],probe)
assert g('branch','--show-current')==br and g('rev-parse','HEAD').startswith('61378cf6c16')
for f in files:
 assert read(f).replace('\r\n','\n').strip()==g('show','HEAD:'+f),f
for ref in ['origin/master','origin/dev_festival',cfbr]:
 for f,pat in zip(files,['','10072161\t','','lc_minigame_get_collection_card\t']):
  def part(ref):return [l for l in g('show',ref+':'+f).splitlines() if l.startswith(pat)]
  print(ref,f,part(ref)==part('15aa421b'))
print(g('log','--oneline','15aa421b..origin/dev_festival','--',f1,f3)[:500])
assert test('red')==5
x=read(f1)
x=x[:x.index('int dataCount =')]+'// 回收页只预览前三件商品，完整列表由商店使用。\r\n            int dataCount = System.Math.Min(cardShopItemList.Count, 3);\r\n            '+x[x.index('for (int i = 0; i < dataCount;'):]
save(f1,x)
y=read(f3)
q='LocalizationMgr.Get("lc_minigame_get_collection_card")'
assert y.count(q)==2
y=y.replace(q,'GetCardTitle(m_Data.ID)',1).replace(q,'GetCardTitle(m_Data.RewardIDs[0])',1)
helper="""        private static string GetCardTitle(int cardId)
        {
            const int holyNightBookId = 1081003;
            return CardMgr.Instance.GetCardBookIdByCardId(cardId) == holyNightBookId
                ? LocalizationMgr.Get("lc_cardbook_xmas_collection_received")
                : LocalizationMgr.Get("lc_minigame_get_collection_card");
        }

"""
save(f3,y.replace('        private void RefreshOne()',helper.replace('\n','\r\n')+'        private void RefreshOne()'))
for f in [f2,ft]:
 v=sp.check_output(['git','show',cfbr+':'+f],cwd=a).decode('utf8')
 if f==f2:
  l=next(l for l in v.splitlines() if l.startswith('10072161\t'))
  assert l.count('9820047')==1
  v=v.replace(l,l.replace('9820047','1057'))
 else:
  assert key not in v
  nl='\r\n' if '\r\n' in v else '\n'
  v=v.rstrip('\r\n')+nl+key+'\tAI\t\t'+'\t'.join('获得藏品|Collectible Received|¡Coleccionable recibido!|Objet de collection obtenu !|Koleksi Diperoleh|Sammlerstück erhalten|소장품 획득|獲得藏品|Предмет коллекции получен|Предмет колекції отримано|コレクションを獲得|Oggetto da collezione ottenuto|Zdobyto przedmiot kolekcjonerski|Colecionável recebido|Koleksiyon Ögesi Alındı|ได้รับของสะสม'.split('|'))+nl
 save(f,v)
with futures.ThreadPoolExecutor(3) as pool:
 jobs=[pool.submit(test,'green'),pool.submit(call,'client',['dotnet','build','GameMainLogic.csproj','--no-restore','-m:1'],a),pool.submit(call,'export',[sys.executable,'-X','utf8','ExportTable.py'],a/'gdconfig/Tools/table_exporter')]
 print([j.result() for j in jobs])

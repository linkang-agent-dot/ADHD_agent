from helper import *
import cv2,shutil
o=t.parent/'T0046'; f=o/'返工'; src=t.parent/'T0024'
cap=cv2.VideoCapture(str(src/'rec_raw/F_圣夜纪念册_作废1.mp4'))
for sec in [7,12]:
 cap.set(cv2.CAP_PROP_POS_MSEC,sec*1000);ok,img=cap.read();assert ok
 cv2.imencode('.jpg',img)[1].tofile(str(f/f'I8_实拍{sec}s.jpg'))
 cv2.imencode('.jpg',cv2.resize(img,(360,int(360*img.shape[0]/img.shape[1]))))[1].tofile(str(o/f'{sec}.jpg'))
for filename,prefix in [('A1_圣夜猎雪_首屏.png','I5_页签_实拍'),('F1_圣夜纪念册_主界面.png','I8_预期返回纪念册'),('F3c_圣夜纪念册_开盒返回后.png','I8_预期开盒返回')]:
 shutil.copyfile(src/'shots'/filename,f/(prefix+'.png'))
for name in ['UIActvMonsterMonopoly','UIActvMainPanel']:
 blocks=re.split('--- !u![0-9]+ &',read(o/(name+'.prefab')))[1:]
 nodes={v.splitlines()[0]:v for v in blocks}
 def val(v,key):
  z=re.search('^  '+key+': (.*)',v,re.M);return z[1] if z else ''
 def ref(v,k):return val(v,k).split('fileID: ')[-1].strip('}')
 def path(i):
  if i=='0':return ''
  v=nodes[i];return path(ref(v,'m_Father'))+'/'+val(nodes[ref(v,'m_GameObject')],'m_Name')
 for i,v in nodes.items():
  if not val(v,'m_Father'):continue
  pth=path(i)
  if not re.search('Stages(/.$|/./Label$|$)|/BossHUD(/Detailed)?$|/Panel$|/TitleList(/View(/Content(/TabItem)?)?)?$',pth):continue
  print(pth,*[val(v,k) for k in ['m_AnchorMin','m_AnchorMax','m_SizeDelta','m_AnchoredPosition']])
  for comp in nodes.values():
   if ref(comp,'m_GameObject')==ref(v,'m_GameObject'):
    print(' '.join(l.strip() for l in comp.splitlines() if re.search('m_(Horizontal|Vertical|Spacing|Text:|RaycastTarget|Viewport|Content:)',l)),end=' ')
  print()
for file in [c/'UI/CollectCard/UICollectCardHost.Festival.cs',c/'UI/CollectCard/UICollectCardHost.cs',c/'UI/CollectCard/UICollectCardHost.Presentation.cs',c/'UI/CollectCard/UICollectCardHost.Pages.cs',c/'UI/Actv/UIActvMonsterMonopoly.Pass6.cs',c/'Modules/UIModule.BackKey.cs']:
 print(file);lines(read(file),'PageBack|TryBack|DrawFestivalDock|StageLabels|ButtonScale|mHost =|anchorMin = Vector2.zero|anchorMax = Vector2.one|IsImmersive =>')

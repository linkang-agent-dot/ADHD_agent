from helper import *
o=t.parent/'T0046';root=o/'tests'
cc=c/'UI/CollectCard'
host=read(cc/'UICollectCardHost.cs')
fest=read(cc/'UICollectCardHost.Festival.cs')
back=read(c/'Modules/UIModule.BackKey.cs')
hud=read(c/'UI/Actv/UIActvMonsterMonopoly.Pass6.cs')
def method(src,name):
 pos=src.index(name);return src[pos:src.index('\n        }',pos)+10]
def one(src,key):return next(l for l in src.splitlines() if key in l)
out="""using System;using System.Collections.Generic;using Logic.Rules;
class UICollectCardHost {
 public bool isActiveAndEnabled=true,mPure=false;public object mModal=null;int mCardId;string mStatusMessage;
 void LeaveView(){} void TogglePure(){mPure=false;}void CloseModal(){mModal=null;}
 public bool dock;void DrawFestivalDock(){dock=true;}bool mFestivalMode=true;
 public Stack<(Page,int)> mTrail=new();public Page mPage;public Request mPending;
"""+one(host,'private enum Page').replace('private','public')+one(host,'private enum Request').replace('private','public')+one(host,'bool IsImmersive =>')+method(host,'public bool TryBack()')+'void Rebuild(bool x){'+one(host,'DrawFestivalDock();')+'}'+(method(host,'internal bool TryFestivalBack()') if 'internal bool TryFestivalBack()' in host else '')+"""
}
class UICollectCardFestival {
 public UICollectCardHost mHost=new();
"""+'\n'.join(l for l in fest.splitlines() if 'internal bool TryFestivalBack()' in l)+"""
}
class Program {
 static object top;static object FindWindowRoot(object t)=>t;
 static object FindCloseButton(object r)=>null; // 普通 Button 无 ButtonScale
 static void Tap(object o){}
 static void HandleBackKey(){
"""+back[back.index('            if (top == null'):back.index('        /// <summary>',back.index('            if (top == null'))].replace('top is UIMain','false')+"""
 class Label{public string text;}
 static int Main(){
 int errors=0;
 foreach(var name in new[]{"LockedPreview","Detail","OpenResult","Share"}){
 var window=new UICollectCardFestival();top=window;var h=window.mHost;
 h.mPage=Enum.Parse<UICollectCardHost.Page>(name);var prev=name=="OpenResult"?UICollectCardHost.Page.BoxShop:UICollectCardHost.Page.FestivalAlbum;
 h.mTrail.Push((prev,0));HandleBackKey();Console.WriteLine($"{name} => {h.mPage} dock={h.dock}");
 if(h.mPage!=prev||!h.dock) errors++;
 }
 var StageLabels=new[]{new Label(),new Label(),new Label()};
 for(int i=0;i<3;i++){"""+one(hud,'StageLabels[i].text =')+"""
 Console.WriteLine($"anchor={MonsterMonopolyHudLayout.BossMilestoneAnchor(i)} text={StageLabels[i].text}");
 if(StageLabels[i].text!=$"{75-i*25}%")errors++;
 }
 return errors;
 }}
"""
(root/'Program.cs').write_text(out,encoding='utf8')
(root/'Layout.cs').write_text(read(c/'Rules/MonsterMonopolyHudLayout.cs'),encoding='utf8')
sys.exit(sp.call(['dotnet','run','--no-restore','--project',str(root/'test.csproj')],cwd=root))

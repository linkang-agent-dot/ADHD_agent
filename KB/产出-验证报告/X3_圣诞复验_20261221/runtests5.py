from pathlib import Path
import subprocess as s
w=Path('C:/x3p-wt-xmas-safe-dev-1221/client/Assets/Scripts/UI')
v=(w/'CollectionPayGacha/UIPayGachaRerun.cs').read_text(encoding='utf-8-sig')
def take(x,y):return v[v.index(x):v.index(y,v.index(x))]
h=Path('reviewTests5')
h.mkdir(exist_ok=True)
(h/'Test.csproj').write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework><NuGetAudit>false</NuGetAudit></PropertyGroup></Project>')
code="""using System; using System.Collections.Generic;using System.Text;
class EndowItemData{public int itemType=1,itemID=1,num=3;}
class EndowHelper{public const int REWARD_ITEM_TYPE_ITEM=1;}
class ItemUtils{public static int GetItemCfgID(int x)=>x;}
class CItem{public string Name="item";public static CItem I(int id)=>id==0?null:new CItem();}
class LocalizationMgr{public static string Format(string k,string name,int n)=>name+n; public static string Get(string n)=>n;}
namespace TFW {class StringBuilderCache {public static IDisposable Acquire(out StringBuilder sb){sb=new StringBuilder();return null;}}}
class UIHelper{public static int tips;public static void PopTips(string s){if(s.Length==0)throw new Exception();tips++;}}
class TEventType{public const int OnEndowReward=1;}class SysOpReason{public const int ITEM_OP_ACTIVITY_PAY_GACHA=1;}
class EventMgr{public static EventMgr I=new EventMgr();public int count; public void FireEvent(int x,List<EndowItemData> items,int y){count+=items.Count;}}
class Test{
 List<EndowItemData> mPendingEndowItems;
 object mSkinHoldTimeout=new(),mSpinSeq; bool mDrawing=true,IsActive=true; int release,refresh;
 void ReleaseSkinPopup()=>release++;void RefreshDrawButton()=>refresh++;
 void Expire(){
"""+take('                mSkinHoldTimeout = null;\n                if (mSpinSeq == null)','            }, false);')+'}\n'+take('        private void FlushEndowItems','        private void KillSpin()')+"""
 static int n;
 static void Check(bool b){if(!b)throw new Exception("case "+(n+1));n++;}
 static void Main(){
 var t=new Test();t.Expire();Check(!t.mDrawing&&t.release==1&&t.refresh==1);
 t=new Test{mSpinSeq=new()};t.Expire();Check(t.mDrawing&&t.release==0&&t.refresh==0);
 t=new Test{IsActive=false};t.Expire();Check(!t.mDrawing&&t.refresh==0);
 t=new Test();t.mPendingEndowItems=new(){new()};t.FlushEndowItems(true);Check(UIHelper.tips==1&&EventMgr.I.count==0);
 t.FlushEndowItems();Check(EventMgr.I.count==0);
 t.mPendingEndowItems=new(){new()};t.FlushEndowItems();Check(EventMgr.I.count==1);
 t.mPendingEndowItems=new(){new(),new(){itemType=2}};t.FlushEndowItems(true);Check(UIHelper.tips==1&&EventMgr.I.count==3);
 t.mPendingEndowItems=new(){new(){itemID=0}};t.FlushEndowItems(true);Check(UIHelper.tips==1&&EventMgr.I.count==4);
 t.mPendingEndowItems=new(){new(){itemID=104011},new(){itemID=1091},new(){itemID=51}};t.FlushEndowItems(false);Check(EventMgr.I.count==7);
 t.FlushEndowItems(false);Check(EventMgr.I.count==7);
 t.mPendingEndowItems=new(){new(){itemID=104011}};t.FlushEndowItems(true);Check(UIHelper.tips==2&&EventMgr.I.count==7);
 Console.WriteLine(n+" passed");}}
"""
(h/'Program.cs').write_text(code,encoding='utf8')
s.run(['dotnet','run','--project',str(h/'Test.csproj'),'--disable-build-servers'],check=True)

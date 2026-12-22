from pathlib import Path

root = Path(__file__).parent
ref = '888ec34f0f6d8d0eb9a42e67705430c504319b25'
original = root.parent
scenario = '''public static class Scenario{
 public static object Run(){
  var results=new List<object>(); var allPassed=true;
  void Check(string name, bool pass, object observed){results.Add(new{name,passed=pass,observed});allPassed&=pass;}
  foreach(var id in new[]{2032,2033,2032,2033}){
   new ActvRank().SelectAndClick(id);
   Check("click_"+id,WndMgr.Last.RankType==id && WndMgr.Last.ActivityID==1 && WndMgr.Last.RankID==1 && WndMgr.LastUI==typeof(UIWorldTrendRank),new{clicked=id,opened=WndMgr.Last.RankType,activity=WndMgr.Last.ActivityID});
  }
  var condition=new ActivityMarbleCondition();
  var (defaultUI,defaultData)=condition.GetActivityRank(1);
  Check("default_main",defaultUI==typeof(UIWorldTrendRank) && ((UIRankData)defaultData).RankType==2032,((UIRankData)defaultData).RankType);
  var (_,nullArgsData)=condition.GetActivityRank(1,(object[])null);
  Check("null_args_main",((UIRankData)nullArgsData).RankType==2032,((UIRankData)nullArgsData).RankType);
  G.Player.Meta.Config.MainRankID=3032;
  var (_,changedMain)=condition.GetActivityRank(1);
  Check("configured_main_not_hardcoded",((UIRankData)changedMain).RankType==3032,((UIRankData)changedMain).RankType);
  G.Player.Meta.Config.MainRankID=2032;
  var (_,extended)=new ExtendedRankCondition().GetActivityRank(1,2033);
  Check("extended_rank_data",extended is UIRankDataEx && ((UIRankData)extended).RankType==2033,extended.GetType().Name);
  G.Player.Meta.Config=null;
  var (missingUI,missingData)=condition.GetActivityRank(1,2033);
  Check("missing_activity",missingUI==null && missingData==null,new{nullUI=missingUI==null,nullData=missingData==null});
  return new{baseRef="__REF__",allPassed,scenarios=results,methodScope="real click/UIHelper/ActivityMeta/base methods plus complete ActivityMarbleCondition; config/player/window plumbing is controlled",nativeUnityRuntimeVerified=false};
 }
}
public class ExtendedRankCondition:ActivityMarbleCondition{public override Type GetActivityRankUIType()=>typeof(UIRank);}
'''.replace('__REF__', ref)
for phase in ['before', 'after']:
    directory = root / phase
    fixture = (original / 'fixture.cs.txt').read_text(encoding='utf-8')
    fixture = fixture[:fixture.index('public static class Scenario{')] + scenario
    fixture = fixture.replace('public Cfg GetActivityCfg(long id)=>new();', 'public Cfg Config=new();public Cfg GetActivityCfg(long id)=>Config;')
    (directory / 'fixture.cs.txt').write_text(fixture, encoding='utf-8')
    program = (original / 'Program.cs').read_text(encoding='utf-8')
    program = program.replace('new CSharpParseOptions(preprocessorSymbols:', 'new CSharpParseOptions(LanguageVersion.CSharp9,preprocessorSymbols:')
    guard = 'if(syntax.GetRoot().DescendantNodes().OfType<MethodDeclarationSyntax>().Any(m=>m.Identifier.Text=="GetActivityRank"))throw new Exception("Unexpected new override; re-evaluate");'
    assert guard in program
    program = program.replace(guard, '')
    program = program.replace('Console.WriteLine(json);', 'Console.WriteLine(json);using var doc=JsonDocument.Parse(json);Environment.ExitCode=doc.RootElement.GetProperty("allPassed").GetBoolean()?0:1;')
    (directory / 'Program.cs').write_text(program, encoding='utf-8')
print('Prepared identical nine-case regression harness for before and after')

# 万圣福箱 阿迪娜→夜玫瑰：物理行操作，断言优先，保 LF，不经 csv.writer
import io,sys
T=r"C:\x3p-wt-hwnr\gdconfig\tsv\\"
def load(f): return io.open(T+f,encoding="utf-8",newline="").read().split("\n")
def save(f,L): io.open(T+f,"w",encoding="utf-8",newline="").write("\n".join(L))
def find(L,key,col=0):
    hit=[i for i,l in enumerate(L) if len(l.split("\t"))>col and l.split("\t")[col]==key]
    assert len(hit)==1,(key,col,len(hit)); return hit[0]
def clone(f,src,new,sets,after=None):
    L=load(f); assert not [l for l in L if l.split("\t")[0]==new],("taken",f,new)
    c=L[find(L,src)].split("\t")
    for k,v in sets.items(): assert k<len(c),(f,k); c[k]=v
    c[0]=new; pos=find(L,after or src)+1; L.insert(pos,"\t".join(c)); save(f,L)
def setc(f,key,col,old,new,keycol=0):
    L=load(f); i=find(L,key,keycol); c=L[i].split("\t"); assert c[col]==old,(f,key,col,c[col],old); c[col]=new; L[i]="\t".join(c); save(f,L)
def setrow_rep(f,key,col,old,new):   # 按首列(行ID)改，用于 Reward 行
    setc(f,key,col,old,new)

SK="血月伪装"; NR="夜玫瑰"
# 1 HeroSkin
clone("Hero__HeroSkin.tsv","102203","104202",{1:"节庆-万圣",2:f"{SK}·{NR}",3:"1042",5:"DK_Img_C_H_42_Skin02",6:"DK_Role_F_42_Skin02",8:"DK_Role_M_42",9:"DK_Role_C_42_Skin02",11:"5304202",12:"220002",16:"射手攻击 <color=#82b03d>{0}</color>"},after="102204")
clone("Hero__HeroSkin.tsv","102204","104203",{1:"节庆-万圣-至尊进阶",2:f"{SK}·{NR}·至尊",3:"1042",5:"DK_Img_C_H_42_Skin03",6:"DK_Role_F_42_Skin03",8:"DK_Role_M_42",9:"DK_Role_C_42_Skin03",12:"220002",16:"射手攻击 <color=#82b03d>{0}</color>",
  17:"DK_img_heros_card_skin_title_supreme_nightrose",19:"DK_img_heros_card_skin_frame_nightrose_104203",22:"104202",23:"5304211|5304212|82027",24:"DK_img_heros_card_skin_bg_nightrose_104203",
  25:"DK_img_heroclub_nightrose_104203_interact_drink_locked_firstframe",26:"DK_img_heroclub_nightrose_104203_interact_whisper_locked_firstframe",27:"DK_img_heroclub_nightrose_104203_interact_intimate_locked_firstframe",28:"DK_img_heroclub_nightrose_104203_interact_frame_bg"},after="104202")
# 2 Item
clone("Item__Item.tsv","5302203","5304202",{1:f"{SK}·{NR}",3:f"使用后可获得{NR}皮肤——{SK}。",8:"104202|-1",20:"DK_Img_C_H_42_Skin02"},after="5302212")
clone("Item__Item.tsv","5302211","5304211",{1:f"{SK}·高级皮肤",3:f"「{SK}·{NR}」至尊套装组件。获得后自动解锁至尊形态皮肤。",8:"104203|-1"},after="5304202")
clone("Item__Item.tsv","5302212","5304212",{1:f"{SK}·主题头像框",3:f"「{SK}·{NR}」至尊套装组件。获得后自动解锁主题头像框。",8:"10097|-1",20:"DK_Img_Player_AvatarFrame_hw_nightrose_supreme"},after="5304211")
for o,n,t,tier,lv in [("82024","82027","117","璀璨冠","radiant"),("82025","82028","118","黄金冠","gold"),("82026","82029","119","白银冠","silver")]:
    L=load("Item__Item.tsv"); c=L[find(L,o)].split("\t")
    clone("Item__Item.tsv",o,n,{1:c[1].replace("月蚀","血月"),8:f"{t}|-1",20:f"DK_icon_global_halloweentitle_nightrose_{lv}"},after="82026" if n=="82027" else str(int(n)-1))
    L=load("PlayerTitle__PlayerTitle.tsv"); c=L[find(L,str(int(t)-3))].split("\t")
    clone("PlayerTitle__PlayerTitle.tsv",str(int(t)-3),t,{1:c[1].replace("月蚀","血月"),2:f"DK_img_Activity_hw_title_nightrose_{lv}",6:f"DK_icon_global_halloweentitle_nightrose_{lv}"},after="116" if t=="117" else str(int(t)-1))
clone("Personalize__PersonalizeAvatarFrameCfg.tsv","10096","10097",{4:"DK_Img_Player_AvatarFrame_hw_nightrose_supreme",9:"血月蝠环"})
# 3 福箱骨架改指向
setc("ActvCrafting__ActvCrafting.tsv","1520",13,"102204","104203")
setc("ActvCrafting__ActvCrafting.tsv","1520",10,"26万圣节-万圣福箱-池1(阿迪娜 W1-W2)","26万圣节-万圣福箱(夜玫瑰 W3)")
setc("ActvCrafting__ActvCraftingReward.tsv","11909",2,"5302203","5304202")
setc("ActvCrafting__ActvCraftingReward.tsv","11909",3,"月蚀猎装·阿迪娜(核心大奖)",f"{SK}·{NR}(核心大奖)")
setc("Reward__Reward.tsv","16107013",3,"5302203","5304202")
L=load("Reward__Reward.tsv"); c=L[find(L,"16107013")].split("\t"); c[4]=f"{SK}·{NR}（基础皮肤·可穿）"; L[find(L,"16107013")]="\t".join(c); save("Reward__Reward.tsv",L)
MAP={"5302211":"5304211","82024":"82027","82025":"82028","82026":"82029"}
for rid in ["16107017","16107018","16107019","16107020","16107024","16107025","16107026","16107030","16107031","16107032","16107036","16107037","16107038","16107042","16107043","16107047","16107048"]:
    L=load("Reward__Reward.tsv"); c=L[find(L,rid)].split("\t"); setc("Reward__Reward.tsv",rid,3,c[3],MAP[c[3]])
setc("ActvExchange__ActvExchange.tsv","135202",3,"5302212","5304212")
# 4 备注名（只改说明文字）
for f,k,col,o,n in [("ActvOnline__ActvOnline.tsv","101041",1,"26万圣节-万圣福箱-池1(阿迪娜 W1-W2)","26万圣节-万圣福箱(夜玫瑰 W3)"),
  ("ActvOnline__ActvOnline.tsv","102262",1,"26万圣节-福箱通行证-W1-W2 阿迪娜","26万圣节-福箱通行证-W3 夜玫瑰"),
  ("ActvOnline__ActvOnline.tsv","101352",1,"26万圣节-万圣珍宝集市-期1 阿迪娜 W1-W2","26万圣节-万圣珍宝集市 夜玫瑰 W3"),
  ("ActvOnline__ActvOnline.tsv","100614",1,"26万圣节-万圣累充(W1-W2 送万圣夜钥匙)","26万圣节-万圣累充(W3 送万圣夜钥匙)"),
  ("ActvOnline__ActvOnline.tsv","103907",1,"26万圣节-每日充值任务(随万圣累充 W1-W2)","26万圣节-每日充值任务(随万圣累充 W3)"),
  ("ActvBattlePassScore__BattlePassScore.tsv","2264",1,"26万圣节-福箱通行证-W1-W2 阿迪娜","26万圣节-福箱通行证-W3 夜玫瑰"),
  ("Rank__RankCfg.tsv","2025",1,"活动-26万圣节-福箱池1(阿迪娜)-全服积分排名","活动-26万圣节-福箱(夜玫瑰)-全服积分排名")]:
    setc(f,k,col,o,n)
for k in range(1005132,1005140): setc("Rank__RankRewardSlotCfg.tsv",str(k),5,"26万圣节-福箱池1(阿迪娜)-全服积分排名","26万圣节-福箱(夜玫瑰)-全服积分排名")
for k in ("130084","130085"):
    L=load("Pack__Pack.tsv"); c=L[find(L,k)].split("\t"); c[2]=c[2].replace("W1-W2 阿迪娜","W3 夜玫瑰"); c[35]=c[35].replace("W1-W2 阿迪娜","W3 夜玫瑰"); L[find(L,k)]="\t".join(c); save("Pack__Pack.tsv",L)
print("done")

"""X3 网页版节日活动 · H5 成品包补丁（不依赖原作者源码）

H5 只有压缩后的 activity.js。这里对它做「精确字符串替换」修前端 BUG：每条补丁要求原文恰好出现 1 次，
否则报错退出（原包更新导致补丁失效时立刻暴露，不会静默不生效）。
  python x3_webactv_patch.py <原activity.js> <输出activity.js>
网关 x3_webactv_devgw.py 提供 activity.js 时自动套用（原文件留在缓存里不动，补丁版另存 activity.patched.js）。

新增补丁：在 PATCHES 里加一条 (编号, 说明, 原文, 新文)；原文尽量带足上下文保证唯一。
"""
import json
import os
import sys

# Unity 自定义组件 TFW.UI.RectTransformScaler（全屏背景「等比铺满」）导出 H5 时被丢掉了，这里补回。
# 数据来自 Unity：各 prefab 里挂该组件的节点路径 → [matchMode(0=MatchWidthOrHeight,1=Expand,2=Shrink), matchWidthOrHeight]
# 换节日/新面板：在 Unity 里重新导出 x3_webactv_rts_map.json（方法见 KB 案子入口文档）
_RTS_MAP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "x3_webactv_rts_map.json"), encoding="utf-8"))

# 与 RectTransformScaler.Handle 同算法：sf 按 matchMode 求，localScale = 1/sf；在 H5 每次排版（tB）之后重算
_RTS_JS = (
    "(__p=>{const __M=" + json.dumps(_RTS_MAP, ensure_ascii=False, separators=(",", ":")) + "[__p.root.dataset.nativePanelSource];"
    "if(__M)for(const[__k,[__md,__mt]]of Object.entries(__M))for(const __e of __p.paths.get(__k)??[]){"
    "const __pa=__e.parentElement,__pw=parseFloat(__pa?.style.width)||0,__ph=parseFloat(__pa?.style.height)||0,"
    "__w=parseFloat(__e.style.width)||0,__h=parseFloat(__e.style.height)||0;if(!__pw||!__ph||!__w||!__h)continue;"
    "const __sf=__md===1?Math.min(__w/__pw,__h/__ph):__md===2?Math.max(__w/__pw,__h/__ph):"
    "Math.pow(2,(1-__mt)*Math.log2(__w/__pw)+__mt*Math.log2(__h/__ph));"
    "const __b=__e.dataset.nativeBasisOrig??(__e.dataset.nativeBasisOrig=__e.dataset.nativeBasis);"
    "__e.dataset.nativeBasis=JSON.stringify(JSON.parse(__b).map(v=>v/__sf));"
    "Ne(__e,parseFloat(__e.style.left)||0,parseFloat(__e.style.top)||0)}})(this),"
)

# 导出 H5 时 X2UniformText 等组件的多语言 key（m_Key/languageKey）被丢，文字停在 prefab 里的英文占位（如弹珠「DRAW」）。
# 数据来自 Unity：各 prefab 带 key 的文字节点路径 → 游戏 LocalizationMgr 取到的中文（x3_webactv_textkeys_cn.json）
_TEXT_MAP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "x3_webactv_textkeys_cn.json"), encoding="utf-8"))
_TEXT_JS = (
    "{const __T=" + json.dumps(_TEXT_MAP, ensure_ascii=False, separators=(",", ":")) + "[e.source];"
    "if(__T)for(const[__k,__s]of Object.entries(__T))for(const __n of this.paths.get(__k)??[]){"
    "const __x=__n.querySelector(':scope>.native-text');"
    "__x&&!/[\\u4e00-\\u9fff]/.test(__x.textContent)&&(__x.textContent=window.__X3LANG?.R?.[__s]??__s)}}"
)

PATCHES = [
    (
        "P0a-多语言(界面数据)",
        "H5 内嵌的界面数据只有中文；解析时先过 x3_webactv_lang.py 生成的语言包（window.__x3L_ee，没注入时原样 JSON.parse）",
        "const ee=JSON.parse(",
        "const ee=(window.__x3L_ee||JSON.parse)(",
    ),
    (
        "P0b-多语言(配置快照)",
        "同上，配置快照（活动名/道具名/礼包名/各表文本）走 window.__x3L_fb",
        "const fB=JSON.parse(",
        "const fB=(window.__x3L_fb||JSON.parse)(",
    ),
    (
        "P1-签到补签价",
        "签到底部「立即完成」价格写进了不存在的 TxtPrice 节点，界面一直显示模板默认 350；补写真实价格节点",
        'e.text("Root/Animation/UIBtnGemUnlock/TxtPrice",I?.ReSignCost??0)',
        'e.text("Root/Animation/UIBtnGemUnlock/TxtPrice",I?.ReSignCost??0),'
        'e.text("Root/Animation/UIBtnGemUnlock/CostBg/cost/title",ce(String(I?.ReSignCost??0)))',
    ),
    (
        "P2-拜访礼包价",
        "万圣之约礼包价格写进了漏一层 UIBtnPurchase 的路径，界面显示模板默认 US$17.99；改走通用购买按钮绑定（金砖图标/钻石档同其他礼包）",
        'e.text(i+"/Pack/Btn/UIBtnCurrency/bg/title",n?.prices?.[f(l)]??"")',
        'e.text(i+"/Pack/Btn/UIBtnCurrency/bg/title",n?.prices?.[f(l)]??""),Sa(t,e.find(i+"/Pack/Btn/UIBtnPurchase"),n,f(l))',
    ),
    (
        "P3a-链式礼包翻页(头)",
        "阶梯礼包窗写死只显示 PackList 前 3 档，买完前 3 档后面档位网页里买不到；改为以「第一个未买档」为中心的 3 档窗口",
        'i.slice(0,3).forEach((c,r)=>{const o=e.find("Animation/Content/"+["Blue","Purple","Yellow"][r]);',
        '(__w=>i.slice(__w,__w+3).forEach((c,__r0)=>{const r=__r0+__w;const o=e.find("Animation/Content/"+["Blue","Purple","Yellow"][__r0]);',
    ),
    (
        "P3b-链式礼包翻页(尾)",
        "同上：闭合窗口 IIFE，窗口起点 = clamp(第一个未买档-1, 0, 档数-3)",
        'M&&(M.style.filter=m||s?"grayscale(1)":"")})}function WB(',
        'M&&(M.style.filter=m||s?"grayscale(1)":"")}))((()=>{const k=i.findIndex(x=>Number(n[x]??0)<1);'
        'return Math.max(0,Math.min(k<0?i.length-3:k-1,i.length-3))})())}function WB(',
    ),
    (
        "P5-链式礼包列表滚动",
        "福箱等「活动豪礼」列表（UIChainPack）把滚动设在外层 LoopScroll，外层被内容撑满不会滚，裁切的 Viewport 又不能滚 ⇒ 第 4 档起被裁掉、滑不动；让 Viewport 可滚",
        'const D=o.find("Root/LoopScroll");',
        'const D=o.find("Root/LoopScroll"),__v=o.find("Root/LoopScroll/Viewport");'
        '__v&&(__v.style.overflowY="auto",__v.style.pointerEvents="auto");',
    ),
    (
        "P6-导入缩小的图不当图集裁",
        "Unity 导入时被最大尺寸等比缩小的图（如扭蛋机机身 546x1124→497x1024），图块尺寸记的是缩后像素，导出的却是原图；"
        "H5 见尺寸不等就当成图集子块放大裁切，整张放大约 10%，机身上画的按钮座/顶盖与按钮、预览框错位。"
        "图块从 (0,0) 起且宽高缩放比一致时视为整图，不裁",
        '(M.width!==E.naturalWidth||M.height!==E.naturalHeight)&&(s.style.backgroundSize=',
        '(M.width!==E.naturalWidth||M.height!==E.naturalHeight)&&!(M.x===0&&M.y===0&&'
        'Math.abs(E.naturalWidth/M.width-E.naturalHeight/M.height)<.01)&&(s.style.backgroundSize=',
    ),
    (
        "P7-背景等比铺满(RectTransformScaler)",
        "福箱/累充/弹珠/每日礼包/万圣之约/大富翁/典藏/酒窖的全屏背景在游戏里按 RectTransformScaler 等比放大铺满屏幕，"
        "H5 导出丢了这个组件，背景只画 1080x1920，上下露底、构图不对；排版后按同算法补缩放",
        'tB(this.root,(i,n,l)=>this.resize(i,n,l),Ne),',
        'tB(this.root,(i,n,l)=>this.resize(i,n,l),Ne),' + _RTS_JS,
    ),
    (
        "P8-列表复制行不清旧",
        "任务列表等用 _a 复制模板行时只追加不删除，H5 每 2 秒刷新一次就多一份；容器是自动竖排的，于是越刷越长、"
        "残留旧状态（已领显示「领取」），半透明阴影叠多层成黑线。复制前先删同模板同序号的旧行",
        'function _a(t,e,A,a,i){const n=t.cloneNode(!0);return n.style.display="",Ne(n,a,i),n.dataset.nativeClone=String(A),e.append(n),n}',
        'function _a(t,e,A,a,i){const __o=t.dataset.nativePath+"#"+A;for(const __c of Array.from(e.children))'
        '__c.dataset&&__c.dataset.nativeCloneOf===__o&&__c.remove();'
        'const n=t.cloneNode(!0);return n.style.display="",Ne(n,a,i),n.dataset.nativeClone=String(A),'
        'n.dataset.nativeCloneOf=__o,e.append(n),n}',
    ),
    (
        "P9-特权行按配置显示",
        "累充等任务面板顶部「购买后可获得限时特权 / 专属商城」游戏里只在 ActvOnline.Privilege>0 时显示（UIActvTaskTemplate.RefreshView），"
        "H5 从不处理这个节点，沿用 prefab 默认显示；按同条件隐藏",
        'function Es(t,e){const A=t.activity;for(const a of e.panel.nodes){',
        'function Es(t,e){const A=t.activity;for(const a of e.panel.nodes)/\\/UIPrivilege$/.test(a.path)&&'
        '(e.elements.get(a.id)?.style&&(e.elements.get(a.id).style.display=Number(t.config.config?.Privilege)>0?"":"none"));'
        'for(const a of e.panel.nodes){',
    ),
    (
        "P10-整页缩放改 zoom（消九宫格接缝黑线）",
        "H5 把 1080 宽的舞台用 transform:scale 缩到窗口大小，九宫格背景（border-image）各块在小数像素上分别光栅化，"
        "缩小后块间露出细缝透出深色底 = 卡片上的「黑线」。改用 CSS zoom 按实际像素重新排版绘制，不再有缝",
        't.style.transform=`scale(${e.scale})`,t.dataset.nativeCanvas=JSON.stringify(e),e}',
        't.style.transform="none",t.style.zoom=String(e.scale),t.dataset.nativeCanvas=JSON.stringify(e),e}',
    ),
    (
        "P11-奖励格数量加 x",
        "游戏里奖励格（UIItemTemplate，走 UIHelper.SetEndowItemBasicInfo）数量显示为「x20」，H5 显示「20」；"
        "只改 UIItemTemplate 格子且数量为纯数字的（其他格子如 CommonItemShow 游戏里本来就不带 x）",
        'const E=bB(a,A,{...r,...n}),M=I("amountText");',
        'const E=(__v=>/\\/UIItemTemplate$/.test(e.dataset.nativePath||"")&&!/^UIActvExchange\\//.test(e.dataset.nativePath||"")'
        '&&/^[\\d,]+$/.test(__v)?"x"+__v:__v)(bB(a,A,{...r,...n})),M=I("amountText");',
    ),
    (
        "P12-通行证等级条",
        "积分通行证顶部「N级 a / b」和进度条 H5 没实现（只写了原始分数，等级停在模板默认 2级）；"
        "服务端按客户端 UIActvBattlePassScore 同算法下发 data.webBpView，这里照写",
        'e.text("Root/Animation/Content/Level/Slider/Text",ce(t.activity.data.progressScore??0)),A&&zI(t,e)}',
        'e.text("Root/Animation/Content/Level/Slider/Text",ce(t.activity.data.progressScore??0));'
        '{const __v=t.activity.data.webBpView;if(__v&&__v.levelText!==void 0){'
        'e.text("Root/Animation/Content/Level/Level/Text",__v.levelText),'
        'e.text("Root/Animation/Content/Level/Slider/Text",__v.sliderText),'
        'e.text("Root/Animation/Content/Title/Level/Num",String(__v.level));'
        'const __f=e.find("Root/Animation/Content/Level/Slider/Fill Area/Fill")?.querySelector(":scope>.native-image");'
        '__f&&(__f.style.clipPath=`inset(0 ${(1-Math.max(0,Math.min(1,Number(__v.sliderValue)||0)))*100}% 0 0)`)}}'
        'A&&zI(t,e)}',
    ),
    (
        "P13-未完成任务按钮置灰",
        "实机：任务未完成、不可领时显示灰色「领取」；prefab 里 btn_locked 是绿底，游戏运行时置灰，H5 没做 ⇒ 看着像可领",
        'g0(d,"btn_locked",!y.received&&!y.canClaim&&!y.canJump);',
        'g0(d,"btn_locked",!y.received&&!y.canClaim&&!y.canJump);{const __l=KA(d,"btn_locked");__l&&(__l.style.filter="grayscale(1)")}',
    ),
    (
        "P14-每日礼包终极奖励按奖励组展开",
        "ActvPack.FinalReward 是 Reward 组 ID（如 40625=钥匙x100），H5 当成道具 ID 直接显示 ⇒ 大图成了别的物品 x1；"
        "实机（UIActvSchedulePack → ItemUnitView.Refresh(FinalReward)）按奖励组显示，改为先展开取首项",
        'r0(t,e.find(p),Number(A.FinalReward),1),',
        '(__r=>r0(t,e.find(p),__r?.id??Number(A.FinalReward),__r?.num??1))(un(t,A.FinalReward)[0]),',
    ),
    (
        "P15-丢失多语言 key 的文字补中文",
        "X2UniformText 等的本地化 key 导出时丢失，界面显示 prefab 英文占位（弹珠按钮 DRAW 等）；"
        "面板建好后按 Unity 导出的 路径→中文 表补上，只替换不含中文的占位，后续渲染逻辑照常覆盖动态文字",
        'const I=()=>this.requestLayout();this.observer=new MutationObserver(',
        _TEXT_JS + 'const I=()=>this.requestLayout();this.observer=new MutationObserver(',
    ),
    (
        "P16-换图时清掉占位白底",
        "prefab 里没贴图的 Image 节点（如预购首档 MainIcon）H5 画成纯白色块，脚本换图（Lo）只设 backgroundImage 不清底色 ⇒ 透明图下面露白底；"
        "实机换 sprite 后整块按图渲染，没有白底",
        'Object.assign(A.style,{backgroundImage:`url("${e}")`,backgroundSize:"100% 100%",backgroundPosition:"center",border:"none",borderImage:"none",filter:"none",opacity:"1"})}',
        'Object.assign(A.style,{backgroundImage:`url("${e}")`,backgroundColor:"transparent",backgroundSize:"100% 100%",backgroundPosition:"center",border:"none",borderImage:"none",filter:"none",opacity:"1"})}',
    ),
    (
        "P16b-换图时清掉占位白底(xn)",
        "同 P16，另一个换图函数 xn（预购主图等走它）",
        'Object.assign(i.style,{backgroundImage:`url("${A}")`,backgroundSize:"100% 100%",backgroundPosition:"center",border:"none",borderImage:"none"})}function Kt(',
        'Object.assign(i.style,{backgroundImage:`url("${A}")`,backgroundColor:"transparent",backgroundSize:"100% 100%",backgroundPosition:"center",border:"none",borderImage:"none"})}function Kt(',
    ),
    (
        "P17-挚礼节日版进度文字",
        "挚礼（UIActvCumRecharge 节日皮）显示的是 Page/Layout/text_count（「再购买 x/y 立刻获得」那行），"
        "H5 只写 CumRechargeGallery/text_count ⇒ 一直显示 prefab 占位 8,888/9,999；"
        "实机 FormatCountText 按「未达成红/达成绿」色标写同一份 进度/目标，这里照写",
        'e.text(c+"/text_count",`${ce(i?.progressValue??i?.progress??0)}/${ce(i?.totalProgress??0)}`)',
        'e.text(c+"/text_count",`${ce(i?.progressValue??i?.progress??0)}/${ce(i?.totalProgress??0)}`),'
        '(__p=>{const __t=Number(i?.totalProgress??0),__k=__p<__t?"Text_Actv_Wonder_Task_Red":"Text_Actv_Wonder_Task_Green";'
        'e.text("Root/Animation/Page/Layout/text_count",(ee.localization?.[__k]??"{0}/{1}").replace("{0}",ce(__p)).replace("{1}",ce(__t)))})'
        '(Number(i?.progressValue??i?.progress??0))',
    ),
    (
        "P18-暴露弹珠物理（测试用）",
        "把 H5 内的弹珠物理模拟函数挂到 window.__x3Vm，供 x3_webactv_marble_physics.py 逐角度对照配置里的标定落点（ExpectSlot）；不改任何行为",
        "async function Vm(t,e,A={}){",
        "window.__x3Vm=(...__a)=>Vm(...__a);async function Vm(t,e,A={}){",
    ),
    (
        "P19-限时抢购倒计时文案 key",
        "H5 取的 TXT_ActvFlashSale_WindowEnd/NextStart 游戏里不存在，永远落到中文兜底；改用客户端 UIActvFlashSale 同款 EndIn/StartIn（多语言包里有）",
        'UA("TXT_ActvFlashSale_WindowEnd","本场剩余"):UA("TXT_ActvFlashSale_NextStart","距离下场开始")',
        'UA("TXT_ActvFlashSale_EndIn","本场剩余"):UA("TXT_ActvFlashSale_StartIn","距离下场开始")',
    ),
    (
        "P20-挚礼皮肤名多语言",
        "挚礼大图标题取的是 H5 媒体清单里的中文皮肤名；按语言包反查表换成目标语言",
        'e.text("TextTitle",l.name)',
        'e.text("TextTitle",window.__X3LANG?.R?.[l.name]??l.name)',
    ),
    (
        "P21-拜访礼包获奖条件",
        "万圣之约「需拥有XX装扮」H5 没写，停在 prefab 占位「需拥有圣诞酒馆装扮」（中文页也错）；"
        "照客户端 UIActvVisitPack：Text_Actv_Visit_Stage_Reward_tip 填礼包名",
        'e.text(i+"/Pack/PackName",l.Name)',
        'e.text(i+"/Pack/PackName",l.Name),e.text(i+"/Reward/Rewardcondition",UA("Text_Actv_Visit_Stage_Reward_tip","需拥有{0}装扮",Je(l.Name)))',
    ),
    (
        "P4-全屏背景",
        "配置 FullBg 的活动（扭蛋机等）背景节点不叫 Root/BG 且默认隐藏，界面露出木纹底；按 FullBg 显示面板顶层 BG 并贴活动背景图",
        'e.image("Root/BG",le(t.catalog,t.config.background));',
        'e.image("Root/BG",le(t.catalog,t.config.background));'
        'if(t.config.config?.FullBg){const __b=e.panel.nodes.find(x=>x.name==="BG"&&x.path.split("/").length===2);'
        '__b&&(e.active(__b.path,!0),e.image(__b.path,le(t.catalog,t.config.background)))}',
    ),
]


def apply(src: str) -> str:
    out = src
    for pid, _, old, new in PATCHES:
        n = out.count(old)
        if n != 1:
            raise SystemExit(f"[patch] {pid} 原文命中 {n} 次（应为 1），H5 包可能已更新，补丁需重做")
        out = out.replace(old, new)
    return out


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src = open(sys.argv[1], encoding="utf-8").read()
    open(sys.argv[2], "w", encoding="utf-8").write(apply(src))
    for pid, desc, _, _ in PATCHES:
        print(f"applied {pid}: {desc}")


if __name__ == "__main__":
    main()

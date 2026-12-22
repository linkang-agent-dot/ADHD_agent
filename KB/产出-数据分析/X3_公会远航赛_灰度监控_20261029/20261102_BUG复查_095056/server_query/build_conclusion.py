import pathlib,json,hashlib,datetime as dt,re,sys
sys.stdout.reconfigure(encoding='utf-8');R=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056\server_query');TZ=dt.timezone(dt.timedelta(hours=8))
def read(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf8')
interface=[]
for n in ['integrate_interfaces.json','integrate_interfaces_p2.json','integrate_interfaces_p3.json']:
 d=read(n);assert d['success'] and d['total']==207;interface.extend(d['data'])
assert len(interface)==207 and len({x['interfaceId'] for x in interface})==207
custom=read('custom_functions.json');gm=read('gm_config_all.json');routes=read('current_frontend_route_titles.json');assert custom['success'] and len(custom['data'])==23 and gm['success'] and len(gm['data'])==253
frontend=[]
for p in sorted((R/'frontend').glob('*')):
 if p.is_file():frontend.append({'file':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
save('frontend_manifest.json',frontend)
coverage={'installed_route_metadata':{'modules':32,'file':'C:/Users/linkang/.agents/skills/igame-skill/igame-routes.json','modules_inspected':['toolbox','infoSearch','playerManage','menu','configuration','admin/customConfig','_common']},'prod_interface_registry':{'endpoint':'GET /ark/integrate/function/interface/game/config/page','pages':[1,2,3],'page_size':100,'rows':[100,100,7],'total':207,'unique_interface_ids':207},'custom_function_registry':{'endpoint':'GET /ark/custom-function-config/function/page','rows':23},'gm_templates_registry':{'endpoint':'GET /ark/gm-config/all','rows':253,'interpretation':'仅配置模板元数据，无新增GM操作'},'current_frontend':{'html_url':'https://igame.tap4fun.com/','api_host':'https://webgw-cn.tap4fun.com','environment':'prod','runtime':'runtime.6e3b036e.js','index':'index.bbbb5aa0.js','vendor':'4921.4bea5e34.js','target_lazy_chunks':['6287.4c86ba06.js (GM update)','9016.ace96bf5.js (GM config)','common.5dbdf496.js'],'matched_static_route_title_pairs':len(routes),'scope':'抽取当前主bundle可匹配的path/title，读取相关GM懒页；不是穷尽所有项目/所有懒加载页面/外部工具。'},'legacy_menu_route':{'endpoint':'GET /ark/game/menus','response_http_status_field':read('game_menus.json').get('status'),'result':'404；当前前端仍引用同路径，未猜替代路径'}}
save('coverage.json',coverage)
conclusion={'generated_at':dt.datetime.now(TZ).isoformat(),'goal':'定位用户所指“服务器查询”的现役CLI/API契约，只读当前公会远航赛状态','phase':'contract_discovery_complete_waiting_exact_entry_identifier','verdict':'ENTRY_CONTRACT_NOT_LOCATED_IN_VERIFIED_SCOPE','summary':'当前已核范围中未定位可读取ActivityMeta/GuildRegatta实体的通用服务器查询入口。没有找到不等于平台绝对不存在该功能；缺的是用户所指通道的具体菜单/URL，不是读取授权。','coverage':coverage,
'confirmed_findings':['本机32模块路由未提供独立serverQuery/query-operate；toolbox仅GM/自动操作/语言/白名单，infoSearch为账号订单。','X3生产接入接口207条已按三页完整去重读取；自定义功能定义23条、GM配置模板253条均已只读读取，没有定位到所需通用实体查询契约。','官方当前prod静态HTML明确API_HOST=webgw-cn、RUNTIME_ENV=prod；已读取主bundle及GM update/config相关懒页并做Unicode解码后检索。','主bundle匹配216条静态path/title，包含服务器管理、玩家查询、日志、GM；该范围未找到服务器查询或serverQuery/queryServer/query-operate/funcName通用调用契约。','所读GM页面提供配置操作/自定义GM，不能把已有6994/6995审批接口更名为直接服务器查询。','旧GET /game/menus返回404；未猜替代路径。'],
'contracts_identified_but_not_the_requested_state_query':[
{'route':'_common/toolbox_interface_config/getList','method':'GET','path':'/ark/integrate/function/interface/game/config/page','params':{'pageIndex':'integer','pageSize':'integer'},'source':'installed describe + actual three-page successful responses','side_effects':'只读取接入接口配置元数据'},
{'route':'admin/customConfig/getFunctionData','method':'GET','path':'/ark/custom-function-config/function/page','params':{'pageIndex':1,'pageSize':100},'source':'installed describe + actual successful response','side_effects':'只读取自定义功能定义'},
{'route':'toolbox/gm/getGMConfigAll','method':'GET','path':'/ark/gm-config/all','params':{},'source':'installed describe + current frontend GM form + actual successful response','side_effects':'只读取253个GM配置模板，未执行命令'}],
'source_confirmation_boundary':{'fixed_master':'b5630381ff322b0de5f61095bae9b30e3ef39206','searched_paths':['client/Assets/Scripts/CSSharedHotfix/Common/Server~/Module/Ark','client/Assets/Scripts/CSShared/Common/Server~/Modules','server/GameServer.Hotfix/Module','server/GameServer/Modules'],'searched_identifiers':['QueryHandler','QueryPlayerInfo','ServerQuery','query-operate','服务器查询'],'result':'没有找到与尚未定位的前端查询契约可对应的handler，未将无关侦察数据查询当运营实体查询。源码纯读字段链/DBSlave投影由另一agent独立核实并交root；本产物不冒充已建立网络通道。'},
'not_proven':['用户所指“服务器查询”实际属于当前iGame内置菜单、项目自定义接入、其他环境或另一官方工具。','通用查询的准确endpoint、请求字段、路由到指定服的方式、表达式/方法名约束、返回封装。','2086290/2280或2599280/2660当前活动实体状态；本轮没有发起业务状态查询。'],
'network_actions':{'official_frontend_static_fetch':True,'registry_and_configuration_GETs':True,'player_state_business_queries':0,'new_gm_submissions':0,'gm_approval_actions':0,'gm6994_6995_detail_polls':0,'customer_messages':0,'browser_or_CDP_or_Playwright':False},
'next_step':'待用户提供所指菜单路径或URL后，先将其页面/官方接口定义映射到已由另一agent确认的只读字段/DBSlave查询链；核对准确契约后由root统一协调执行两名玩家的最小投影，避免重复。当前不再猜接口或全站扫描。',
'actual_changes':{'product_code':'none','configuration':'none','production_business_data':'none','jira':'none','customer_messages':'none','new_files_only':str(R)},
'validation':{'registry_pagination':'PASS: 207 total, 207 unique, 100+100+7','custom_functions':23,'gm_template_definitions':253,'static_route_title_pairs':216,'current_frontend_sources_sha256':'frontend_manifest.json','no_unverified_query_execution':True},
'evidence':[{'file':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(R.glob('*.json')) if p.name!='conclusion.json']}
save('conclusion.json',conclusion)
md='''# “服务器查询”契约发现：等待具体入口

在已核范围内尚未定位可直接查询远航赛实体的通道；**这不表示平台绝对没有此功能**。缺少用户所指菜单/URL，读取授权已明确，不需重新申请。

已核范围：

- 本机32模块路由，重点toolbox、infoSearch、playerManage、menu及自定义接入。
- X3生产接口管理207条，3页100+100+7，207个interfaceId唯一；自定义功能23条；GM模板253条。
- 官方当前prod HTML、主bundle `index.bbbb5aa0.js`、runtime、vendor及GM update/config/common相关懒加载脚本。HTML确认API_HOST为webgw-cn。
- 主bundle抽到216条静态path/title；当前范围有服务器管理/玩家查询/日志/GM，没有定位到“服务器查询”或通用表达式调用契约。没有仅凭旧32模块索引判不存在。
- 旧`GET /ark/game/menus`实返404，当前前端也仍引用此路径；没有猜替代接口。

本轮网络行为只有官方静态代码读取及配置元数据GET：**玩家业务状态查询0次、新GM0次、审批0次、6994/6995轮询0次、客服消息0次**。未使用浏览器、CDP或Playwright，未改业务数据。

另一agent已核对只读字段/DBSlave链，本轮未把源码getter当成已打通的外部通道。下一步拿到用户具体入口后，核准确endpoint、参数与handler，再由root统一执行两名玩家的最小投影；不再猜路径或全站扫描。

覆盖与原件见`coverage.json`、`frontend_manifest.json`、207接口三页、自定义定义与GM模板文件；机器结论为`conclusion.json`。
'''
(R/'findings.md').write_text(md,encoding='utf8');print(json.dumps({'conclusion':str(R/'conclusion.json'),'total_interfaces':207,'business_queries':0,'status':conclusion['verdict']},ensure_ascii=False))

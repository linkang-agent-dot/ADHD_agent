import json,collections,sys,re
sys.stdout.reconfigure(encoding='utf-8')
SNAP="C:/ADHD_agent/CodexMemory/reports/_repeatlog_snapshot_20260904.jsonl"
lines=open(SNAP,encoding='utf-8').read().splitlines()
rows=[json.loads(l) for l in lines[1207:] if l.strip()]
print('snap lines',len(lines),'window',len(rows),collections.Counter(r['kind'] for r in rows))
c=collections.Counter(r['key'] for r in rows if r['kind']=='errata')
R=[
 ("L11-errata-readme", r"errata_readme|readme_path|kb_and_errata_path_drift|kb_path_codex_alias"),
 ("L12-memory-truesrc", r"codex_memory_path|timecycle_memory_path|dws_skill_引用的_doc_md_路径不存在"),
 ("L13-path-verify", r"skill_path_case_mismatch|memcard_helper_path|test_tool_path_assumption|PackageCache|媒体后处理工具调用前先验存在性|optional_missing_path|debugutils_global_path_stale|漏加_client_前缀|nonexistent_unity_search_root|未验证_bash_可用性|未验证检疫挖洞_shader_路径|X3配置检索再次使用未经验证|prefab_文件名按目录名猜错|处理Unity孤儿meta前未先验存在|anniv_common硬编码旧TSV根目录|CSShared事件文件路径|本地3080热重载日志路径"),
 ("L18-foreach", r"foreach|空管道语法|pipeline_after_foreach"),
 ("L19-exitcode", r"zero_match|git_status_outside_repo|空输出直接_Trim|rg终止符阻断后续过滤"),
 ("L20-quote", r"template_collided|nested_quotes|colon_after_variable|smart_apostrophe|单引号参数内夹|引号被错误转义|反引号|for_each_ref格式分隔符|window_size_被逗号|no_textencoder|secret_interpolation_block|New_Object_未求值|归档复制误用LiteralPath|join_path_array|URL_中变量后紧跟问号|cmdlet参数连写|动态ffmpeg标签插值|模板变量被误转义|用_like匹配TSV表头|string_Template_把报告金额|Chinese_literal_path_mojibake|内联脚本语法与重复JSON键|字典推导式条件位置|二次Substring未复用边界|inline_git_in_expr|表达式内嵌git"),
 ("L22-grfal-params", r"call_grfal|tool_info|compress_video_py_需要显式_input|image_resize_把竖图|媒体任务验收帧字段名假设错误|search_tables_py_误加不存在"),
 ("L23-encoding", r"hook_json_encoding|UTF8模式|report_html_verify_windows_encoding|unicode_filename|cv2_unicode|中文路径抽帧|CRLF误判CSharp补丁|porcelain分块未清理CR"),
 ("L24-magick", r"imagemagick|magick"),
 ("L29-rg-opts", r"rg_windows_path_line_parse|rg路径参数误用通配符|rg_双横线|短横线开头的字面量|git_grep误用ripgrep|rg文件筛选参数放在路径后|rg过滤参数写在路径之后|rg_的_g_参数位置|路径通配符"),
 ("L30-bigrepo", r"夹带未验证根|夹带未验证目录|rg_x3_client_timeout|窄搜|Select_String_导致内存不足"),
 ("L35-browser-race", r"screenshot_write_race|screenshot_getitem_race|mcp_screenshot_windows_json_path|未复核PlayMode就调用ScreenCapture"),
 ("L36-browser-file", r"browser_finalize_unknown_prior_tab|web_click_遇到_text_markdown|web_open_新拼接_fal_endpoint|Chrome扩展隐藏file_input|Browser_DOM_点击_node_id|安全的URL检查"),
 ("L40-applypatch", r"apply_patch|prefab本地化补丁误改相邻字段|Prefab重复字段补丁|补丁分隔"),
 ("L42-checkpoint", r"checkpoint_concurrent_patch_conflict"),
 ("L54-iface-guess", r"tsv_edit|只看父级help|poll_grfal_no_help|eval参数名误用|console_subcommand|base_url|editor_reload|重载参数类型|FindByFullPath|no_nested_member_argument|mcp_stdio_helper_requires_pwsh|describe_media_video_returns_vid|giftdata_result_shape|editorprefs|wait_api|Transform_Find|DisplayKey_注册名|GetComponent不能获取|AssetDatabase_GUID|DebugUtils_project参数|AVPro播放器属性名|运行时配置表不要假设存在|按扩展类签名误判|x3_prefab_rect_dump|NewGiftInfoNtf命名空间|CMechaSkin_漏引入|旁挂任务只读列表传_ref"),
 ("NEW-git-subcmd", r"Git_restore_稀疏目录|git_stash_show|lfs_fetch_不接受裸分支名|不支持_fetch_object_id|LFS_指针内容误判|git_log_follow_路径参数|merge_tree_输出的_tree_object|临时索引校验未指定基线"),
 ("L55-gitlab", r"gitlab_token|GitLab_API项目路径编码|Git凭据password|GitLab令牌可合配置MR|GitLab空MR数组|GitLab_MR_create_returned_empty|GitLab项目流水线列表接口权限"),
 ("L56-subagent", r"media_worker_interrupted|agent_type|fork_turns"),
 ("L78-timeout", r"timeout|Jolt代理登录超时|Jolt导表服务连接超时|强制刷新在PlayMode切换期超时|初始化未结束就读status|poll_loop_exceeded|poll_timeout_budget|needs_console|telnet首次连接命令落在上下文初始化|telnet_GM_创建第二个活动时|pre_push_AI_超时未回收|UGit_进程锁住_git|bridge_disconnected_during_bytes"),
 ("L79-x3tsv", r"ConvertFrom-Csv|X3TSV|多列表头TSV|text_tsv_readonly|多语言TSV合并|X3_TSV_解析器硬编码_ID_表头|Text_TSV在rebase时重写|尾部空列|尾空列"),
 ("L80-exporttable", r"exporttable|ProtoGen混包|ProtoGen_Junction|GenCSharp|隔离导表临时设置X3_CLIENT_ROOT"),
 ("L81-worktree", r"MakeLink|ALLUSERSPROFILE|稀疏worktree|稀疏_worktree|稀疏客户端|worktree未检出client子模块|worktree_前未检查磁盘余量|新worktree自动产生换行脏改动|assets_editor_cannot_reference_unity_ui|dirty_gdconfig_submodule|隔离_worktree_目录被环境清除|Start_Process_dotnet_run_在隔离worktree|merge_tsv_audit硬编码|完整worktree仍调用sparse_checkout_list|stash完成后按旧状态移动未跟踪文件"),
 ("L82-unity-window", r"reload_compiles_but_start_play|Refresh_自动编译|Play_Mode内连续刷新|recompile重载期返回空HTTP|重编译前探测遇到空_HTTP|Unity_MCP重编译报错|Unity重载窗口未先探活|WndMgr_Show后需等窗口Shown"),
 ("L83-mcp-eval", r"mcp_eval|MCP_eval|invoke_chain|CMemorialCard|eval嵌套调用|简化eval误用typeof|无法解析_UnityEngine|wndmgr_namespace|OnPointerClick|泛型类型名|泛型语法|UIWidget子节点绑定|eval不支持赋值表达式|eval调用重载方法|eval链式调用返回目标类型|execute_code误返回void|eval_parser_rejects_verbatim|client_py_invoke|用client_eval链式读取|invoke_chain未切换接口|HTTP_MCP_invoke_chain"),
 ("L72-push", r"dev_push_race|dev_direct_push|push非快进|pre_push_check缺远端ref|误把同名分支传给客户端仓|ReloadGameServer成功但验收正则误判"),
 ("MEDIA", r"SBS|三底合成|remove_background|check_task_安全失败|whisper_generated_second_head|temp_reference_disappeared|memorial_face_not_integrated|native_1360x2048|主城贴图透明验收|memorial_reformat|CG2选中ID被跨任务|hero_quality_dev_scope|stopped_at_code_without_behavior|柳柳|纪念卡|安全拦截|透明|GPT透明提示词|定格图|视频|角色|皮肤|人类伪装|主城|礼包主图|门头|装饰框|头衔共用小图标|DK|ICON|图标|海盗船展示图"),
 ("NEW-jenkins", r"Jenkins匿名直触|jolt_verify_Jenkins_service_timeout"),
 ("NEW-tty", r"Windows_TTY_会话创建失败"),
 ("NEW-data", r"ai_to_sql|ods_user_asset|datain|Datain|数仓账号误走原表结构探测|付费三指标连接明细|新增分析查询后验证器固定数量"),
 ("NEW-igame", r"igame|iGame"),
 ("NEW-policy", r"policy_block|策略拦截|未预检码率被hook拦截"),
 ("NEW-jira", r"Jira_JQL|X3NEW_BUG点已解决|误把关联X3NEW更新时间"),
 ("NEW-gm", r"GMAddItem|GM检索|GM参数必须传运行时|dev_festival新Telnet|telnet_hotfix|gameserver_etcd_stale_lease|GameServer_telnet"),
 ("BIZ-understanding", r"误判|误解|误归|误算|误用|误接|误混|误当|误做|误设计|误暴露|误全部|误加|错|漏|不应|需先|应以|不能只|擅自|过度强调|未先|只写|沿用|复用|口径|统计|范围|清单|数量|价值锚点|折扣|付费|奖励|活动|排期|配置"),
]
agg=collections.Counter(); detail=collections.defaultdict(list); un=[]
for k,v in c.items():
    for n,pat in R:
        if re.search(pat,k,re.I):
            agg[n]+=v; detail[n].append((v,k)); break
    else: un.append((v,k))
print('--- errata mapped per rule')
for n,v in agg.most_common(): print(f"{v:4d}  {n}")
print('mapped',sum(agg.values()),'unmapped',sum(v for v,_ in un))
for v,k in sorted(un,reverse=True)[:30]: print('  UNMAPPED',v,k)
print('--- top detail for key rows')
for n in ("L81-worktree","L18-foreach","L29-rg-opts","L83-mcp-eval","L79-x3tsv","L54-iface-guess"):
    print(f"  == {n}")
    for v,k in sorted(detail[n],reverse=True)[:12]: print("    ",v,k[:90])

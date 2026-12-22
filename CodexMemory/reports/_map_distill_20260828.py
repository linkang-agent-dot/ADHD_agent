import json,collections,sys,re
sys.stdout.reconfigure(encoding='utf-8')
SNAP=r"C:\ADHD_agent\CodexMemory\reports\_repeatlog_snapshot_20260828.jsonl"
lines=open(SNAP,encoding='utf-8').read().splitlines()
rows=[json.loads(l) for l in lines[758:] if l.strip()]
print('snap lines',len(lines),'window',len(rows),collections.Counter(r['kind'] for r in rows))
c=collections.Counter(r['key'] for r in rows if r['kind']=='errata')
R=[
 ("L11-errata-readme", r"errata_readme|readme_path|kb_and_errata_path_drift|kb_path_codex_alias"),
 ("L12-memory-truesrc", r"codex_memory_path|timecycle_memory_path"),
 ("L13-path-verify", r"skill_path_case_mismatch|memcard_helper_path|test_tool_path_assumption|PackageCache|媒体后处理工具调用前先验存在性|optional_missing_path|debugutils_global_path_stale|漏加_client_前缀|nonexistent_unity_search_root|未验证_bash_可用性"),
 ("L18-foreach", r"foreach|空管道语法|pipeline_after_foreach"),
 ("L19-exitcode", r"zero_match|git_status_outside_repo|空输出直接_Trim"),
 ("L20-quote", r"template_collided|nested_quotes|colon_after_variable|smart_apostrophe|单引号参数内夹|引号被错误转义|反引号|for_each_ref格式分隔符|window_size_被逗号|no_textencoder|secret_interpolation_block|New_Object_未求值|归档复制误用LiteralPath|join_path_array"),
 ("L22-grfal-params", r"call_grfal|tool_info"),
 ("L23-encoding", r"hook_json_encoding|UTF8模式|report_html_verify_windows_encoding|unicode_filename|cv2_unicode|中文路径抽帧"),
 ("L24-magick", r"imagemagick|magick"),
 ("L29-rg-opts", r"rg_windows_path_line_parse|rg路径参数误用通配符|rg_双横线|短横线开头的字面量|git_grep误用ripgrep"),
 ("L30-bigrepo", r"夹带未验证目录|rg_x3_client_timeout"),
 ("L35-browser-race", r"screenshot_write_race|screenshot_getitem_race|mcp_screenshot_windows_json_path"),
 ("L36-browser-file", r"browser_finalize_unknown_prior_tab"),
 ("L40-applypatch", r"apply_patch_拼接缺少换行|prefab本地化补丁误改相邻字段|Prefab重复字段补丁"),
 ("L42-checkpoint", r"checkpoint_concurrent_patch_conflict"),
 ("L54-iface-guess", r"tsv_edit|只看父级help|poll_grfal_no_help|eval参数名误用|console_subcommand|base_url|editor_reload全局参数位置|重载参数类型|FindByFullPath|no_nested_member_argument|mcp_stdio_helper_requires_pwsh|describe_media_video_returns_vid|giftdata_result_shape|editorprefs|wait_api|Transform_Find|DisplayKey_注册名|GetComponent不能获取|AssetDatabase_GUID|DebugUtils_project参数"),
 ("NEW-git-subcmd", r"Git_restore_稀疏目录|git_stash_show|lfs_fetch_不接受裸分支名|不支持_fetch_object_id|LFS_指针内容误判"),
 ("L55-gitlab", r"gitlab_token|GitLab_API项目路径编码|Git凭据password|GitLab令牌可合配置MR|GitLab空MR数组"),
 ("L56-subagent", r"media_worker_interrupted"),
 ("L78-timeout", r"timeout|Jolt代理登录超时|强制刷新在PlayMode切换期超时|初始化未结束就读status|poll_loop_exceeded|poll_timeout_budget|needs_console"),
 ("L79-x3tsv", r"ConvertFrom-Csv|X3TSV|多列表头TSV|text_tsv_readonly|多语言TSV合并"),
 ("L80-exporttable", r"exporttable|ProtoGen混包"),
 ("L81-worktree", r"MakeLink|ALLUSERSPROFILE|稀疏worktree|worktree未检出client子模块|worktree_前未检查磁盘余量|新worktree自动产生换行脏改动|assets_editor_cannot_reference_unity_ui|dirty_gdconfig_submodule"),
 ("L82-unity-window", r"reload_compiles_but_start_play|Refresh_自动编译|Play_Mode内连续刷新|recompile重载期返回空HTTP|重编译前探测遇到空_HTTP|Unity_MCP重编译报错"),
 ("L83-mcp-eval", r"mcp_eval|MCP_eval|invoke_chain|CMemorialCard|eval嵌套调用|简化eval误用typeof|无法解析_UnityEngine|wndmgr_namespace|OnPointerClick|泛型类型名|泛型语法|UIWidget子节点绑定"),
 ("L72-push", r"dev_push_race|dev_direct_push|push非快进|pre_push_check缺远端ref|误把同名分支传给客户端仓"),
 ("MEDIA", r"SBS验收|三底合成|remove_background|check_task_安全失败|whisper_generated_second_head|temp_reference_disappeared|memorial_face_not_integrated|native_1360x2048|主城贴图透明验收|memorial_reformat|CG2选中ID被跨任务|hero_quality_dev_scope|stopped_at_code_without_behavior"),
 ("NEW-jenkins", r"Jenkins匿名直触"),
 ("NEW-tty", r"Windows_TTY_会话创建失败"),
 ("NEW-data", r"ai_to_sql|ods_user_asset|datain"),
 ("NEW-igame", r"igame_gm_default_dev"),
 ("NEW-policy", r"policy_block|策略拦截|未预检码率被hook拦截"),
 ("NEW-jira", r"Jira_JQL|X3NEW_BUG点已解决"),
 ("MISC", r"skill_sync_runtime_private|本地配置只换Item"),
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
for v,k in sorted(un,reverse=True): print('  UNMAPPED',v,k)
print('--- lesson hits'); 
for k,v in collections.Counter(r['key'] for r in rows if r['kind']=='lesson').most_common(): print(f"{v:4d} | {k[:70]}")
print('--- lint'); 
for k,v in collections.Counter(r['key'] for r in rows if r['kind']=='lint').most_common(): print(f"{v:4d} | {k}")

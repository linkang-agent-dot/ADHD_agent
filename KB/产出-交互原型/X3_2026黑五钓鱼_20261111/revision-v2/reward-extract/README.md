# 奖励 UI 提取资产

主用第一套：reward_empty_frame_final.png / reward_glow_final.png / reward_fish_final.png。第二套以 _candidate2_final.png 命名，全部保留。

空框内保留羊皮纸，无鱼、无场景、正视零倾斜；网页自行旋转 7 度，将实际捕获鱼图作为独立层叠到羊皮纸中央。光晕置于卡框下层；鱼图不烤入空框。assets.json 提供每个 final 的完整路径、尺寸与实测 Alpha。

源图未进行手工坐标裁切。两张原始平铺返图及两张抠图返图全部登记到 task.result.candidates 和 GRFal返图台账。生成平铺表使用自动连通域分离，保留所有识别类别：空框、光晕与星光、银鱼。

remove_background 会把柔光整层 Alpha 擦除，因此框与鱼采用其结果，光晕采用原始返图按自动检测出的框/鱼间隔恢复；以红通道保留亮度与软 Alpha，并去除绿幕色溢。原始与中间文件均保留。六张 final 均通过 verify_transparency.py 并经白底/深蓝底目视。panel 保留原始细节，目前本机无 pngquant，脚本采用 PIL optimize，体积超目标仅为 warning，不损害动态填鱼目标。

用户定稿与网页合成验收由主对话继续，本任务不修改网页或其他人物/视频资源。

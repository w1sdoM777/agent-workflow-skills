# 达芬奇功能路由表

用法：按“想要的效果”找条目，按首选通道做；做完按“验证”确认，再进入下一项。通道代码：

- API = DaVinciResolveScript（Python，见 `references/resolve-scripting.md`）
- GUI = computer_operator 桌面操作（先截图定位，点完立刻截图或 API 验证）
- FILE = 先生成文件再导入（SRT / PNG / WAV / DRX / plan.json）
- FUSION = Fusion 合成（API 写入或 GUI 节点）
- EXT = 外部预处理（ffmpeg / Python）

任何条目在动手前都可先跑 `scripts/resolve_inspect.py --require <方法名>` 确认本机有这个方法（仅 Studio 外部连接；本机 21.2.2.9 免费版改查 `DaVinciResolveScript.pyi` 或控制台 print 试探，见 `references/resolve-scripting.md` §0）。

本机环境（2026-12-24 实测）：Windows + Resolve 21.2.2.9 免费版 + 简体中文界面；免费版 API 通道 = 控制台 Lua（F6，`Lua>`），用法与实测回显见 `references/console-cookbook.md`。

## 工程与素材

- 新建工程：API `projectManager.CreateProject(name)`；先 `GetProjectListInCurrentFolder()` 查重；验证 `GetCurrentProject().GetName()`。
- 打开工程：API `projectManager.LoadProject(name)`。
- 导入文件：API `mediaPool.ImportMedia([绝对路径...])`；验证 `GetRootFolder().GetClipList()` 条数。
- 导入文件夹：API 遍历 `mediaStorage.GetFileList(dir)`（不递归，自己写递归）再 `ImportMedia`；验证条数。
- 建空时间线：API `mediaPool.CreateEmptyTimeline(name)` 然后 `project.SetCurrentTimeline(tl)`。
- 设时间线规格：API `tl.SetSetting("useCustomSettings","1")` → `timelineResolutionWidth` / `timelineResolutionHeight` / `timelineFrameRate`（字符串值）→ 回读 `GetSetting` 核对；GUI 时间线设置对话框。
- 代理 / 优化媒体：GUI（Project Settings > Master Settings 的 Optimized Media / Proxy Media；播放菜单 Proxy Mode）。
- 场景切点检测：GUI Cut 页面 → 场景剪切检测（Scene Cut Detection）→ 添加剪切；验证时间线片段数变化。

## 剪辑

- 整段顺序拼接：API `mediaPool.AppendToTimeline([clipInfo...])`；验证片段数与总时长。
- 精确入出点拼接：API clipInfo 的 `startFrame`/`endFrame`（帧，由素材时间码换算）；append 后 `item.GetDuration()` 回读，差 1 帧就校准边界。
- 按计划整条搭建：`scripts/resolve_build_from_plan.py --plan plan.json`（先 `--dry-run`）。
- 变速：API `item.SetProperty("Speed", 1.5)`（先 inspect 确认属性存在）；验证 `GetProperty("Speed")`；补帧模式（光流/速度扭曲/Speed Warp）在 GUI Inspector 里设，Speed Warp 属 Studio。
- 转场（叠化等）：API 无稳定接口 → GUI 切点右键“添加交叉叠化”或特效库拖转场；验证时间线出现重叠、播放切点。
- 删除片段 / 波纹删除：API 支持有限（先 `dir(timeline)` 看）；稳妥走 GUI 选中后删除（波纹删除）；大改用 plan 重建时间线。
- 插入图片 / 静帧：API `AppendToTimeline` 传静帧 item 并给 `endFrame` 帧数；验证 Duration。
- 画中画 / 位置缩放裁切：API `item.SetProperty("Pan"/"Tilt"/"ZoomX"/"ZoomY"/"Opacity"/"CropLeft"... )`（先 inspect）；GUI Inspector > Video > Transform 更直观。
- 竖屏重构：GUI Transform 手动重构；Smart Reframe（Studio，右键片段）可试；API 做不了智能重构。
- 音频片段音量 / 淡入淡出：GUI Inspector 的 Audio 面板最稳；API 可试 `item.SetProperty("Volume", dB)`（先 inspect）。

## 字幕与标题

- 自动字幕：GUI 时间线菜单里的 Auto Caption（是否可用与版本/Studio 有关，先看菜单截图）；导出后逐条核对。
- 导入 SRT：GUI 媒体池右键 Import > Subtitle，或 File > Import > Subtitle；文件必须是 UTF-8。
- 生成 SRT：FILE `scripts/make_srt.py subs.json -o subtitles.srt`；时间码要和口播对齐后导入。
- 字幕样式（字体/描边/字号/位置）：GUI 字幕轨的 Track Style / Inspector；截图验证。
- 烧录或外挂：GUI Deliver 页面 Subtitle Settings（烧入画面 / 单独文件）；或 EXT ffmpeg 硬压（会二次编码）。
- 标题 / 片头文字：API `timeline.InsertFusionTitleIntoTimeline("Text+")` 或 `InsertTitleIntoTimeline(name)`（名称以本机为准）；验证时间线多出片段。
- 片尾滚动名单：GUI 特效库 Titles/Generators，或 Fusion 的 Text+ 排版；验证预览帧。

## 调色（全部 GUI，Color 页面）

顺序与套路（色彩管理→一级→匹配→二级→Look→质感）、示波器读法、RCM/CST/LUT 规则、Look 配方、快捷键见 `references/edit-grade-playbook.md` §4 与 `references/shortcuts-cn.md` §7。

- 一级校正（曝光/对比/白平衡）、LUT、色彩空间转换（CST）、二级局部、窗口跟踪、镜头匹配（Shot Match）、颗粒/光晕：GUI；API 不提供创意调色接口。
- 复用调色：Gallery 抓静帧（Grab Still）/ 应用调色（Apply Grade）；PowerGrade 为 `.drx` 静帧。
- 主体遮罩跟踪：GUI Magic Mask（Studio）。
- 导出当前帧检查：API `project.ExportCurrentFrameAsStill(path)` 或 GUI 右键导出静帧。

## 音频（GUI，Fairlight 页面）

对白处理链（降噪→高通→压缩→De-Esser→EQ）、音乐电平与 Ducker、LUFS 标准与测量、交付页音频归一见 `references/finish-playbook.md` §6。

- 人声降噪 / 隔离：GUI Inspector > Audio 的 Voice Isolation / Dialogue Leveler（Studio）或 Noise Reduction（Studio）。
- BGM 自动闪避：GUI Fairlight 侧链或音量关键帧；也可 EXT ffmpeg 预处理。
- 响度测量：EXT `ffmpeg -i in.mp4 -filter_complex ebur128=peak=true -f null -`，读 Integrated 值，常见目标约 -14 LUFS（按平台要求）。
- 纯音频导出：GUI Deliver 或 API 渲染设置里只保留音频。

## 交付（Deliver）

导出参数模板（H.264/H.265 码率表、ProRes 母版、10bit/HDR、字幕烧录与单独文件、范围/入出点检查）见 `references/finish-playbook.md` §7。

- 渲染设置：API `project.SetRenderSettings(dict)`；稳妥做法是先 `GetRenderSettings()` 看本机键，再改 TargetDir / CustomName / SelectAllFrames / FormatWidth / FormatHeight / FrameRate / ExportVideo / ExportAudio / Format / Codec / VideoQuality。
- 开始渲染：API `AddRenderJob()` → `StartRendering()` → 轮询 `IsRenderingInProgress()` 与 `GetRenderJobStatus(job_id)` 到 Complete。
- 小样：先 720p（改 FormatWidth/Height）或截取前 15 秒的副本时间线渲染。
- 导出工程：GUI File > Export Project（`.drp`），或 API `projectManager.ExportProject(project, path)`。
- 发布 / 上传：默认不执行，要发先经用户确认。

## AI 功能（先确认是否 Studio 与本机版本）

- 常见 Studio 专属：Magic Mask、Voice Isolation、Dialogue Leveler、Music Remix、Smart Reframe、IntelliSearch、Super Scale、Speed Warp、Film Grain，以及部分编码/位深。
- 做法：先在 GUI 对应页面（Color / Fairlight / Cut / Edit）截图找入口，有就按 GUI 流程做，没有就换降级方案，不硬套教程。
- 免费版能用到哪些编码和格式，以 Deliver 页面下拉框实测为准。

## 版本差异记录

每次发现新版本差异就补一行：`日期｜Resolve 版本｜发现（方法/菜单变化）｜替代做法`

- 2026-12-24｜Resolve 21.2.2.9 免费版（Windows，D 盘安装，简体中文界面）｜21.1 起外部 Python 脚本和脚本菜单/控制台里的 Python 只给 Studio；`scriptapp("Resolve")` 返回 None；免费版 Preferences 无 External scripting 选项；「工作区 > 脚本」只列 `.lua`；控制台（F6）是 `Lua>` 提示符，沙箱禁 io/os.execute/require 不能读写文件｜免费版脚本主通道 = 控制台 Lua：`plan_to_lua_console.py --plan plan.json --out cmds.lua` 生成逐行命令，逐行粘进 `工作区 > 控制台`（回显 PROJECT/IMPORTED/TIMELINE/ADD/TLRANGE/MARK/FMT/RS/JOB/START）；详见 `references/resolve-scripting.md` §0 与 `references/console-cookbook.md`
- 2026-12-24｜同上｜中文界面菜单名：媒体/照片/快编/剪辑/Fusion/调色/Fairlight/交付；`工作区 > 控制台(F6)`、`工作区 > 脚本`；Deliver=“交付”页（格式/编码器/分辨率/帧率/渲染队列）｜写 GUI 操作步骤用中文名，括号附英文别名
- 2026-12-24｜同上｜`ImportMedia` 把同目录连续数字命名图片（shot01.png、shot02.png）合并成一条图片序列 `shot[01-02].png`（类型=视频，Frames=2，FPS 24）；分开的静帧用 shotA.png/shotB.png 正常成 `静帧` Frames=1｜分开静帧用非连续数字命名；要图片序列就让它合并
- 2026-12-24｜同上｜静帧 `AppendToTimeline` 忽略 endFrame，默认时长 125 帧（5s@25fps），需再 `item:SetEnd(item:GetStart()+帧数)`；`TimelineItem` 无 SetDuration｜在 plan_to_lua_console.py 生成的命令里已处理
- 2026-12-24｜同上｜媒体池 `GetClipList()` 包含时间线本身（类型显示“时间线”），遍历要按 `GetClipProperty("Type")` 过滤｜过滤或按名称匹配
- 2026-12-24｜同上｜渲染：起始 `GetCurrentRenderFormatAndCodec()` 为 `unknown`/空；`SetCurrentRenderFormatAndCodec("mp4","H264")`→true，`SetCurrentRenderMode(1)`→true，`SetRenderSettings{TargetDir,CustomName,ExportVideo,ExportAudio,SelectAllFrames,FormatWidth,FormatHeight,FrameRate}`→true，`AddRenderJob()`→uuid，`StartRendering({JOB})`→true 非阻塞，`GetRenderJobStatus(JOB)`→`{JobStatus="Complete",CompletionPercentage=100,Error=nil}`；产物 9.0s 1920×1080 H.264+AAC；`GetRenderJobStatus` 表字段可读（`ST.JobStatus`）；`PM:SaveProject()`、`PM:ExportProject(name,path,true)`→true｜渲染流程见 resolve-scripting.md §6
- 2026-12-24｜同上｜控制台细节：`print` 多参数直接拼接无分隔符；中文正常；长命令/ImportMedia 会让控制台阻塞几十秒并排队后续输入；重启清队列且全局变量丢失；报错进 `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\logs\ResolveDebug.txt`｜输出用 `..` 拼好；用 Ctrl+A/C 读控制台文本存盘
- 2026-12-24｜同上｜本机 GUI 自动化：`omni_device_use` 不可用（CU_PREPARATION_FAILED），改用 PowerShell Win32 + 截图；前台常被 Edge/豆包抢占｜点击前先 `%TEMP%\dv_ui2.ps1` 的 `ActivateResolve`（验证 GetForegroundWindow 是 Resolve），再点；详见 console-cookbook.md §三

---
name: davinci-video-workflow
description: 以达芬奇（DaVinci Resolve）为主剪辑软件的端到端视频剪辑工作流技能。当用户给出模糊或明确的视频目标（如“把这个剪成成片”“按某风格重剪”“加字幕、配乐、片头片尾、调色、导出”），提供素材或脚本并要求你写分镜与提示词、自己完成剪辑交付，或询问达芬奇某功能怎么操作、剪辑/调色套路、脚本/API 怎么用时使用。覆盖：目标→验收判据→分镜与提示词→环境探测→建工程/粗剪/精剪/字幕/调色/音频/渲染→逐条验收；含免费版 21.1+ 的“控制台 Lua”脚本通道（plan.json→Lua 命令），以及 2026-12 训练的剪辑-调色-音频-交付方法论、Windows 快捷键速查、转场与动效库、AE 转场动画与剪辑技巧对照。
---

# DaVinci 视频剪辑工作流

先按 `goal-to-workflow` 的方法把目标变成验收判据，再用本 Skill 的视频流程与达芬奇操作路由落地。顺序永远是：先探环境，再写方案，先出小样，后出全片，每条判据都有证据。

## 本机实测环境（2026-12-24，已写入 references）

- 本机：Windows，DaVinci Resolve **21.2.2.9 免费版**，装在 `D:\Program Files\Blackmagic Design\DaVinci Resolve\`，界面已切**简体中文**（媒体/照片/快编/剪辑/Fusion/调色/Fairlight/交付）。
- **21.1+ 免费版没有外部 Python 脚本**（`scriptapp("Resolve")` 返回 None，也没有 External scripting 开关），「工作区 > 脚本」菜单只认 `.lua`。
- 免费版脚本主通道 = **控制台 Lua**：`工作区 > 控制台`（F6）→ `Lua>` 提示符，已注入活的 `resolve`；沙箱禁 io/os.execute/require（不能读写文件，输出靠 print 看回显）。用法与实测效果见 `references/console-cookbook.md`。
- 工具链：`plan.json` → `scripts/plan_to_lua_console.py --out cmds.lua` → 逐行粘进控制台（每行带 print 回显）→ 建工程/时间线/标记 → 渲染 → 交付页出片。已实测 20 条命令端到端跑通并产出 9.0s 1920×1080 H.264+AAC MP4。
- 测试工程 `dv_skill_probe_2026-12-24` 与素材/产物留在 `C:\Users\Public\dv_probe\`。
- 想知道“每个脚本怎么用、什么效果”，先看 `references/console-cookbook.md` 第一节。
- 方法论已做 2026-12-25 网络训练（官方手册要点 + 多来源教程交叉验证，非本机逐项实测，标「以本机为准」）：剪辑套路、调色七步与节点/示波器/色彩管理/Look 配方见 `references/edit-grade-playbook.md`；字幕、Fairlight 音频链与响度、交付码率、免费版 vs Studio 边界、版本要点见 `references/finish-playbook.md`；Windows 快捷键速查看 `references/shortcuts-cn.md`。

## 铁律

1. **先探环境，后动手**：新机器或怀疑版本变化，先跑 `scripts/resolve_env.py`（离线、自动找安装目录与版本）；再跑 `scripts/resolve_connect.py` 测外部连接——免费版 21.1+ 返回 None 是正常的，直接切“控制台 Lua”通道。要用没把握的 API，先查本机 `DaVinciResolveScript.pyi` 或在控制台里 print 试探，不凭记忆硬写。
2. **双通道**：能 API 就 API（可重复、可校验；免费版 = 控制台 Lua）；API 不覆盖的（调色、Fairlight、AI 面板、复杂转场/特效）走 GUI 自动化（PowerShell Win32 + 截图验证；本机 `omni_device_use` 不可用），每次操作后截图或回读状态。
3. **非破坏**：不覆盖源素材和用户已有工程；新工程名带日期；先出小样（前 15 秒或 720p）再出全片；渲染输出用新版本号，`CustomName` 不覆盖旧成片（实测同名会覆盖）。
4. **判据先行**：没有验收判据不开剪；每条判据都要落到验证方式和证据。
5. **不可逆先确认**：删素材、覆盖工程、上传发布、付费生成，先问用户。
6. **提示词只从分镜来**：先有镜头卡，再有提示词；全片风格块逐字一致；生成素材必须标注为生成素材。

## 阶段

### 0 环境就绪

- 运行 `scripts/resolve_env.py`：安装目录（本机 D 盘）、版本、Scripting 开发包、进程、ffmpeg、Python。
- 运行 `scripts/resolve_connect.py`：
  - 成功（Studio）：打印版本、当前工程、时间线，走外部 Python 脚本（`resolve_build_from_plan.py` 等）。
  - 失败（免费版 21.1+）：属正常，不要引导用户去找不存在的“External scripting”开关；改走**控制台 Lua 通道**（`plan_to_lua_console.py` + F6 控制台）。
- 本机没有 Resolve：不假装能剪。走离线交付（分镜、提示词、SRT、素材清单、可导入的 `plan.json`），并说明装好后再执行。
- 把结论写进任务卡的“能力盘点”。

### 1 任务契约

用 `goal-to-workflow` 的任务卡格式。视频必问六项（缺的写成假设，只有阻塞才问，≤3 条且带默认）：

- 画幅与规格：分辨率、帧率、比例（16:9 / 9:16 / 1:1）。
- 时长：硬上限与目标区间。
- 平台与用途：课堂展示、社媒、投稿、内部评审。
- 风格与参考：参考片/参考图、禁用风格。
- 音频：是否保留原声、要不要配音/BGM、响度目标。
- 字幕与包装：字幕形式（内嵌/外挂/烧录）、片头片尾、片尾名单逐字稿。

判据写法示例：成片 1920×1080 / 25fps / ≤ 3:00；每句口播有字幕且错别字 0；从头到尾可播放无卡顿；片尾名单含全部 6 人姓名；导出文件可被 ffprobe（或 MP4 头解析）读取且有音频流。

### 2 素材与现状盘点

- Studio：`scripts/resolve_connect.py --inventory`；免费版：控制台里 `for _,C in ipairs(MP:GetRootFolder():GetClipList()) do print(C:GetName(), C:GetClipProperty("Type"), C:GetClipProperty("Frames")) end`（注意时间线也会出现在 clip list 里）；没有 Resolve：用 ffprobe 或让用户提供素材信息。
- 列出每个素材的时长、分辨率、帧率、声道、是否有音轨。静帧要记住：**连续数字命名（shot01/shot02）会被 ImportMedia 合并成图片序列**，分开的静帧用非连续数字命名（shotA/shotB）。
- 读脚本/口播稿：分段，标出口误、停机、重复段和可用区间。
- 输出：素材表 + 缺口清单（缺镜头、缺 B-roll、缺配音、缺字幕文本）。

### 3 方案与提示词

- 写剪辑方案：结构（开场钩子—主体—收尾）和时间线表（顺序｜素材｜入点｜出点｜时长｜画面｜音频｜字幕）。
- 需要补素材时，按 `references/prompt-playbook.md` 写提示词：镜头卡 → 视频/图像提示词；配音、BGM、文案提示词。
- 用当前环境可用的生成/搜索工具产出素材（先 `tool_search` 查有没有视频生成、图像生成、TTS、音乐工具），产物落到项目 `assets/`，文件名即内容（如 `shot03_雨夜街道.mp4`）。
- 产出：`plan.json`（格式见 `assets/plan.example.json`）和 `script.md`（分镜 + 字幕文本 + 文案）。

### 4 建工程与粗剪（API）

- Studio：`resolve_build_from_plan.py --plan plan.json --dry-run` 校验后实跑。
- 免费版（本机默认）：`plan_to_lua_console.py --plan plan.json --out cmds.lua` → Resolve 里 F6 开控制台 → 跳过 `--` 注释行逐行粘贴 → 看回显核对 `PROJECT / IMPORTED / CLIP … -> … / TIMELINE / ADD k … dur= / TLRANGE / MARK / FMT / MODE / RS / JOB / START`。
- 节奏：单个镜头 3–5 秒；钩子在前 3 秒；删掉没有信息量的停顿。
- 验证：时间线总时长 = 计划值 ±1 帧（回显 `TLRANGE … dur=`）；片段数与顺序一致；没有离线素材。静帧默认 125 帧(5s@25fps)，要别的时长靠 `SetEnd(GetStart()+帧数)`（已写进生成命令）。
- 若目标目录 `TargetDir` 不存在，先建好再渲染。

### 5 精剪与包装

- 转场、变速、标题、片头片尾、画中画、多轨：按 `references/feature-map.md` 选通道；API 没有的就走 GUI 或 Fusion。转场/花字/动效先查 `references/motion-and-transitions-library.md`（E-01~E-17 配方，含黑底字卡、关键词弹出、数字滚动、白闪、甩镜、遮罩、Glitch、无缝拉镜、画中画、3D 片头）；需要 AE 选型/更全的转场与剪辑技巧时查 `references/ae-transitions-and-editing-playbook.md`（A-01~A-20 配方 + J/L cut/剪辑点/节奏 + Resolve/Fusion 对照）。做完小样把结果回写进库（状态改已实测/补坑）。
- 字幕：先有逐句文本与时间码 → `scripts/make_srt.py` 生成 UTF-8 SRT → 导入字幕轨 → 调样式；逐条对照口播改错字。
- 每改完一项，导出当前帧或截图，对照判据打勾。

### 6 调色与音频（GUI）

- 调色顺序：先定色彩管理（RCM 或 CST 三明治，二选一别双重转换）→ 一级校正（曝光/对比/白平衡/饱和）→ 镜头匹配 → 二级局部（窗口/限定器/跟踪）→ Look（独立节点可旁路）→ 质感收尾（颗粒/光晕/锐化）。用示波器判断（波形/Parade/矢量/肤色线是指南），不凭感觉。节点一节点一件事并命名（Alt+S 串行、Alt+P 并行、Alt+O Outside）。完整套路与 Look 配方见 `references/edit-grade-playbook.md` §4。
- 音频顺序：对白清晰度（降噪→高通→减箱音→压缩→去齿音→提清晰）→ 音效 → BGM 闪避（Ducker/关键帧）→ 响度（Integrated LUFS + True Peak，YouTube 参照 -14 LUFS/-1 dBTP，交付文档优先；交付页 Optimize to Standard 只是最后一步）→ 淡入淡出。见 `references/finish-playbook.md` §6。
- 字幕：免费版手工/SRT 导入（`scripts/make_srt.py`）；自动字幕与 AI 功能属 Studio；交付页 字幕设置 选 单独文件/烧录。见 `references/finish-playbook.md` §5。
- 验证：抽 3 张代表帧截图；有 ffmpeg 时测响度（`ffmpeg -i x.mp4 -filter_complex ebur128=peak=true -f null -`）；回听是否有爆音或截断。

### 7 渲染交付

- 先小样（720p 或前 15 秒）确认参数与画面，再出全片。
- 渲染：`SetCurrentRenderFormatAndCodec("mp4","H264")` → `SetCurrentRenderMode(1)` → `SetRenderSettings{…}` → `AddRenderJob()` → `StartRendering({JOB})`（非阻塞）→ 轮询 `GetRenderJobStatus(JOB)` 到 `Complete 100 err=nil`。免费版/Studio 同 API，细节与实测回显见 `references/resolve-scripting.md` §6。
- 保存归档：`PM:SaveProject()`、`PM:ExportProject(P:GetName(), "C:/…/proj.drp", true)`。
- 命名：`项目_版本_日期_规格.mp4`；同目录归档 `.drp`、`plan.json`、`script.md`、`subtitles.srt`、`assets/`、`renders/`。
- 验证：文件存在且非空；时长、分辨率、帧率、音频流与规格一致（无 ffprobe 时解析 MP4 头：mvhd 时长 + avc1/hvc1/mp4a 盒）；抽 3 帧看画面；从头到尾可播放。

### 8 验收与迭代

- 对照 `references/qa-and-delivery.md` 逐条勾选：判据 → 证据（文件、ffprobe 输出、截图、时间点）。
- 不通过：定位到阶段（素材/节奏/字幕/调色/音频/导出）→ 只重做该阶段 → 重新验收。
- 最多迭代 2 轮；仍未通过就如实报告差距和原因。
- 最终回复：成片路径 + 关键参数 + 每条判据的通过情况。

## 达芬奇功能快速适配

优先级：API（Studio=外部 Python；免费版=控制台 Lua）> 文件导入（SRT/PNG/WAV/DRP/FCPXML）> GUI 自动化 > Fusion 脚本。

1. 查 API 面：Studio 跑 `scripts/resolve_inspect.py --save api_surface.txt`；免费版读 `C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\DaVinciResolveScript.pyi` 或在控制台 print 试探。新版本先摸清方法面再写代码。
2. 查 `references/feature-map.md`：按“想要的效果”找到页面（中文界面名）、首选通道、做法、验证、降级。
3. GUI 操作前先读 computer-operator 技能；本机实际用 PowerShell Win32（`%TEMP%\dv_ui2.ps1` 的 `ActivateResolve` 防前台被抢），每次点击前截图确认控件位置，点击后立刻截图或回读 API 验证，不连续盲点。
4. 本机版本没有或仅 Studio 的功能：不硬试，写进交付说明并用降级方案。
5. 用完把新发现的版本差异补进 `references/feature-map.md` 的“版本差异记录”。

## 文件索引

- `references/resolve-scripting.md`：本机实测环境（§0 免费版 21.2.2.9）、路径与开关、Studio 外部 Python 模板、控制台 Lua 操作要点、实测 API 清单、AppendToTimeline 坑位、渲染实测、日志/保存/导出。
- `references/console-cookbook.md`：**每个脚本怎么用/什么效果**（本机实测记录）、控制台 Lua 常用片段与实测回显、PowerShell+Win32 自动化要点、尚未实测清单。
- `references/feature-map.md`：达芬奇功能路由表（意图 → 页面 → 通道 → 做法 → 验证 → 降级）。
- `references/edit-grade-playbook.md`：**达芬奇基本套路·上**（2026-12-25 训练）——工作流总览、页面分工、开工设置与代理、剪辑三点编辑/J-L cut/节奏转场、调色七步/节点树/色轮曲线/示波器/色彩管理 RCM 与 CST/LUT/Look 配方/静帧版本。
- `references/finish-playbook.md`：**达芬奇基本套路·下**（2026-12-25 训练）——字幕轨与 SRT/自动字幕限制、Fairlight 对白处理链与 LUFS 响度、交付码率表与编码选择、免费版 vs Studio 边界、Resolve 21.x 版本要点、翻车清单、来源列表。
- `references/shortcuts-cn.md`：Windows 默认快捷键速查（中文界面配对：剪辑/修剪/调色节点与静帧/Fairlight/Fusion/交付）。
- `references/motion-and-transitions-library.md`：**转场与动效库（积累账本）**——BV1WTUrz8E1i 拆片笔记 + 回写格式 + 第一批 17 条效果配方（黑底字卡、关键词弹出花字、数字滚动、白闪、甩镜、遮罩擦除、放大穿越、Glitch、无缝拉镜、画中画/手机样机、3D 卡片翻转、遮幅、打字机、音效卡点、Blender 3D 片头）+ 能力边界。
- `references/ae-transitions-and-editing-playbook.md`：**AE 转场动画与剪辑技巧积累**（2026-12-25 网络训练，未在本机 AE 实测）——转场选型决策、参数基线、关键帧/速度曲线/运动模糊/表达式基本功、A-01~A-20 配方（推近、甩镜、形状/蒙版擦除、Luma Matte、内置 Wipe、Gradient Wipe、Card Wipe、Fast Box Blur、闪白、Glitch、遮挡、Match Cut、3D 相机、速度坡道、动态文字、湍流、分屏、径向模糊、无缝循环）、剪辑点/J-L cut/节奏/音效/叙事包装、AE→DaVinci/Fusion 对照与来源。
- `references/prompt-playbook.md`：镜头卡、视频/图像/配音/BGM/文案提示词模板、风格块库、负向词、提示词自检。
- `references/qa-and-delivery.md`：验收清单、渲染规格建议、常见失败排查。
- `scripts/resolve_env.py`：离线环境探测（自动找安装目录/版本，不需要 Resolve）。
- `scripts/resolve_connect.py`：连接 Resolve（Studio）+ 工程/时间线摘要 + `--inventory`；免费版给出改走控制台 Lua 的中文诊断。
- `scripts/resolve_inspect.py`：导出本机 API 方法面（Studio）。
- `scripts/plan_to_lua_console.py`：**免费版主通道**——plan.json → 控制台 Lua 命令（逐行粘贴，带回显与渲染段）。
- `scripts/resolve_build_from_plan.py`：按 `plan.json` 建工程/建时间线/打标记/渲染（Studio 实跑；`--dry-run` 离线可用）。
- `scripts/make_srt.py`：JSON 字幕条目 → UTF-8 SRT。
- `assets/plan.example.json`：`plan.json` 样例。
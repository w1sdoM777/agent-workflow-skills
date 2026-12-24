# 脚本用法与效果速查（本机 2026-12-24 实测记录）

环境：Windows 本地电脑；DaVinci Resolve **21.2.2.9 免费版**（D 盘安装）；界面已切简体中文。
测试工程 `dv_skill_probe_2026-12-24`（工程库里，含 4 素材 + 时间线 probe_tl_01 / probe_tl_02 + 已渲染作业）；
测试素材/产物：`C:\Users\Public\dv_probe\`（`assets\`、`renders\`、`cmds_probe02.lua`、`plan_probe02.json`、`dv_skill_probe.drp`、`console_dump.txt`、`mp4_probe.py`）。

## 一、Skill 里的每个脚本：怎么用 → 什么效果 → 本机实测状态

1. `scripts/resolve_env.py` —— 离线环境探测，不需要 Resolve 运行
   - 用法：`python resolve_env.py`（或 `--json`）
   - 效果：自动探测 Resolve 安装目录（环境变量 `RESOLVE_INSTALL_DIR` → 运行中进程 → 各盘符 Program Files）、exe 版本、Scripting 开发包（README.md/txt）、fusionscript 库、用户脚本菜单目录（列出现有 .lua/.py）、进程、ffmpeg/ffprobe，并给“建议”
   - 本机实测：安装目录 `D:\Program Files\Blackmagic Design\DaVinci Resolve`、版本 `21.2.2.9`、API 在 `C:\ProgramData\...\Developer\Scripting`、README.md 存在、Resolve 在运行、ffmpeg/ffprobe MISSING；提示“21.1+ 免费版没有外部脚本，请走控制台 Lua 或 plan_to_lua_console.py”

2. `scripts/resolve_connect.py` —— Studio 版外部连接 + 状态摘要（`--inventory` 列媒体池；`--json`）
   - 本机实测：`[ERROR] 连接失败：scriptapp('Resolve') 返回 None`，并列出三条原因 + 免费版改走控制台 Lua 的命令提示（不会误导去开不存在的 External scripting 选项）

3. `scripts/resolve_inspect.py` —— 导出本机 resolve 对象的 `dir()` 方法面到文件（`--save api_surface.txt`）
   - 依赖 `resolve_connect.get_resolve()` → **免费版用不了**。免费版查 API：直接读 `C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\DaVinciResolveScript.pyi`，或在控制台 `print(tostring(resolve))` / 遍历 `for k,v in pairs(resolve) do print(k) end`（userdata 需用 `getmetatable` 探，未实测）。

4. `scripts/resolve_build_from_plan.py` —— 按 plan.json 建工程/导素材/建时间线/打标记/渲染（`--dry-run` 只看计划）
   - `--dry-run` 纯标准库可用（离线校验 plan 与素材）；实跑依赖 Studio 外部连接 → **免费版改用 `plan_to_lua_console.py`**（相同 plan.json 格式）。

5. `scripts/plan_to_lua_console.py` —— **免费版主通道**：把 plan.json 转成“工作区 > 控制台”可逐行粘贴的 Lua 命令
   - 用法：`python plan_to_lua_console.py --plan plan.json --out cmds.lua`（`--render` 强制输出渲染段；`--no-render` 只搭时间线）
   - 生成内容（每行一条、末尾带 print 回显；`--` 开头为注释勿粘）：
     1) `PM=resolve:GetProjectManager() P=PM:GetCurrentProject() print("PROJECT "…)`
     2) 同名工程在列表里就 `LoadProject`，否则 `CreateProject`（已存在则复用，不覆盖）
     3) `MP=P:GetMediaPool()` + `P:SetSetting` 帧率/分辨率
     4) `ITEMS=MP:ImportMedia({…}) print("IMPORTED "…)`
     5) 每个素材一行：在 `GetRootFolder():GetClipList()` 里按文件名或 `File Path` 锁定 `M1..Mn`，回显 `CLIP xxx -> xxx`
     6) `TL=MP:CreateEmptyTimeline("…") print("TIMELINE "…)`
     7) 每个片段一行 `AppendToTimeline`：静帧→追加后 `SetEnd(GetStart()+帧数)`；音频→`mediaType=2`；视频→`mediaType=1`（带 `audio_track` 再加一条 `mediaType=2`）
     8) `TLRANGE start..end dur=…` 回读总时长
     9) 标记：`TL:AddMarker(TL:GetStartFrame()+frame, color, name, note, duration, "")`
     10) 渲染（仅当 `render_now=true` 或 `--render`）：SetCurrentRenderFormatAndCodec → SetCurrentRenderMode(1) → SetRenderSettings → AddRenderJob → StartRendering → 回显 FMT/MODE/RS/JOB/START
   - 本机实测（`plan_probe02.json` → `cmds_probe02.lua`，20 条命令）：逐行粘进控制台，全部成功：
     `TIMELINE probe_tl_02` / `ADD 1 1 dur=125` / `ADD 2 1 dur=100` / `ADD 3 audio 1 dur=125` / `TLRANGE 90000..90225 dur=225` /
     `MARK 0 true` / `MARK 125 true` / `FMT true` / `MODE true` / `RS true` / `JOB 621ba5a3-2775-4732-b1c2-30384d0602bf` / `START true` /
     之后 `JOBSTATUS Complete 100 err=nil tl=2`；产物 `renders\probe_render_02.mp4` 1,377,778 字节、9.0s、1920×1080、H.264+AAC（与 probe_render_01 同尺寸，同输入同参数）。
   - 已知限制：视频（mp4/mov）startFrame/endFrame 未用真视频实测；静帧的 start 字段被忽略（只取 end-start 作时长）；未写 end 用默认 125 帧（25fps）。

6. `scripts/make_srt.py` —— JSON 字幕条目 → UTF-8 SRT（离线工具，未改）。

7. `assets/plan.example.json` —— plan.json 样例（字段说明在 resolve_build_from_plan.py 头部）。

## 二、控制台 Lua 常用片段：用法 → 实测回显/效果

```lua
-- 0 打开控制台：中文界面 工作区 > 控制台（F6）。提示符 Lua>
print(resolve)                 -- Resolve (0x…) [App: 'Resolve' on 127.0.0.1, UUID: …]
print(tostring(resolve:GetVersionString()))   -- 21.2.2.9

-- 1 常用全局
PM=resolve:GetProjectManager() P=PM:GetCurrentProject() MP=P:GetMediaPool()
print(P:GetName())             -- 当前工程名；GetTimelineCount() 时间线数

-- 2 工程参数（时间线创建前设置）
P:SetSetting("timelineFrameRate","25") P:SetSetting("timelineResolutionWidth","1920") P:SetSetting("timelineResolutionHeight","1080")
print(P:GetSetting("timelineFrameRate"))      -- 25

-- 3 导入 + 核对
ITEMS=MP:ImportMedia({"C:/Users/Public/dv_probe/assets/shotA.png"}) print(#ITEMS)
for _,C in ipairs(MP:GetRootFolder():GetClipList()) do print(C:GetName(), C:GetClipProperty("Type"), C:GetClipProperty("Frames")) end
-- shotA.png 静帧 1 / tone_5s.wav 音频 125 / probe_tl_01 时间线 ""（时间线也在 clip list 里！）

-- 4 建时间线
TL=MP:CreateEmptyTimeline("probe_tl_01") print(TL:GetName())

-- 5 追加静帧并改时长（静帧默认 125 帧=5s）
R=MP:AppendToTimeline({{mediaPoolItem=M1, trackIndex=1, mediaType=1}})
print(R[1]:GetStart(), R[1]:GetEnd(), R[1]:GetDuration())    -- 90000 90124 125
R[1]:SetEnd(R[1]:GetStart()+100) print(R[1]:GetDuration())   -- 100
-- 只传 endFrame=124 也能得到 125 帧；只传 endFrame 不改时长（静帧忽略）

-- 6 追加音频（WAV 整段）
R=MP:AppendToTimeline({{mediaPoolItem=M3, trackIndex=1, mediaType=2}}) print(R[1]:GetDuration())   -- 125

-- 7 时间线范围与片段列表
print(TL:GetStartFrame(), TL:GetEndFrame())        -- 90000 90225
for _,it in ipairs(TL:GetItemListInTrack("video",1)) do print(it:GetName(), it:GetDuration()) end
for _,it in ipairs(TL:GetItemListInTrack("audio",1)) do print(it:GetName(), it:GetDuration()) end

-- 8 标记
print(TL:AddMarker(90000,"Blue","开场","第一个镜头",1,""))    -- true
-- GetMarkers()：[90000]={color="Blue", duration=1, name="开场", note="第一个镜头", customData=""}

-- 9 渲染
print(P:SetCurrentRenderFormatAndCodec("mp4","H264"))   -- true
print(P:SetCurrentRenderMode(1))                        -- true（单片段）
print(P:SetRenderSettings({TargetDir="C:/Users/Public/dv_probe/renders", CustomName="probe_render_01", ExportVideo=true, ExportAudio=true, SelectAllFrames=true, FormatWidth=1920, FormatHeight=1080, FrameRate=25}))  -- true
JOB=P:AddRenderJob() print(JOB)                          -- uuid 字符串
print(P:StartRendering({JOB}))                           -- true（立即返回，非阻塞）
print(P:IsRenderingInProgress())                         -- true 稍后变 false
ST=P:GetRenderJobStatus(JOB) print(ST.JobStatus, ST.CompletionPercentage, ST.Error)   -- Complete 100 nil
-- 渲染时界面自动跳到「交付」页，队列出现“作业 1 … 在 00:00:03 内结束”，预览显示 1920x1080 / 25
-- （print 多参数无分隔符！上面只是示意，正式脚本用 .. 拼好或加空格）

-- 10 保存与导出
print(PM:SaveProject())                                  -- true
print(PM:ExportProject(P:GetName(),"C:/Users/Public/dv_probe/dv_skill_probe.drp",true))   -- true，写出 .drp
```

## 三、用 PowerShell + Win32 自动化这台机器的控制台（实测要点）

- 前台会被 Edge / 豆包客户端抢占：点击前必须先 `ActivateResolve`（AttachThreadInput + SetForegroundWindow，并验证 GetForegroundWindow 是 Resolve 主窗，标题匹配 “DaVinci Resolve…”/“项目管理器”），否则会点到别的窗口（曾误粘到 Edge 搜索框）。
- 打开控制台前：Resolve 已打开工程。F6 打开；小窗时输入框约在 (700,760)，输出区点击 (700,420)，关闭按钮 (1254,275)；最大化后输入行 y≈1072，关闭按钮 (1884,10)。
- 辅助脚本：`%TEMP%\dvw_ui.ps1`（W32UI/Shot/ClickAt）、`%TEMP%\dv_ui2.ps1`（ActivateResolve）、`%TEMP%\dv_console2.ps1`（RunConsole：点击输入框→Set-Clipboard→Ctrl+V→Enter；ReadConsole：点输出区→Ctrl+A→Ctrl+C→Get-Clipboard -Raw）。
- 一次粘一条（`RunConsole $line 900`）；长命令/多条导入后多等或轮询 `ReadConsole`。ImportMedia 大文件会让控制台卡几十秒，此时别重发。
- 控制台报错：红字显示在控制台，同时进 `ResolveDebug.txt`；免费版 Lua 不能写文件（io/os.execute/require 被禁；bmd.writestring 假成功），要保存输出就用 ReadConsole 剪贴板。
- 因误点 Edge 留下的 Bing 搜索标签页未清理；探针 .lua/.py 已从用户 Scripts 目录删除；`dv_skill_probe_2026-12-24` 工程与 `C:\Users\Public\dv_probe\` 保留作证据，可随时删。

## 四、尚未实测（用前先小样验证）

- 视频(mp4/mov) AppendToTimeline 的 startFrame/endFrame 语义与精确修剪（只有静帧 + WAV 实测过）。
- `InsertFusionTitleIntoTimeline(name)` 的标题名（中文界面下可能是英文名如 "Text+"）、Fusion 合成、转场、变速。
- `SetStartTimecode`、`AddTrack`、字幕轨导入（SRT）。
- Studio 版外部 Python `resolve_build_from_plan.py` 实跑与 `resolve_inspect.py`（本机免费版无外部连接）。
- 渲染格式/编码除 mp4+H264 外的可用组合。
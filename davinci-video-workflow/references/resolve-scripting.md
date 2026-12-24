# DaVinci Resolve 脚本速查（以本机实测为准）

本文件是写 Resolve 自动化脚本时的备忘，不是官方文档的替代。遇到与实测冲突，以本机 `Support\Developer\Scripting\DaVinciResolveScript.pyi`、`README.md` 和（Studio 版）`scripts/resolve_inspect.py` 的方法面为准。

---

## 0. 本机实测状态（2026-12-24 实测）

- 机器/系统：Windows 本地电脑（用户目录 `%USERPROFILE%`，示例路径中的 `C:\Users\Public\dv_probe` 等可替换为自己的目录）
- 版本：DaVinci Resolve **21.2.2.9 免费版**（About 里只写 “DaVinci Resolve 21 版本 21.2.2 BUILD 9”，无 Studio 字样）
- 安装目录：`D:\Program Files\Blackmagic Design\DaVinci Resolve\`（不是 C 盘；`Resolve.exe`、`fusionscript.dll`、`ResolvePython\ResolvePython.exe` 都在这里）
- 脚本开发包：`C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\`（`DaVinciResolveScript.pyi`、`README.md`（不是 txt）、`Modules\DaVinciResolveScript.py`、`Examples\`）
- 界面语言：已切换为 **简体中文**（偏好设置 > User > UI Settings > Language > 简体中文，重启生效）
- 用户脚本目录：`%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\{Utility, Edit, Comp, Color, Deliver, Tool}`

### 0.1 最重要结论：21.1+ 免费版没有外部 Python 脚本

1. 实测 `ResolvePython.exe -c "import DaVinciResolveScript; scriptapp('Resolve')"` → 返回 `None`；sandbox Python 设了 `RESOLVE_SCRIPT_LIB` 也是 `None`。
2. 免费版 Preferences 里 **没有** “External scripting using” 选项（官方 21.2.1 论坛答复：Python scripting 移至 Studio）。
3. 「工作区 > 脚本」菜单只列 `.lua`，放进 `Edit\dv_probe_py.py` 后子菜单仍显示 “No Scripts”。
4. 官方 CHANGELOG 21.1 行：“Built-in Python support for script menu and console scripts.” / “Python 2 no longer supported.”（即 Python 只留给 Studio）。

**所以在这台机器上，脚本通道按优先级排：**

- **A. 控制台 Lua（Console，F6）— 主通道，已端到端实测**
  - 菜单：中文界面 `工作区 > 控制台`，快捷键 **F6**（再按一次关闭）。
  - 提示符是 `Lua>`，已经注入了活的全局变量：`resolve`、`fusion`、`bmd`、`fu`(FusionUI)、`prefLib` 等。
  - `print(resolve)` → `Resolve (0x…) [App: 'Resolve' on 127.0.0.1, UUID: …]`。
  - 脚本：`scripts/plan_to_lua_console.py` 把 `plan.json` 生成一串单行 Lua 命令；逐行粘贴到控制台回车。每行末尾带 `print(...)` 回显结果（`PROJECT …`、`IMPORTED 3`、`TIMELINE …`、`ADD 1 … dur=125`、`MARK 0 true`、`JOB <uuid>`、`START true`）。
  - 沙箱限制（实测）：`io` 为 nil；`os` 表存在但 `os.execute=nil`；`require/package/dofile=nil`；存在 `loadstring/dostring/fileexists/direxists/getcurrentdir`。`bmd.writestring` 返回路径却不落盘，`bmd.readstring` 读已存在文件返回 nil → **Lua 脚本不能读写文件，所有输出靠 `print` 到控制台**（要存盘就在外面用 PowerShell `Get-Clipboard` 读控制台文本，或先把要用的数据写进命令字符串）。
  - `print` 是 Fusion 实现，多个参数**直接拼接无分隔符**（`print("T1",1+1)` → `T12`），要自己用 `..` 拼好或加空格。
  - 已实测可用的 API 见 §2、§4、§6、§7。
- **B. 「工作区 > 脚本」菜单里的 `.lua` 文件 — 备选，需重启 Resolve 才扫描到**
  - 放到 `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\xxx.lua`（或 Edit/Comp/Color/Deliver/Tool 子目录），菜单里显示为文件名；
  - 与 Console 同一个 Lua 沙箱（`io` 为 nil、不能写文件），报错会写进 `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\logs\ResolveDebug.txt`；
  - 新增/修改文件后要重启 Resolve 才会出现在菜单里。
- **C. 文件导入（不依赖脚本）— 兜底**
  - SRT 字幕、PNG 标题卡、WAV 配音/BGM、`.drp` 工程、EDL / FCPXML 时间线（Timecode 精确可导，但效果有限）。
- **D. 外部 Python（`resolve_connect.py` / `resolve_build_from_plan.py` 实跑）— 仅 Studio**
  - `resolve_connect.py` 在免费版会给出明确的失败原因和改走 A 通道的提示；Studio 或换机器时可直接用。
- **E. GUI 自动化**：见 `references/feature-map.md` 与本机 PowerShell Win32 笔记（`%TEMP%\dv_ui2.ps1` 的 ActivateResolve 等；本机 `omni_device_use` 不可用）。

---

## 1. 安装路径与开关

- Windows
  - 程序目录：默认 `C:\Program Files\Blackmagic Design\DaVinci Resolve\`；**本机在 `D:\Program Files\Blackmagic Design\DaVinci Resolve\`**。`resolve_env.py` 会按 环境变量 `RESOLVE_INSTALL_DIR` → 运行中 `Resolve.exe` 路径 → 各盘符 `Program Files` 常见路径 顺序自动探测。
  - 脚本开发包：`C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\`（21.x 的说明文件是 `README.md`）
  - 动态库：`<安装目录>\fusionscript.dll`
- macOS：`/Applications/DaVinci Resolve/DaVinci Resolve.app`，开发包 `/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting`，库 `Contents/Libraries/Fusion/fusionscript.so`
- Linux：`/opt/resolve`，开发包 `/opt/resolve/Developer/Scripting`，库 `libs/Fusion/fusionscript.so`
- 外部脚本开关（仅 Studio）：`偏好设置 > 系统 > General > External scripting using = Local`，重启。**免费版 21.1+ 无此开关**，见 §0。

## 2. 连接模板（外部 Python，仅 Studio）

```python
import os, sys
API = r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting"
LIB = r"D:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll"   # 本机 D 盘；C 盘默认路径见 resolve_env.py
os.environ.setdefault("RESOLVE_SCRIPT_API", API)
os.environ.setdefault("RESOLVE_SCRIPT_LIB", LIB)
sys.path.append(os.path.join(os.environ["RESOLVE_SCRIPT_API"], "Modules"))
import DaVinciResolveScript as dvr
resolve = dvr.scriptapp("Resolve")
if not resolve:
    raise SystemExit("连接失败：Resolve 未运行 / 停在项目管理器 / 免费版无外部脚本（改走控制台 Lua）/ Studio 未开 External scripting")
print(resolve.GetVersionString(), resolve.GetProductName())
```

`scripts/resolve_connect.py` 已封装（自动探测安装目录；失败时输出中文诊断，提示免费版改走控制台 Lua）。

## 3. 控制台 Lua 通道（免费版主通道）操作要点

1. 启动 Resolve，在项目管理器双击工程（或新建工程）打开主界面，出现「媒体 / 照片 / 快编 / 剪辑 / Fusion / 调色 / Fairlight / 交付」页面条。
2. 按 **F6** 打开控制台（小窗约 645–1280 × 265–775；双击标题栏可最大化；`Cls` 按钮清屏；右上角 × 关闭）。
3. 输入框在窗口底部（小窗时约屏幕坐标 (700,760)，全屏 (700,1072)）。把 `plan_to_lua_console.py --out cmds.lua` 生成的命令**逐行**粘贴、回车；注释行（`--` 开头）不粘。
4. 读取输出：点击输出区 → `Ctrl+A` → `Ctrl+C` → PowerShell `Get-Clipboard -Raw`（本机辅助脚本 `%TEMP%\dv_console2.ps1` 的 `RunConsole` / `ReadConsole`）。
5. 长命令（如 ImportMedia 多条/大视频）会让控制台**阻塞**几十秒：此时不要把同一条命令再粘一遍，也不要在没回显前狂点；后续粘贴的命令会排队，之后依次执行。实在乱了：重启 Resolve 清空队列（重启后全局变量 `P/MP/TL/JOB` 需重新赋值，工程本身已保存）。
6. Lua 是 5.1：语句可用空格/分号分隔；`local` 只在当前块有效；循环 `for _,C in ipairs(list) do ... end`；字符串拼接 `..`；布尔 `true/false`；表 `{...}`。
7. 运行出错：控制台红字/英文错误行 + `ResolveDebug.txt` 日志；看到 `attempt to index global 'io' (a nil value)` 就是碰了被禁的文件 IO。

## 4. 实测可用的对象与方法（Resolve 21.2.2.9 免费版 / Console Lua）

Resolve
- `GetVersionString()` → `21.2.2.9`；`GetProductName()`；`GetProjectManager()`。

ProjectManager
- `GetCurrentProject()`；`GetProjectListInCurrentFolder()`；`LoadProject(name)`；`CreateProject(name)`；`SaveProject()` → `true`；`ExportProject(projectName, filePath, withStills)` → `true`（实测导出 29,344 字节 `.drp` 到 `C:/Users/Public/dv_probe/dv_skill_probe.drp`，Windows 路径写正斜杠 `C:/...`）。

Project
- `GetName()`、`GetMediaPool()`、`GetCurrentTimeline()`、`GetTimelineCount()`、`GetTimelineByIndex(i)`、`SetCurrentTimeline(tl)`
- `GetSetting(key)` / `SetSetting(key, value)`：实测 `SetSetting("timelineFrameRate","25")`、`timelineResolutionWidth "1920"`、`timelineResolutionHeight "1080"` → 之后 `GetSetting` 回读 FPS=25、1920×1080（工程无时间线时设置，后续新建时间线沿用）
- `GetCurrentRenderFormatAndCodec()` → 起始为 `"unknown", ""`；`SetCurrentRenderFormatAndCodec("mp4","H264")` → `true`
- `SetCurrentRenderMode(1)` → `true`（1 = 单片段模式；2 = 多片段单独文件）
- `SetRenderSettings({...})` → `true`（键：`TargetDir`、`CustomName`、`ExportVideo`、`ExportAudio`、`SelectAllFrames`、`FormatWidth`、`FormatHeight`、`FrameRate`，另有 `VideoQuality/EncodingProfile/MarkIn/MarkOut/ExportAlpha/ExportSubtitle/SubtitleFormat` 等，见 pyi）
- `AddRenderJob()` → 返回作业 uuid 字符串（如 `621ba5a3-…`）；`StartRendering({job})` → `true`（非阻塞，立即返回）；`IsRenderingInProgress()`；`GetRenderJobStatus(job)` → 表 `{JobStatus="Complete", CompletionPercentage=100, Error=nil, ...}`；请求的 `TargetDir` 必须已存在（事先建好）。

MediaPool
- `ImportMedia({绝对路径, ...})` → 返回导入的 MediaPoolItem 列表；耗时操作。**连续数字命名的同目录图片（shot01.png、shot02.png）会被合并成一条图片序列 `shot[01-02].png`（type 视频, Frames=2, FPS 24）**；分开的静帧要用非连续数字名（`shotA.png`、`shotB.png` 正常成为 `静帧` Frames=1）。
- `CreateEmptyTimeline(name)` → Timeline（并成为当前时间线）；`AppendToTimeline({{mediaPoolItem=…, trackIndex=…, mediaType=…}})` → 返回 TimelineItem 列表（可能 nil，要判空）。
- `GetRootFolder()` → Folder；`GetClipList()` 返回根目录全部 clip：**包括时间线本身**（类型显示为“时间线”），遍历时按 `GetClipProperty("Type")` 过滤（中文界面返回中文：视频/音频/静帧/时间线）。

MediaPoolItem
- `GetName()`、`GetClipProperty(key)`：实测 key `Type`、`Frames`、`Duration`、`Resolution`、`FPS`、`File Path`（有值才返回，空返回 ""）。

Timeline
- `GetName()`、`GetStartFrame()`、`GetEndFrame()`、`GetTrackCount("video")`、`GetItemListInTrack("video"|"audio", n)`
- `AddMarker(frameId, color, name, note, duration, customData)` → `true`；`GetMarkers()` → 以帧为 key 的表 `{[90000]={color="Blue", duration=1, name="开场", note="…", customData=""}}`（中文正常）
- `SetStartTimecode(tc)` / `AddTrack("video"|"audio", subtype)` / `InsertFusionTitleIntoTimeline(name)` / `InsertFusionGeneratorIntoTimeline(name)` 在 pyi 中列出（本机未逐一实测）。

TimelineItem
- `GetName()`、`GetStart()`、`GetEnd()`、`GetDuration()`、`GetMediaPoolItem()`
- `SetStart(frame)`、`SetEnd(frame)`（**没有 SetDuration**）、`SetProperty(key, value)`、`GetProperty(key)`

## 5. AppendToTimeline 的 clipInfo 与实测坑位

字段：`mediaPoolItem`、`startFrame`、`endFrame`、`recordFrame`、`trackIndex`、`mediaType`、`transitionDuration`（可选，帧）。

- 实测：`AppendToTimeline({{mediaPoolItem=M1, trackIndex=1, mediaType=1}})` 对静帧（1920×1080 PNG）→ 追加后默认 **125 帧 = 5.00s @25fps**；`startFrame/endFrame=0/124` 也得到 125 帧（说明 endFrame 是含尾帧的源帧区间）。**静帧只传 endFrame 不会生效**：必须 append 后再 `item:SetEnd(item:GetStart()+想留的帧数)`。例：追加第二张静帧后 `SetEnd(start+100)` → 100 帧=4s，时间线 90000–90225（225 帧=9s）。
- 音频：`AppendToTimeline({{mediaPoolItem=M3, trackIndex=1, mediaType=2}})`（`tone_5s.wav` 5s）→ 落在 A1 起始 90000，dur=125；音轨空时追加到该轨起点，不串在视频后。
- 同一素材要“视频+原声”就调两次，一次 `mediaType=1` 进视频轨，一次 `mediaType=2` 进音频轨。
- `recordFrame` 可省略（顺序追加）；需要精确落点时再传绝对帧（含 `GetStartFrame()` 偏移，默认时码从 01:00:00:00 起 → 25fps 下 `GetStartFrame()=90000`）。
- `endFrame` 含尾帧（`end - 1`）；回读 `GetDuration()` 校验，差 1 帧就校准。
- 视频（mp4/mov）的 startFrame/endFrame 语义未在本机用真实视频实测（只有静帧+音频），首次用短片段核对时长。

## 6. 渲染实测（免费版 Console Lua / Studio 同 API）

```lua
print("FMT "..tostring(P:SetCurrentRenderFormatAndCodec("mp4","H264")))   -- true
print("MODE "..tostring(P:SetCurrentRenderMode(1)))                      -- true
print("RS "..tostring(P:SetRenderSettings({TargetDir="C:/Users/Public/dv_probe/renders", CustomName="probe_render_01",
  ExportVideo=true, ExportAudio=true, SelectAllFrames=true, FormatWidth=1920, FormatHeight=1080, FrameRate=25})))  -- true
JOB=P:AddRenderJob() print("JOB "..tostring(JOB))                        -- uuid
print("START "..tostring(P:StartRendering({JOB})))                       -- true（非阻塞）
-- 之后：
ST=P:GetRenderJobStatus(JOB) print("JOBSTATUS "..tostring(ST.JobStatus).." "..tostring(ST.CompletionPercentage).." err="..tostring(ST.Error))
-- → JOBSTATUS Complete 100 err=nil
```

实测产物（`C:\Users\Public\dv_probe\renders\probe_render_01.mp4`、`probe_render_02.mp4`）：
- 均为 1,377,778 字节，9.0s（mvhd timescale 12800 × dur 115200），1920×1080，H.264（avc1×2）+ AAC（mp4a×1）；
- 渲染约 3–10 秒；“交付”页自动出现：格式 MP4 / 编码器 H.264 / 1920x1080 HD / 帧率 25 / 时间线 00:00:09:00 / V1 两段静帧 / A1 tone_5s.wav / 轨迹上 Blue 标记；
- 渲染作业出现在交付页队列，显示“作业 1 … 在 00:00:03 内结束”。
- 注意：`TargetDir` 里的目录要事先存在；`CustomName` 与已有文件同名会覆盖（实测同名重渲仍是同尺寸文件，覆盖发生了，慎用）。
- 免费版渲染格式可用 `mp4`+`H264`（另可试 `mov`+`H264`/`ProRes` 等；以 `SetCurrentRenderFormatAndCodec` 返回 true 为准，不确定就回“交付”页下拉框看）。
- 元数据验收（本机无 ffmpeg/ffprobe）：用 `scripts/` 外的简易 MP4 头解析脚本 `C:\Users\Public\dv_probe\mp4_probe.py`（读 mvhd 时长、搜索 avc1/hvc1/mp4a 盒）或 ffprobe（若以后装了）。

## 7. 其他实测坑位

- `scriptapp("Resolve")` 返回 None：免费版 21.1+ 的常态（见 §0）。Studio：没开、没开工程、环境变量路径错。
- API 失败常返回 False/None 而不抛异常：每步判断返回值并 `print`。
- Console 里命令按输入顺序串行执行；`print` 无分隔符；中文正常；`resolve` 的 UUID 每次启动/重开工程一样。
- 不要在 GUI 同时手改时间线；GUI 改完再 `GetItemListInTrack` 重新读。
- 免费版日志：`%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\logs\ResolveDebug.txt`（脚本报错含 lua 行号可查）。
- 保存：`PM:SaveProject()` → true；工程导出 `.drp`：`PM:ExportProject(P:GetName(), "C:/…/x.drp", true)` → true。
- 不要用 `pm:DeleteTimelines` / 删除素材做清理，除非用户确认。

## 8. 本机没装 Resolve 或连接不上时的离线路线

1. 用 `assets/plan.example.json` 的结构写好 `plan.json`；
2. 用 `scripts/make_srt.py` 产出 SRT；
3. 分镜、提示词、文案写入 `script.md`，生成/挑选的素材放 `assets/`；
4. 装好 Resolve 后：免费版 → `python plan_to_lua_console.py --plan plan.json --out cmds.lua`，进控制台逐行粘贴；Studio → `python resolve_build_from_plan.py --plan plan.json` 一步建工程与时间线，再进 GUI 精修与渲染。
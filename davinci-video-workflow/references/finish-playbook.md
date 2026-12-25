# 达芬奇基本套路·下：字幕、音频、交付与版本（2026-12-25 训练笔记）

上半篇（总流程、剪辑、调色、色彩管理、Look 配方）见 `references/edit-grade-playbook.md`。

---

## 5. 字幕与标题

**建字幕轨（免费版可用）**
1. 剪辑页时间线左侧轨头区域右键 → 添加字幕轨（Add Subtitle Track），生成 ST1（在视频轨上方）。
2. 播放头移到第一句开始 → 右键字幕轨 → 添加字幕（Add Subtitle）→ Inspector 字幕面板输入文本。
3. 拖字幕条左右边缘对齐口播；Inspector 的「添加新字幕」接着往下写。

**导入 SRT（本 skill make_srt.py 的产物走这条路）**
- 媒体池右键（或文件夹空白处）→ 导入字幕 → 选 `.srt` → 把字幕条拖到视频轨上方生成 ST1；
- 或右键字幕素材 → 用时间码插入到时间线（Insert Selected Subtitles to Timeline Using Timecode）；
- 文件必须是 **UTF-8（无 BOM）**，否则中文/法文会乱码；时间线默认起始码 01:00:00:00 时用「时间码插入」最稳，拖入方式按第一个字幕相对定位。
- 导入后必查：第一条、中间一条、最后一条是否和口播对齐；整轨偏移就全选字幕整体拖。

**自动字幕 = Studio 专属**
- Studio：时间线 > AI 工具 > 从音频创建字幕（Create Subtitles from Audio），可选语言（含普通话）、每行字数、行数、间隔；生成后仍要逐条校对专名、数字、同音字、换人。
- 免费版没有：用 `scripts/make_srt.py` 从口播稿生成 SRT 再导入，或手工输入。

**字幕样式**
- 选中字幕轨轨头 → Inspector 的 轨道（Track）面板：字体、字号、位置、描边、阴影、背景、大小写等（整轨统一）。
- 单条例外用 Customize Caption；改样式前先保存一份工程。

**导出字幕 / 烧录**
- 交付页 → 视频面板底部 → 展开 字幕设置 → 勾选 导出字幕：
  - **作为单独文件**：SRT / WebVTT / IMSC1 / DFXP，可多轨勾选（交 B 站/YouTube 外挂字幕选这个）。
  - **烧录到视频**：字幕直接烧进画面（短视频/课堂展示/无法开字幕的平台），会重新编码，需另存一版免得和外挂字幕叠加。
  - 嵌入字幕：仅当交付规范要求（MXF OP1A / QuickTime，CEA-608 等）。
- 只要 SRT：右键字幕轨轨头 > 导出字幕（SRT/VTT），不用重新渲染视频。

**标题与片头片尾**
- 特效库 > 工具 > 标题：Text+（现代、参数全）或 Fusion 标题模板（自带动画）。
- 拖到 V2/V3（不要 V1，会盖掉素材变成纯文字黑场）；Inspector 改文字、字体、字号、颜色、位置。
- 滚动片尾名单：Fusion 里 Text+ 加滚动/或内置片尾模板；逐字核对姓名与顺序，留够停留时间（每行 ≥ 2 秒或整体 ≥ 5 秒）。
- 字幕排版：中文每行 ≤ 16 字、最多两行，句长 ≤ 20 字就要断；留安全边距，别压脸、别被竖屏 UI 遮住（下 1/4 区域放人物时把字幕上移）。

---

## 6. 音频套路（Fairlight）

**轨道规范**：A1 对白、A2 音效、A3 音乐（或按 对白/环境/音效/音乐 分）；对齐规范比效果器更重要。

**对白处理链（按序插效果，点击效果条上的 Order 可改「EQ→动态→FX」）**
1. **降噪/修复**：有房间底噪先做。效果库搜 Noise Reduction 拖到轨 → 播放头放在 1–2 秒纯房间音上点 Learn/Auto Speech 采样噪声指纹 → 调 Threshold/Reduction，**减少量不要超过 70–80%**，过头会水下腔。
2. **高通 80–100 Hz**（切低频轰鸣、空调声、手持噪音）。
3. **减箱音/浑浊**：250–400 Hz 区域减 2–4 dB；刺耳区域 3–5 kHz 酌情减。
4. **压缩**：比例 3:1，阈值约 -18 dBFS 起，Attack 10 ms，Release 100 ms，平均增益衰减（GR）3–6 dB 为宜；加 Makeup 补回响度。
5. **去齿音 De-Esser**：6–8 kHz 附近找齿音频率。
6. **提清晰/暖度**：2–4 kHz 提 2–3 dB（清晰度），下限歌喉 3–5 dB 暖度，10 kHz 以上一点 air；宁少勿多。
- Fairlight 免费版就有 6 段参数 EQ、动态（门限/压缩/限幅）、De-Esser、Ducker、响度表等；AI Voice Isolation（人声隔离）、Dialogue Leveler（对白均衡）、AI 语音转换属 Studio。

**音乐与音效**
- 对白下 BGM 埋到 **-18 ~ -24 dBFS**（或比人声低约 12 dB）；无对白段可抬到 -6 ~ -12 dB；口播片选「少鼓点、中低频不抢人声」的铺底曲。
- **自动闪避 Ducker**：音乐轨效果器里加 Fairlight 的 Ducker，源（source）选对白轨，设衰减量与恢复时间；不想自动就手动在音量线上 Alt+单击 加关键帧。
- 音效只给动作点用（转场、提示、强调），不铺满；1 帧房间音垫在新镜头底下能防「声音断开」的突兀感。
- 轨道快捷键：S 独奏、M 静音、R 录音准备；Ctrl+Alt+= / Ctrl+Alt+- 调 clip 电平 ±1 dB。

**响度：两个指标别搞混**
- **dBFS / dBTP（峰值）**：防爆音；True Peak（dBTP）估算采样间峰值，转码后可能变高，母版一般限在 -1 dBTP。
- **LUFS/LKFS（感知响度）**：Integrated（整片平均）= 交付指标；Momentary（约 400ms）、Short Term（约 3 秒）只是过程读数；LRA=响度动态范围。
- 常用参考（交付文档优先）：EBU R128 广播 -23 LUFS / -1 dBTP；ATSC A/85 美国广播 -24 LKFS / -2 dBTP；Apple Podcasts 约 -16 LKFS / -1 dBTP；YouTube 平台侧常用目标 **-14 LUFS**（这是 Resolve 预设/业界参考，YouTube 官方上传指南未把它写成硬性合同；超过会被压小，低于不会自动抬高）。
- Resolve 里怎么测：Fairlight 调音台右上 响度表（Control Room 监视区）选标准（BS.1770/EBU R128/ATSC A/85/YouTube 等）；项目设置 > Fairlight 的 Target Loudness 默认 -23 LUFS，做 YouTube 可改 -14；测量前 **重置（Reset）**，从片头播到片尾（不要拖播放头，开了 Lock Metering to Transport 会重置），读 Integrated + Top True Peak。
- 交付页 音频 面板：**Normalize Audio** → **Optimize to Standard**（把整体响度拉进标准且压住真峰值，较安全）或 Normalize to Standard（只按标准整体增益，峰值可能超）；Standard 选 YouTube 或目标标准；渲染后仍要用 `ffmpeg -i x.mp4 -filter_complex ebur128=peak=true -f null -` 复测 Integrated / True peak。
- 别用「Normalize」修「人声被音乐盖住」——那是对白/BGM 电平问题，先调混音。

**验收**：手机小喇叭 + 耳机各听一遍；尤其查口播被 BGM 盖、爆音、结尾被截断。

---

## 7. 交付（Deliver）与导出参数

**流程**：交付页 → 渲染设置选 自定义导出（或预设作起点：H.264 Master / YouTube / TikTok）→ 文件名与位置 → **单剪辑（Single clip）** → 格式 MP4、编码 H.264 → 分辨率/帧率 = 时间线原生（别用预设改掉）→ 范围 **Entire Timeline**（有残留入出点就会只导一段，先 Alt+X 清除）→ 视频 质量 限制为 kbps → 高级设置：Encoding Profile=High、Network Optimization 勾选（moov 前置）、**不勾** Use proxy/optimized/cache → 音频 tab：导出音频、AAC、48 kHz、384 kbps（双声道）、总线 Bus 1 → 加入渲染队列 → 点 开始渲染（Start Render / Render All；只 Add 是不会渲染的）。
- 自检队列：Show Job Details 看时长对不对；改设置后要点 Update Job。
- 本机实测渲染 API 与回显见 `resolve-scripting.md` §6。

**YouTube 官方 SDR 上传达标值（H.264 High / MP4 / AAC 48k）**
- 720p：5 Mbps（24–30fps）/ 7.5 Mbps（48–60fps）
- 1080p：8 Mbps / 12 Mbps
- 1440p：16 Mbps / 24 Mbps
- 2160p 4K：35–45 Mbps / 53–68 Mbps
- 音频：AAC-LC 48 kHz 立体声 384 kbps；帧率保持录制/时间线帧率；渐进扫描；BT.709 SDR。
- 校内作业/课程展示/网盘：1080p H.264 限制 10–15 Mbps 更稳妥；有文件体积上限时按上限倒推码率。
- 画面全是渐变（天空、雾、暗场）且平台支持时可上 10bit（H.265 Main10）减色带；SDR 网络 8-bit 4:2:0 已是常态。

**编码选择**
- 网络交付：MP4 + H.264（兼容性最好）；4K/60 或要小体积用 H.265（HEVC），但确认平台与对方设备能播。
- 母版/二剪/调色交接：ProRes 422 HQ 或 DNxHR HQX（10-bit 4:2:2）；绿幕/VFX/字幕合成用 ProRes 4444（4:4:4）。
- HDR：必须 10-bit、Rec.2020、PQ 或 HLG；不要用 SDR 工程导出 HDR 标志；元数据（HDR10+/Dolby Vision）需要 Studio。
- Data Levels：一般 Auto；与 SDR 屏幕/平台不符出现泛白/死黑时再查 视频/全范围。
- 竖屏：时间线 1080×1920（或交付里勾垂直分辨率/改 1080×1920）；别用横屏导出再让平台裁。

**归档**：`.drp` 项目（文件 > 导出项目）+ `plan.json`/`script.md`/`subtitles.srt`/`assets/`/`renders/` 同目录；重大改版留旧成片不覆盖。

---

## 8. 免费版 vs Studio（Resolve 21.x）与 AI 功能边界

- **免费版（本机）**：完整剪辑/调色节点/Fairlight 基础（6 段 EQ、动态、Ducker、响度表）/Fusion/交付；输出上限 3840×2160 @ 60fps；单 GPU；无水印（用 Studio-only FX 预览时会带水印，不要出片）；字幕手工/SRT 可，自动字幕不可；21.1 起外部 Python 脚本与脚本菜单并入 Studio，**控制台 Lua 仍免费可用**（本机实测）。
- **Studio（一次性买断 $295）**：Magic Mask（神奇遮罩）、Voice Isolation/Dialogue Leveler、语音转字幕与文本剪辑、空间/时域降噪 UltraNR、Speed Warp、Super Scale、Smart Reframe、IntelliTrack、物体移除、重新打光、21 的 AI 新工具（IntelliSearch、Speech Generator、CineFocus、Face Age/Reshape、Blemish Removal、SlateID、UltraSharpen、Motion DeBlur 等）、多 GPU、32K、HDR10+/Dolby Vision 元数据、21.1 的 MCP/AI 助手集成。
- 工作原则：写方案前先确认功能属免费还是 Studio；免费没有就写降级方案（例：Magic Mask → Power Window+跟踪；自动字幕 → make_srt.py+导入；Voice Isolation → Fairlight 降噪+高通）。

---

## 9. Resolve 21 / 21.1 / 21.2 版本要点（2026）

- **Resolve 21（2026-06 发布）**：新增 照片（Photo）页；MultiMaster Trim Manager（一条时间线出多 HDR/SDR trim）；节点编辑器 图层列表视图；群组调色版本；Fusion Krokodove 70+ 图形；Fairlight 轨道文件夹；6 段 Clip EQ（快编/剪辑/Fairlight 全页可用）；原生 OGraf HTML 图形与 Lottie 动画；Fusion 特效可在剪辑/快编页关键帧面板直接调；多个新 AI 工具（Studio）。
- **21.1（2026-09）**：AI 助手集成（Claude/Codex，Studio）；**外部 Python 脚本移到 Studio**（免费版仅控制台）；多机位时间线查看器模式与 25 机位切换快捷键；修剪编辑器支持监视器拖拽；标记导出 PDF；Inspector 预设；各 HDR 格式独立 trim；新增 GoPro Log、DJI D-Log2、Leica L-Log 等色彩空间。
- **21.2.2（2026-12，本机）**：Blackmagic RAW 6.1；Nikon 相机控制（Studio）；场景剪切检测改进；Studio 脚本 API 与免费版若干修复。

---

## 10. 常见翻车清单（出片前逐条排除）

- 帧率没提前定 → 剪辑后改帧率导致抖动/时长错位。
- 代理/优化媒体/缓存被带入成片：交付高级设置误勾 Use proxy/optimized media/render cache。
- 双重色彩转换：RCM 已托管，又叠输入 CST/LUT → 对比爆、颜色怪。
- Log 素材没归一就调 → 灰平画面靠 Contrast 硬拉。
- 节点全堆一个、不命名 → 想改肤色只能全盘重来。
- 二级不看蒙版（Shift+H）→ 肤色漏选/选到背景，边缘在动。
- 矢量示波器硬把肤色按到线上、波形硬把每镜都拉满 → 风格死亡。
- 字幕 SRT 不是 UTF-8 → 中文乱码；时间线起始码没注意 → 整轨偏移。
- 只盯 dBFS 峰值不看 LUFS；BGM 压着人声；把 Optimize to Standard 当万能。
- 交付范围残留 In/Out 只渲染一段；入队没点 Start Render。
- 4K 用 1080p 码率导出 → 糊；竖屏按横屏导出。
- 输出同名覆盖旧版；素材被移走/网盘同步退出 → 离线媒体。
- 调色全程只看笔记本屏且不休息 → 30 分钟后眼适应，色偏看不出来。

---

## 11. 信息来源（2026-12-25 检索）

官方/手册类：
- Blackmagic Design 中文站：DaVinci Resolve 新增功能（21）、Edit 页功能介绍
- The Beginner's Guide to DaVinci Resolve 20 / The Colorist Guide to DaVinci Resolve 18（Blackmagic 官方 PDF 要点）
- Blackmagic 发布稿：DaVinci Resolve 21.1 / 21.2.2

教程与参考（交叉验证）：
- davinciresolveclub.com：Color Grading Workflow / RCM vs CST / Scopes Explained / Keyboard Shortcuts 21 / Audio Levels & LUFS / Subtitles / Proxy Workflow / Export / Free vs Studio
- davinciresolve21.com：Color Grading Basics / Workflow Order / Scopes / Export Settings / Shortcuts
- frame.io：节点类型 Serial/Parallel/Outside；RCM vs CST 对比
- cromostudio.it：节点顺序与示波器读法
- pixflow.net：色轮/曲线/HSL 曲线速查；Fairlight 对白链与平台响度
- larridordan.com：音频 EQ/动态/交付页 Audio 归一
- davinciresolveclub / lazi-akademie / obsbot / inputzen：快捷键表（Win 默认映射）
- newvfx.com：青橙调色教程；edit-films.com：日文 7 步与三种 look；platzi：Teal & Orange 节点结构
- blackmagicdesign 官方 What's New（21 新功能列表）

数值均为社区/教程通行起点，不是硬性标准；平台规范与交付文档优先。

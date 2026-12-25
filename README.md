# agent-workflow-skills

豆包 / 办公模式自建的 Agent Skill 合集。

## goal-to-workflow

把模糊目标与验收标准转成明确、可执行、可验收工作流的元技能：先写任务卡与验收判据，再拆阶段、定通道、留证据。

## davinci-video-workflow

以达芬奇（DaVinci Resolve）为主剪辑软件的端到端视频剪辑工作流技能。
覆盖：目标 → 验收判据 → 分镜与提示词 → 环境探测 → 建工程 / 粗剪 / 精剪 / 字幕 / 调色 / 音频 / 渲染 → 逐条验收。
包含 Resolve 21.1+ 免费版可用的「控制台 Lua」脚本通道：`plan.json` → `scripts/plan_to_lua_console.py` 生成 Lua 命令 → 在 Resolve 的 工作区 > 控制台（F6）逐行粘贴执行。

2026-12-25 训练补充（网络资料交叉整理，非本机逐项实测）：
- `references/edit-grade-playbook.md`：达芬奇基本套路·上——工作流总览、页面分工、剪辑套路（三点编辑 / J-L cut / 节奏转场）、调色七步、节点树、示波器、色彩管理（RCM / CST / LUT）、Look 配方、静帧与版本。
- `references/finish-playbook.md`：达芬奇基本套路·下——字幕与标题、Fairlight 对白链与 LUFS 响度、交付码率与编码、免费版 vs Studio 边界、Resolve 21.x 版本要点、翻车清单、来源。
- `references/shortcuts-cn.md`：Windows 默认快捷键速查（剪辑 / 修剪 / 调色节点 / Fairlight / Fusion / 交付）。
- `references/ae-transitions-and-editing-playbook.md`：AE 转场动画与剪辑技巧积累——转场选型与参数基线、F9/速度曲线/运动模糊/表达式速查、A-01~A-20 配方（推近、甩镜、形状/蒙版擦除、Luma Matte、内置 Wipe、Gradient Wipe、Card Wipe、Fast Box Blur、闪白、Glitch、遮挡、Match Cut、3D 相机、速度坡道、动态文字、湍流、分屏、径向模糊、无缝循环）、剪辑点/J-L cut/节奏/音效/叙事包装、AE→DaVinci/Fusion 对照与来源。

## 安装

把需要的 skill 文件夹整个复制到豆包技能目录（例如工作区 `.user_skills/` 或 `.skills/`），重新打开会话即可识别。
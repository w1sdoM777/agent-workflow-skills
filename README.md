# doubao-skills

豆包 / 办公模式自建的 Agent Skill 合集。

## goal-to-workflow

把模糊目标与验收标准转成明确、可执行、可验收工作流的元技能：先写任务卡与验收判据，再拆阶段、定通道、留证据。

## davinci-video-workflow

以达芬奇（DaVinci Resolve）为主剪辑软件的端到端视频剪辑工作流技能。
覆盖：目标 → 验收判据 → 分镜与提示词 → 环境探测 → 建工程 / 粗剪 / 精剪 / 字幕 / 调色 / 音频 / 渲染 → 逐条验收。
包含 Resolve 21.1+ 免费版可用的「控制台 Lua」脚本通道：`plan.json` → `scripts/plan_to_lua_console.py` 生成 Lua 命令 → 在 Resolve 的 工作区 > 控制台（F6）逐行粘贴执行。

## 安装

把需要的 skill 文件夹整个复制到豆包技能目录（例如工作区 `.user_skills/` 或 `.skills/`），重新打开会话即可识别。

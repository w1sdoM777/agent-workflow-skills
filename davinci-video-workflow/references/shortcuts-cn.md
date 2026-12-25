# 达芬奇 Windows 默认快捷键速查（中文界面配对）

来源：Resolve 21.1 参考手册要点 + 多份 2026 快捷键表交叉整理（2026-12-25）。**默认键盘预设**；若装过 Premiere/FCP 预设或改过键，以「DaVinci Resolve > 键盘自定义（Ctrl+Alt+K）」窗口为准。
同一按键在不同页面含义不同（如 Ctrl+D 在剪辑页是改时长、在调色页是开关当前节点）；Ctrl 对应 Mac 的 Cmd，Alt 对应 Option。面板焦点也影响按键生效（先点一下目标面板）。

---

## 1. 全局 / 页面

- Ctrl+Alt+K：键盘自定义（Keyboard Customization）
- Shift+1：项目管理器（Project Manager）
- Shift+2：快编页　Shift+3：剪辑页　Shift+4：Fusion　Shift+5：调色页　Shift+6：Fairlight　Shift+7：交付页（部分配置为 Shift+8，以本机为准）
- Shift+9：项目设置
- Ctrl+S：保存工程　Ctrl+Z：撤销　Ctrl+Shift+Z：重做
- Ctrl+N：新建时间线　Ctrl+I：导入媒体
- Ctrl+Z 之后 Ctrl+Shift+Z 重做；Ctrl+F：监视器全屏
- Z：监视器缩放到适合窗口　Shift+Z：整条时间线缩放切换
- Shift+Ctrl+W：开/关浮动视频示波器（媒体/调色/交付页）
- Ctrl+Alt+K 之外的偏好：Ctrl+,（逗号）打开偏好设置

## 2. 播放与导航

- 空格：播放/暂停
- J / K / L：倒放 / 停 / 正放（连按 J 或 L 加速，按 K 停）
- ← / →：上一帧 / 下一帧　Shift+← / →：跳一秒
- ↑ / ↓：上一个 / 下一个剪辑点（选中片段时改选片段）
- Home / End：时间线开头 / 结尾
- Shift+I / Shift+O：跳到时间线入点 / 出点
- Ctrl+/：循环播放开关；Alt+空格：从入点到出点播放
- Shift+Up / Shift+Down：上/下一个标记

## 3. 标记

- M：添加标记（播放中连按可改颜色/加备注）
- Shift+M：修改当前标记
- Alt+M：删除标记（部分预设）
- Alt+I / Alt+O：清除入点 / 出点　Alt+X：同时清除入点与出点
- X：标记当前片段为出入点

## 4. 剪辑页：选择与模式

- A：选择模式　B：刀片模式（点击即切）　T：修剪模式　W：动态修剪模式（J/K/L 修剪）
- S：修剪模式下切换 滑移（Slip）/ 滑动（Slide）
- V：选中离播放头最近的剪辑点　Shift+V：选中播放头下的片段
- U：在出点、入点、整段之间循环选择（配合修剪）
- Ctrl+Shift+L：开关「链接选择」（音视频联动）
- Ctrl+Alt+L：链接 / 取消链接所选片段
- Alt+U：在 视频+音频 / 仅视频 / 仅音频 之间切换选择
- N：吸附开关
- D：启用 / 停用所选片段
- Y：选中当前轨播放头之后所有片段；Ctrl+Y：之前；Alt+Y：所有轨播放头之后；Ctrl+Alt+Y：所有轨之前
- Alt+1..8：设置/切换视频目标轨（再按一次取消）；Ctrl+Alt+1..8：音频目标轨
- Alt+F9：所有视频轨自动选择开关；Ctrl+Alt+F9：所有音频轨
- Alt+Shift+9：锁定/解锁全部视频轨；Alt+Shift+F9：全部音频轨

## 5. 剪辑页：把素材放进时间线（三点编辑）

- I / O：源监视器打 入点 / 出点
- F9：插入（后面整段往后推）
- F10：覆盖（不改变总时长）
- F11：替换（按时间线被替换片段时长）
- F12：置顶（放到上方下一个空轨）
- Shift+F10：波纹覆盖
- Shift+F11：适配填充（变速填满选中区间）
- Shift+F12：追加到时间线末尾
- Ctrl+C / Ctrl+V：复制 / 粘贴　Ctrl+Shift+V：插入粘贴
- Alt+V：粘贴属性（可只粘调色/插件/特效等）
- Ctrl+X：剪切并留空　Ctrl+Shift+X：波纹剪切

## 6. 剪辑页：切、删、修剪

- Ctrl+B：在播放头切开所选/当前轨目标片段（部分配置为 Ctrl+\，两者都可在键盘自定义里查「在播放头处分割片段」）
- Delete / Backspace：删除所选（**留空隙**，lift）
- Shift+Delete：波纹删除（删除并合上空隙，ripple delete）——若键盘无小退格键，以菜单「波纹删除」或自定义键为准
- Ctrl+T：给选中剪辑点加默认转场（叠化）；Alt+T：仅视频转场；Shift+T：仅音频转场
- Ctrl+R：打开变速控制（Retime Controls）
- Ctrl+D：更改片段时长（Duration）
- E：把最近的剪辑点延伸到播放头
- Shift+[ / Shift+]：把片段起点/终点波纹修剪到播放头（对白「从这儿开始说」最常用）
- [ / ]：修剪起点/终点到播放头（不波纹）
- , / .：向左 / 右推 1 帧；Shift+, / Shift+.：推 5 帧（步长在偏好设置里改）
- Alt+, / Alt+.：滑移（Slip，片段位置不变、内容前后挪）；Alt+Shift+, / Alt+Shift+.：滑动（Slide，片段整体挪、相邻剪辑点跟着变）
- Ctrl+\（或 Ctrl+B）切刀 + Shift+Delete 波纹删 = 口播去废话组合拳
- Ctrl+- / Ctrl+=：缩小 / 放大时间线
- Ctrl+= 之外的纵向缩放：Shift+滚轮 改轨高

## 7. 调色页（Color）

**节点**
- Alt+S：在当前节点后加 串行节点（最常用）
- Shift+S：在当前节点前插入 串行节点
- Alt+K：把串行节点追加到节点树末尾
- Alt+P：加 并行节点（Parallel）
- Alt+L：加 图层节点（Layer / Layer Mixer）
- Alt+O：加 Outside 节点（反转上一个节点的遮罩/限定器）
- Alt+C / Alt+Q / Alt+G / Alt+B：带 圆 / 线性渐变 / 多边形 / 曲线 窗口的串行节点
- Alt+Y：加 Splitter/Combiner 节点
- Alt+Shift+; / Alt+Shift+'：上一个 / 下一个节点
- Ctrl+D：启用 / 停用当前节点
- Alt+D：启用 / 停用全部节点
- Shift+D：旁路全部调色与 Fusion 特效（看原片）
- E：提取当前节点（Extract）；Delete/Backspace：删除当前节点
- Ctrl+Y：新建调色版本　Ctrl+U：回默认版本　Ctrl+B / Ctrl+N：上一版 / 下一版（部分配置）

**示波器、对比与静帧**
- Shift+H：限定器高亮模式（只看选区）；Alt+Shift+H：黑白蒙版高亮
- Ctrl+W：与 Gallery 选中静帧 Image Wipe 对比；Alt+W：反向；Ctrl+Alt+W：分屏对比
- Ctrl+Alt+G：抓静帧（Grab Still）到 Gallery
- Ctrl+Shift+W：浮动示波器
- Ctrl+D / Shift+D 见上：单节点对比 / 全体旁路

**跟踪与关键帧**
- Ctrl+T：窗口向前跟踪　Alt+T：向后跟踪　Ctrl+Alt+T：取消跟踪
- Ctrl+[ ：在当前帧设关键帧
- Shift+Home：重置当前节点；Shift+Ctrl+Home：重置全部调色保留节点

## 8. 剪辑页常用辅助

- Ctrl+Alt+= / Ctrl+Alt+-：所选片段 clip 音量 +1 dB / -1 dB（Fairlight 同）
- Alt+拖素材到时间线：只带入视频（或音频）；Alt+拖已放置片段：复制；Shift+拖：垂直保持对齐
- 调色页常用 ⇄ 剪辑页：Shift+5 调色。

## 9. Fairlight（音频）

- S：独奏所选轨　M：静音所选轨　R：录音准备
- Ctrl+R：开始/停止录音（与剪辑页 Retime 冲突，看页面）
- Alt+单击 音量线：加音量关键帧
- Ctrl+B：在播放头分割音频片段
- Alt+S：独奏（Fairlight 里；调色页里是加串行节点）
- Ctrl+Shift+; / Ctrl+Shift+P 等：跨轨扩展选择（少用可略）
- 交付页 Audio：不做快捷键，走面板（Normalize/Optimize to Standard）

## 10. Fusion

- Shift+空格：搜索/添加工具（最常用，比翻菜单快）
- 1 / 2：把选中节点送到左 / 右监视器
- Ctrl+空格：预览渲染当前帧（部分版本为 Ctrl+Space / F4 切分屏）
- Ctrl+C / Ctrl+V：复制/粘贴节点
- Ctrl+K：隐藏/显示视图控件（Viewer 控件的开关，视版本）
- F4：单/双监视器布局切换（部分版本）

## 11. Deliver（交付）

- 交付页内无必须快捷键；常用：Ctrl+R（开始/停止渲染，部分配置默认）
- 渲染前检查项：单剪辑（Single clip）、Entire Timeline、编码 H.264、分辨率/帧率同时间线、码率限制（kbps）、音频 AAC 48k、未勾代理/优化/缓存。

## 12. 速记优先级（新手只背 20 个）

必背：空格、J/K/L、←/→、↑/↓、A/B/T、I/O、Ctrl+B、Shift+Delete（波纹删）、Shift+[、]、Ctrl+T、F9、F10、Shift+Z、N、D、Ctrl+Z、Ctrl+S、Ctrl+Alt+K。
调色必背：Alt+S（串行节点）、Alt+P（并行）、Alt+O（Outside）、Ctrl+D（开关节点）、Shift+D（看原片）、Shift+H（看蒙版）、Ctrl+Alt+G（抓静帧）、Ctrl+W（对比静帧）、Ctrl+Y（新版本）。
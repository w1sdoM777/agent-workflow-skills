# AE 转场动画与剪辑技巧积累（2026-12-25 训练）

定位：这份文档是 `davinci-video-workflow` 的「AE 转场与剪辑方法库」。主剪辑软件仍是 DaVinci Resolve，但 AE 的转场思路、动效结构和曲线方法可以直接迁移到 Resolve / Fusion，也可在以后使用 AE 时按配方复刻。

状态约定：本文件为网络资料交叉验证后的方法论与配方，**未在本机 AE 逐条实测**，统一标「待实测」；真正落到 Resolve 做片时，优先执行 `references/motion-and-transitions-library.md` 中已实测的 E-xx 通道，AE 配方用于选型、设计参数和 Fusion 对照。

---

## 0. 一句话原则

转场不是「加个特效」，而是把观众的注意力从镜头 A 平滑交到镜头 B。先找 A/B 的共同点（运动方向、形状、颜色、构图、声音），再决定用运动、遮罩、模糊、光效还是声音完成接力；没有共同点时，硬切或声音先行往往比花哨转场更高级。

---

## 1. 转场选型：先看两个镜头是什么关系

- 同一个主体发生位移/变化：匹配剪辑（Match Cut）或形状锚点变形（Morph），少用特效遮盖。
- 不同时间、同一主题：踩拍硬切（Cut on Beat），最便宜也最有力。
- 不同地点、相近能量：甩镜（Whip Pan）或缩放冲击（Zoom Punch），用运动带走视线。
- 两个章节/段落：品牌色形状擦除或颜色转场，让它像章节标记。
- 不能丢失当前观看位置：从画面中的元素生长出遮罩揭示（Masked Reveal），不要让画面先变黑。
- 情绪/色调硬转折：闪白、闪黑或 Dip to Color，制造一次有意的「眨眼」。
- 美感空镜/慢内容：叠化或漏光擦除，任何快转场都会和节奏打架。

补充判断：

- 景别/机位越接近，越不能直接硬切，优先用运动、遮挡或遮挡物转场。
- 有口播/旁白时，转场服务语义，不要每句话都甩镜。
- 全片转场语言要统一：同一支片子只用 1-2 种主动转场，其余硬切或 J/L cut。

---

## 2. 时间轴参数基线（以 25fps 为例）

- 甩镜 / 缩放冲击：重叠 6-10 帧，切点放在运动最快、模糊最重的一帧。
- 形状 / 蒙版擦除：8-12 帧，切点在擦除中段，前段快、落点慢。
- 内置擦除/渐变擦除：8-12 帧，切点约 50% Completion。
- 闪白 / 闪黑 / 曝光脉冲：2-6 帧，踩在音乐重拍上，不加缓动或只保留极短缓动。
- 叠化：12-20 帧，中点切；太长会让画面长时间「半透明发灰」。
- 故障转场：总长不超过 0.5 秒，通常 3-8 帧的故障爆发就够。
- 3D 推进 / 卡片翻转：20-30 帧，带缓动，落点要稳。
- 速度坡道：加速/减速各留 6-12 帧手柄，不要一帧硬拐。
- 音效配合：whoosh/swish 对齐运动峰值，impact/sub drop 对齐落点，riser 提前 0.5-1 秒铺。

---

## 3. 关键帧、曲线与运动模糊基本功

### 3.1 缓动不是「点一下 F9」就完事

- 选中关键帧按 F9 加 Easy Ease；再到图表编辑器（Graph Editor）调速度曲线。
- 过渡类运动的理想曲线：起步柔和 → 中段（切点附近）最快 → 落点柔和减速。
- 入场与出场要分别调影响量：AE 关键帧速度窗口里的 Influence 常从 70-85% 起试。
- 线性关键帧会显得机械；全程线性是「廉价感」的最大来源之一。

### 3.2 速度曲线 vs 数值曲线

- Speed Graph 看速度快慢，最适合调甩镜、缩放、位置移动的节奏。
- Value Graph 看数值变化，适合精确过冲、回弹、弧线路径。
- 多图层一起转场时，A 的最后一个关键帧与 B 的第一个关键帧速度方向要一致、峰值尽量落在同一帧。

### 3.3 运动模糊（Motion Blur）

- 图层开关和合成总开关都要开；别只开一个。
- 合成设置 Advanced 里的 Shutter Angle：180° 是常见起点，快速甩镜可试 270-360°，720° 会非常糊。
- 运动模糊适合快速位移/缩放/旋转；文字可读性优先、UI 清晰优先时不要滥用。
- 自己用 Directional Blur / Radial Blur 叠一层「可控模糊」：0 → 峰值 → 0，只在最快几帧拉满。

### 3.4 调整图层与预合成

- 转场效果优先加在 Adjustment Layer 上，不直接破坏原素材层。
- 复杂转场先把 A/B 各自 Pre-compose，命名清楚（SHOT_A / SHOT_B），再在上层做转场。
- 需要景深/3D 时记得 Collapse Transformations / Continuously Rasterize 的取舍；放大超过 120-130% 容易糊，先看原素材分辨率。

### 3.5 表达式速查（可复制到属性表达式框）

```js
// 时间驱动缓动：0-0.35 秒从 0 到 100
ease(time, 0, 0.35, 0, 100)

// 线性版本：需要匀速时用
linear(time, 0, 0.5, 0, 100)

// 关键帧循环（预合成/动效底层循环）
loopOut("cycle")
loopOut("pingpong")

// 轻微手持感/故障抖动，幅度要小
wiggle(2, 5)

// 用 CTRL 图层的滑块统一控制整段转场（把 Slider 拖到表达式上也能生成）
var s = thisComp.layer("CTRL").effect("Slider Control")("Slider");
value * s
```

表达式使用纪律：先能手动关键帧跑通，再用表达式；表达式是加速器，不是用来掩盖没想清楚的动画逻辑。

---

## 4. AE 转场配方库（A-01 ~ A-20）

每条先做 3-5 秒小样验证，再上正片；状态先统一「待实测」，真跑过再改成「已实测 + 日期/证据」。

### A-01｜平滑推近转场（Smooth Zoom / Zoom Punch）
- 适用：产品特写、口播转空镜、旅行/Reels 节奏点。
- 通道：剪辑页/变换关键帧 + 运动模糊；可叠 Adjustment Layer 的 Radial Blur。
- 做法：把 SHOT_A / SHOT_B 预合成，A 在切前 10 帧从 Scale 100% 推到约 160%，B 从约 160% 回落到 100%，峰值对齐切点；给 A 末尾 `out`、B 开头 `in` 调陡速度曲线；开启图层与合成运动模糊；镜头的放大中心对准脸/产品/文字等视觉锚点。
- 参数起点：10 帧（25fps 约 0.4s）；Scale 100→160→100；Radial Blur 0→20-40→0 仅峰值出现。
- 验收：100% 回放时中心点不漂移，切点两侧方向一致，边缘不露黑边。
- 状态：待实测。
- 坑：没有视觉锚点的盲推、放大超过 200% 导致糊、只给 A 加缓动而 B 一帧跳回 100%。

### A-02｜甩镜转场（Whip Pan）
- 适用：快节奏 Vlog、转场卡点、旅行/运动蒙太奇。
- 通道：Position 关键帧 + Directional Blur + Motion Blur + 音效。
- 做法：A 在 8-12 帧内向同一方向快速移出画面；B 从相反边缘进入并减速落位；A 更快出、B 更慢进，峰值对齐切点；Directional Blur 方向与位移一致，Blur Length 0→60-120→0；必要时加 Motion Tile（镜像边缘）防止露边；叠 whoosh 音效。
- 参数起点：1920×1080 下位移 1000-2000px；8-12 帧；模糊峰值 60-120；可加 2-6° 旋转增味。
- 验收：A 向左则 B 继续向左（方向不反转）；峰值帧几乎全糊，切点藏得住。
- 状态：待实测。
- 坑：A/B 运动方向相反、模糊方向与运动方向不垂直/不平行、背景边缘露黑、音效晚于运动峰值。

### A-03｜形状擦除转场（Shape Wipe）
- 适用：品牌片、SaaS/产品演示、章节切换。
- 通道：形状图层 + Scale/Position 关键帧；或 Shape 作为 Alpha/Luma Matte。
- 做法：新建圆形/圆角矩形/斜切形状层，放在转场起点；动画其 Scale/Position 直到盖满全屏；盖满时切换下层镜头；再用同一个形状反向揭示 B（或复制形状做 Matte）；缓动先快后慢，检查四角是否完全盖住。
- 参数起点：8-12 帧；圆形适合通用，斜线更动感，圆角矩形更现代；颜色取品牌主色/画面已有色。
- 验收：无未覆盖的边角闪黑；形状边缘抗锯齿干净；颜色不刺眼。
- 状态：待实测。
- 坑：形状颜色和画面无关导致像贴片、硬边毛糙、盖满帧没对齐切点。

### A-04｜蒙版揭示转场（Mask Reveal）
- 适用：编辑感短片、文字/产品揭示、极简动效。
- 通道：A/B 图层蒙版（Mask Path）或独立形状 Alpha Matte。
- 做法：B 放上层，在 B 上画 Mask（矩形/椭圆/钢笔路径）；Mask Path 从窄到全屏打关键帧；同时给 Mask Feather 10-40px，让边缘柔和；如要复用一个揭示，用独立形状层做 Alpha Matte。
- 参数起点：8-12 帧；Feather 10-40px（1080p）；不要用过重羽化把画面弄脏。
- 验收：揭示边缘跟拍摄元素方向一致；回放无边缘闪烁。
- 状态：待实测。
- 坑：蒙版路径点数太多导致手滑、羽化后边缘透明度不均、B 的画面还没铺满就切完。

### A-05｜亮度遮罩/渐变擦除（Luma Matte / Gradient Wipe）
- 适用：有机形状揭示、情绪转场、自定义遮罩转场。
- 通道：Track Matte（Luma Matte）+ Gradient/Shape 层。
- 做法：做黑白渐变或移动白色形状作为 Matte 层；给渐变位置/亮度打关键帧，让亮部先揭示 B；把 Matte 层放在 B 上方，B 的 Track Matte 选 Luma Matte；可叠加模糊/噪波让边缘更有机。
- 参数起点：8-15 帧；渐变方向沿画面运动方向；噪波强度 5-15% 即可。
- 验收：过渡区域不出现整屏灰雾，亮部先出、暗部后出符合预期。
- 状态：待实测。
- 坑：把 Luma Matte 和 Alpha Matte 搞混、Matte 层开错显示开关、渐变过黑导致一半时间画面不动。

### A-06｜内置擦除（Linear / Radial / Iris Wipe）
- 适用：信息型视频、对比展示、快速章节转场。
- 通道：Effect → Transition → Linear Wipe / Radial Wipe / Iris Wipe / Venetian Blinds / Block Dissolve。
- 做法：把 B 放上层或把效果加到 A 上让 A 逐步透明露出 B；给 Transition Completion 从 0% 到 100% 打关键帧（Iris Wipe 没有 Completion，改动画 Radius）；调 Wipe Angle / Feather；配轻微缓动。
- 参数起点：8-12 帧；Feather 10-30px；Iris 点数 6-32，圆形用内外半径相等；Venetian Blinds 宽度不要过密。
- 验收：切点在 Completion 50% 附近；Best 质量下边缘抗锯齿正常。
- 状态：待实测。
- 坑：在 Draft 质量下看边缘以为坏了、在 8bpc 项目用效果没开 Best、整段都用一个擦除显得像 PPT。

### A-07｜渐变擦除（Gradient Wipe）
- 适用：按亮度从某区域开始揭示，适合不规则/地图/纹理转场。
- 通道：Effect → Transition → Gradient Wipe + Gradient Layer。
- 做法：新建渐变层（黑到白），必要时模糊；把渐变层作为 Gradient Wipe 的 Gradient Layer；动画 Transition Completion 0→100%；调整 Transition Softness。
- 参数起点：8-12 帧；Softness 10-30；渐变层不要和画面在一个预合成里互相引用。
- 验收：像素按渐变亮度顺序显现，切点落在中段。
- 状态：待实测。
- 坑：渐变层被隐藏后效果失效、黑场位置没设计导致揭示方向奇怪。

### A-08｜卡片翻转 / 百叶窗（Card Wipe / Venetian Blinds）
- 适用：片头、栏目包装、科技/数据类章节转场。
- 通道：Effect → Transition → Card Wipe / Venetian Blinds。
- 做法：Card Wipe 设 Rows/Columns 6-20、Flip Axis Y、Transition Width 10-30、Back Layer 设为 B；加轻微摄像机倾斜/灯光让卡片有体积；动画 Transition Completion 0→100%；缓动先快后慢。
- 参数起点：10-18 帧；Randomness 0.1-0.3 增加自然感；不要超过 20 行/列避免密恐。
- 验收：卡片背面显示 B 且方向正确；无闪烁/穿插。
- 状态：待实测。
- 坑：Back Layer 没预合成、行列太密导致摩尔纹、整片反复用同一套显得模板化。

### A-09｜快速方框模糊穿透（Fast Box Blur Through）
- 适用：无共同视觉锚点、只想让切点变柔和；口播转 B-roll。
- 通道：Adjustment Layer + Fast Box Blur（或 Gaussian Blur）+ 关键帧。
- 做法：在 A/B 交叠处放 Adjustment Layer；Blurriness 0→50-100→0；速度曲线做成「陡升慢落」；切点放在最糊帧；可加 3-5% 曝光脉冲提升冲击。
- 参数起点：6-10 帧；Blurriness 50-100（1080p）；峰值只占 1-2 帧。
- 验收：切点处看不出硬跳；落点恢复清晰时不过曝。
- 状态：待实测。
- 坑：整段 30 帧都在糊、把文字/UI 也糊掉、峰值太早导致切点露出。

### A-10｜闪白 / 曝光脉冲（Flash / Dip to Color）
- 适用：章节切换、音乐 drop、强转折、预告片节奏。
- 通道：Adjustment Layer + Exposure/Levels/Glow；或 Solid + Opacity。
- 做法：切点前 1-2 帧曝光快速推高到过曝，切点后 2-4 帧回落；或直接白/黑 Solid 在切点前后各 1-3 帧盖满；踩在音乐重拍上；可叠一个短 impact 音效。
- 参数起点：总长 2-6 帧；白场亮度别长时间刺眼；Dip to Color 可用品牌色。
- 验收：回放像一次「眨眼」而不是字幕闪烁；不会引起不适/闪烁风险。
- 状态：待实测。
- 坑：闪白过长导致像过曝事故、没有声音配合变突兀、全片用太多次。

### A-11｜故障转场（Glitch / RGB Split）
- 适用：科技/赛博/游戏/快节奏卡点。
- 通道：Turbulent Displace / Displacement Map + 色散（RGB Split）+ 切片。
- 做法：切点前 3-8 帧给画面加噪波位移，幅度随机跳变；复制图层分离 R/B 通道水平偏移 5-20px；用形状切一条水平条带随机跳位；切点后瞬间归零恢复清晰；叠短促 glitch 音效。
- 参数起点：总长 <0.5s；位移 10-40px；RGB 偏移 5-20px；每 1-2 帧变化一次。
- 验收：只在切点爆发，平时画面干净；不遮住关键文字。
- 状态：待实测。
- 坑：故障拖太久、RGB 分离导致字幕重影、全片滥用显得廉价。

### A-12｜前景遮挡转场（Object Wipe）
- 适用：旅行/探店/叙事片最自然的转场；两个镜头没有共同点时。
- 通道：实拍遮挡素材或自绘前景蒙版 + 关键帧。
- 做法：A 的尾部让一个近距离物体（人/柱子/车/手/门框）从画面一侧扫过并盖满镜头；B 的开头从同一方向让遮挡物离开画面；如果没实拍，可用带透明通道的前景素材层在 A/B 上做同样位移；配轻微 whoosh。
- 参数起点：6-12 帧扫过；遮挡物边缘带一点运动模糊；方向保持一致。
- 验收：切点正好在遮挡物盖满那一帧；观众感觉是一个连续动作。
- 状态：待实测。
- 坑：遮挡物太小盖不满、A/B 方向反了、边缘绿幕没抠干净。

### A-13｜匹配剪辑 / 图形匹配（Match Cut / Graphic Match）
- 适用：叙事/旅行/成长片的高记忆点转场，最不依赖特效。
- 通道：剪辑点 + 构图/形状/颜色/运动匹配（必要时用 Mask/Morph 辅助）。
- 做法：找出 A/B 共有的视觉锚点（圆、地平线、门框、手、眼睛、相似构图或同方向运动）；在时间线上把共有元素放到画面同一位置、相近大小；切在形状最重合的一帧；需要顺滑时用蒙版/形状层做局部交叉+Morph。
- 参数起点：锚点占画面大小相近；切点前后各留 6-12 帧运动；可用 2-4 帧交叉叠化润色。
- 验收：观众第一遍看时注意力落在共同元素上，不觉得画面跳。
- 状态：待实测。
- 坑：只匹配颜色不匹配位置、运动方向相反、靠特效硬盖导致叙事断裂。

### A-14｜3D 相机推进 / 卡片翻转（3D Camera Push / Flip）
- 适用：片头、空间感转场、卡片/墙面/屏幕穿梭。
- 通道：3D Layer + Camera + Null 旋转；或 Card Wipe/CC Cylinder。
- 做法：把 A/B 预合成设为 3D 层；建 Camera；让相机向前穿过 A（或让 A 向后飞出）；B 放在更深/更后方，相机继续前进进入 B；要卡片翻转则把 A/B 关到同一个 Null 下，旋转 Null 90°；开启运动模糊；相机运动留 20-30 帧并缓动。
- 参数起点：相机推进距离按场景 1000-3000px 起试；落点缓动 85-90%；快门角 180-270°。
- 验收：透视关系合理、无露底黑边、落点稳定不晃。
- 状态：待实测。
- 坑：预合成尺寸不一致、相机没缓动导致晕、放大后像素不够。

### A-15｜速度坡道转场（Speed Ramp / Time Remap）
- 适用：动作/运动/旅行片，把时间压缩当作转场。
- 通道：Layer → Time → Time Remap / Time Stretch；帧混合或光流。
- 做法：在 A 的尾部把速度从 100% 拉到 300-600% 甚至抽帧，在 B 的开头从高速回到 100%；让速度峰值与音乐重拍/切点对齐；给变速曲线做缓入缓出；必要时用光流补帧；讲话素材保留音高或干脆静音。
- 参数起点：变速区间各 6-12 帧；慢动作低于约 20-30% 才考虑光流；光流不适合细线/文字/复杂几何。
- 验收：速度变化不卡顿；肢体/头发/细线没有严重拉扯；音高正常。
- 状态：待实测。
- 坑：全片速度乱跳、音高变调、光流把画面拉糊。

### A-16｜动态文字追踪转场（Kinetic Typography）
- 适用：标题卡、关键词强调、片头/片尾、口播花字。
- 通道：Text Layer + Text Animator + Range Selector；3D 文字可配 Camera。
- 做法：Text Animator 选 Opacity/Position/Scale/Tracking 等属性，先设终点值；Range Selector 的 Start/End/Offset 打关键帧让效果逐字扫过（Units 改 Index 更精确，Shape 用 Ramp Up 更柔）；可按词/行拆层；结尾用 Tracking 拉远去接下一镜头；配 click/pop 音效。
- 参数起点：逐字入场 6-12 帧；字符间隔 1-2 帧 stagger；文字动画别超过 1.5s；运动模糊开。
- 验收：关键词峰值与语音重音同步；不遮脸/不压字幕；大小层级清楚。
- 状态：待实测。
- 坑：所有属性叠在一起乱飞、字太多逐字时间太长、没有安全区导致裁切。

### A-17｜湍流/液态扭曲转场（Turbulent Displace）
- 适用：迷幻/艺术/音乐/潮流短片。
- 通道：Turbulent Displace / Wave Warp / Displacement Map + 关键帧。
- 做法：在切点附近的 Adjustment Layer 上加 Turbulent Displace；Amount 0→50-150→0、Size 50-150；Offset 随机跳变；可叠一点 Lens Distortion/Pinch；切点藏在变形峰值；之后恢复清晰。
- 参数起点：0.25-0.5 秒；Amount 峰值 60-150；不要全场开。
- 验收：画面扭曲后能干净复原，不出现边缘撕裂。
- 状态：待实测。
- 坑：扭曲太强变成融化、切点恢复太慢、影响字幕/UI。

### A-18｜分屏/版式转场（Split Screen / Layout）
- 适用：对比、对话、多人合拍、Vlog 拼贴。
- 通道：形状/蒙版划分画布 + Position/Scale 关键帧 + 圆角遮罩。
- 做法：创建 2-4 个带圆角的形状/蒙版区域；A/B 分别放进区域；转场时某个区域先放大到全屏（Scale/Position 关键帧）把其他区域挤出去；保持分隔线/间距一致；配轻微弹性和缓动。
- 参数起点：放大 8-12 帧；留 8-20px 间距；圆角 12-24px；不要超过 4 格。
- 验收：版式对齐干净，缩放中不变形；人物不被裁掉眼睛。
- 状态：待实测。
- 坑：格子太多没重点、间距不统一、缩放时画面分辨率不足。

### A-19｜径向模糊冲击（Radial Blur Punch）
- 适用：动作冲击、卡点、预告片高潮。
- 通道：Adjustment Layer + Radial Blur（Type: Zoom）+ 关键帧。
- 做法：在切点/重拍前 1-2 帧把 Amount 从 0 拉到 30-60，切点后 2-4 帧回 0；可叠少量曝光脉冲和镜头抖动；方向可选中心向外或向内。
- 参数起点：总长 4-8 帧；Amount 20-60；不要超过 100。
- 验收：冲击点集中在切点一帧，前后画面清晰。
- 状态：待实测。
- 坑：全片频繁用导致视觉疲劳、中心点不在主体上。

### A-20｜无缝循环 / 无限拉镜（Seamless Loop / Infinite Zoom）
- 适用：片头/片尾循环、动态壁纸、转场素材、回忆嵌套。
- 通道：Pre-compose + Scale 关键帧 + loopOut 表达式；或 Pre-compose 递归。
- 做法：做一个可首尾衔接的 2-4 秒缩放循环（Scale 100→200 或 200→100，首尾内容匹配）；给 Scale 加 `loopOut("cycle")`；或用 Pre-comp 嵌套自己制造无限拉镜；速度曲线用 Linear 保证循环速度连续。
- 参数起点：循环 2-4 秒；Scale 100→200；边缘用 Motion Tile 镜像防露边。
- 验收：循环点无跳帧/速度突变；长挂机看无闪烁。
- 状态：待实测。
- 坑：首尾画面不衔接、缓动导致循环接缝速度突变、放大糊。

---

## 5. 剪辑技巧篇（决定「高级感」的不是特效）

### 5.1 粗剪只做三件事

- 按顺序把可用素材放上时间线，删掉明显废片。
- 确定整体结构和目标时长。
- 从头看一遍，确认故事讲得通；粗剪阶段不调色、不做花字、不纠结转场。

### 5.2 三种常用结构

- 时间顺序：出发—过程—到达—返程，适合旅行、活动、教程。
- 问题解决：抛问题/痛点—给方法—给结果，适合知识、测评、带货。
- 悬念倒叙：先给结果或最精彩瞬间，再倒回去讲过程，适合短视频抓人。

### 5.3 剪辑点基本功

- 动作剪辑（Cut on Action）：在动作进行到一半时切到下一镜头，让运动带着观众的注意力过切点。
- 视线剪辑（Eye Trace）：人物看哪里，下一镜就给那个方向看到的东西；切点前先确认观众视线落点。
- J-cut：下一场景的声音先进入 0.2-1 秒，画面再跟上，制造预期。
- L-cut：上一场景的声音延续到下一画面，保持思绪/情绪连续。
- 匹配剪辑（Match Cut）：利用形状、颜色、运动、构图相似性把两个镜头缝起来。
- 30° 规则：同一主体相邻镜头的机位角度至少变化 30°，否则像跳帧。
- 180° 规则：对话/动作场景保持轴线稳定，别突然把观众甩到轴线另一侧。
- 跳切（Jump Cut）：口播删停顿可以用，但人物位置跳得厉害时，用放大、贴纸或 B-roll 遮一下。
- 运动衔接：运动镜头接静止镜头时，在运动起幅/落幅处切；动接动时匹配方向与速度。

### 5.4 节奏与音乐

- 节奏是快慢对比，不是全程快剪；信息密集处镜头短，情绪处留长镜头。
- 短视频镜头常见停留 2-4 秒；风景/情绪镜头可到 5-8 秒；口播保留 0.3-0.5 秒气口。
- 卡点：先把音乐放时间线，在重拍处打标记，再把切点对齐标记；不要让画面被音乐「绑架」。
- 转场只放在音乐重拍/语义转折上；普通句间用硬切或 J/L cut。
- 音效设计：whoosh 配甩镜/擦除，click/pop 配文字弹出，riser 配放大/推进前奏，impact/sub drop 配落点；音效音量低于 BGM，别盖人声。

### 5.5 叙事与视觉包装

- 前 3 秒给钩子：先把成品/结果/最强画面放出来，再讲过程。
- 开场留问题（open loop），中段给证据，结尾闭环/回收。
- B-roll 要服务信息：每段空镜都要能回答「它在证明什么」。
- 花字/字幕三级层次：主字幕（稳、可读）→ 关键词（强调色/放大）→ 装饰字（少而精）。
- 同类信息用同一套版式；换版式=换语义，不要每屏一个样。
- 画面方向、色调、运动方向在转场两侧保持连续；要打破连续性时，必须有叙事理由。

### 5.6 常见翻车清单

- 每个切点都加转场，片子像 PPT 动画合集。
- 甩镜方向反了，观众感觉「撞了一下」。
- 转场时间太长，节奏拖沓；或者太短（1-2 帧）看不出意图。
- 闪白/故障滥用，产生视觉疲劳甚至光敏不适风险。
- 运动模糊忘开或开太猛，文字糊、边缘露黑。
- 有口播时还在用带人声的歌，人声打架。
- 只调画面不调声音，切点没有音效/环境音接力，显得干。
- 先精修单镜头后改结构，白干；先骨架后血肉。
- 所有镜头都硬切/都花哨；转场语言不统一。
- 超出素材分辨率硬放大，画面发糊还以为是「电影感」。

---

## 6. AE → DaVinci Resolve / Fusion 对照

- 平滑推近：AE 图层 Scale + 运动模糊 → DaVinci 剪辑页 Transform 关键帧，或 Fusion Transform + MotionBlur。
- 甩镜：AE Position + Directional Blur → Fusion Transform 关键帧 + DirectionalBlur（方向随运动）；本机免费版走 Fusion 合成或预渲染素材。
- 形状/蒙版擦除：AE Shape/Mask Path → Fusion Ellipse/Rectangle/Polygon Mask + Write On/关键帧，或导入带 Alpha 的预渲染素材。
- Luma Matte/渐变擦除：AE Track Matte → Fusion Matte Control / Luma Keyer + 渐变背景。
- 内置擦除/叠化：AE Transition 效果 → DaVinci 剪辑页内置转场（Cross Dissolve / Wipe 类）或 Fusion。
- 闪白/曝光脉冲：AE Exposure/Levels 调整层 → DaVinci 片段级曝光关键帧或 Fusion ColorCorrector。
- Glitch：AE Displacement + RGB Split → Fusion 里用 Transform/通道位移/置换组合，或外部预渲染故障素材叠加。
- 3D 相机推进/翻转：AE Camera + 3D Layer → Fusion Camera 3D + Image Plane/3D 层；本机免费版无外部脚本时走 Fusion 页或 GUI。
- 速度坡道：AE Time Remap → DaVinci 剪辑页变速（Ctrl+R）/速度点，或 Fusion TimeSpeed；光流补帧效果以本机为准。
- 动态文字：AE Text Animator + Range Selector → Fusion Text+ + Write On/关键帧；复杂逐字动效可预渲染带 Alpha 的 PNG 序列/ProRes 4444 再用。
- 匹配剪辑/J-L cut：两套软件都靠时间线剪辑点，不需要特效；优先在 DaVinci 剪辑页完成。

---

## 7. 训练方法与积累闭环

1. 拆参考片：找 3-5 个高质量参考片段（广告/电影/优质 Vlog），逐帧看切点前 6-12 帧，记录「转场类型 + 运动方向 + 时长 + 音效 + 为什么用在这里」。
2. 建 3 秒小样：每个新转场先在 3-5 秒临时时间线做小样，导出或截图验证。
3. 回写库：把结果按 A-xx / E-xx 格式回写，写清「坑」和「Resolve 对照」，失败也记。
4. 做限制练习：只用硬切+J/L cut 剪 1 分钟；只用一种转场剪 15 秒；用 3 种转场剪同一组素材，对比哪个更服务叙事。
5. 上正片：每次成片主动转场不超过 1-2 种，其余交给剪辑点和声音。

---

## 8. 参考来源（2026-12-25 检索，网络资料交叉验证）

- DEmotion: After Effects Transitions: 12 Smooth Effects & Tutorials — https://trydemotion.com/blog/after-effects-transition-effects
- OlafMotion: Smooth Transitions in After Effects: 20 Techniques — https://olafmotion.com/tutorials/how-to-create-smooth-transitions-in-after-effects-step-by-step-guide/
- Domer AI: Pro Video Transitions in After Effects Playbook — https://domer.io/blog/after-effects-pro-transitions-playbook
- Domer AI: Professional Video Transitions Editing Guide — https://domer.io/es/blog/professional-video-transitions-editing-guide
- Orelon: How to Make Seamless Video Transitions in Any Editor — https://orelon.ai/blog/how-to-make-video-transitions
- Adobe Help: Transition effects in After Effects — https://helpx.adobe.com/au/after-effects/desktop/apply-effects-and-animation-presets/list-of-effects/transition-effects.html
- Adobe Help: Effects and animation presets overview — https://helpx.adobe.com/ee/after-effects/using/effects-animation-presets-overview.html
- Adobe Help: Assorted animation tools (Motion Blur / Shutter Angle) — https://helpx.adobe.com/cn/after-effects/using/assorted-animation-tools.html
- Adobe Help: Speed / Graph Editor — https://helpx.adobe.com/cn/after-effects/using/speed.html
- Adobe Help: Expression language reference — https://helpx.adobe.com/cn/after-effects/using/expression-language-reference.html
- Adobe Help: Expression examples — https://helpx.adobe.com/cn/after-effects/desktop/work-with-expressions/expression-examples/expression-examples.html
- Adobe Help: Animating text in After Effects — https://helpx.adobe.com/after-effects/desktop/animating-text/text-animation/animating-text.html
- DEmotion: Kinetic Typography in After Effects — https://trydemotion.com/blog/kinetic-typography-4
- Bilibili 专栏：剪辑教程（粗剪/结构/剪辑点/节奏） — https://www.bilibili.com/opus/1280837377436155942
- After Effects Cloud: Seamless Whip-Pan Transitions — https://aftereffectscloud.com/2026/08/11/how-to-create-seamless-whip-pan-transitions-in-adobe-after-effects-match-fast-camera-movement-motion-blur-and-speed-between-shots/
- GitHub aftereffects-mcp ae-transitions 参考 — https://raw.githubusercontent.com/solomondivyananth/aftereffects-mcp/main/skills/ae-transitions/SKILL.md
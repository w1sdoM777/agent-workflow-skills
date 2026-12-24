#!/usr/bin/env python3
"""把 plan.json 转成「控制台 Lua 命令」——免费版 DaVinci Resolve 21.1+ 的可用脚本通道。

背景（2026-12 实测）：
    Resolve 21.1 起，外部 Python 脚本（scriptapp）与脚本菜单/控制台里的 Python 只给 Studio 版。
    免费版可用的脚本通道是：Resolve 内置「工作区 > 控制台」(F6) 里的 Lua 提示符，
    它注入了活的 resolve / fusion / bmd 对象，能调用全部 scripting API。
    但沙箱没有 io / os.execute / require，也不能写文件，输出只能 print 到控制台。

用法:
    python plan_to_lua_console.py --plan plan.json                 # 把命令打印到终端
    python plan_to_lua_console.py --plan plan.json --out cmds.lua  # 写成文件（逐行贴进控制台）
    python plan_to_lua_console.py --plan plan.json --render        # 即使 plan.render_now=false 也输出渲染步骤
    python plan_to_lua_console.py --plan plan.json --no-render     # 只搭时间线不渲染

用法（在 Resolve 里）:
    1) 打开 工作区 > 控制台（F6，中文界面；英文是 Workspace > Console）。
    2) 打开 --out 生成的 cmds.lua：跳过以 -- 开头的注释行，把其余每一行依次粘贴、回车。
       每行末尾都带 print(...)，执行后在控制台回显，例如：
         PROJECT dv_skill_probe_2026-12-24 / IMPORTED 3 / CLIP shotA.png -> shotA.png /
         TIMELINE probe_tl_01 / ADD 1 dur=125 / MARK true / JOB <uuid> / START true
    3) 长命令（比如一次导入很多素材的 ImportMedia）会让控制台卡几十秒，别重复粘贴；
       若 Console 看起来没反应，重启 Resolve 清空队列，再继续。

plan.json 字段与 resolve_build_from_plan.py 完全一致（见 ../assets/plan.example.json）。
实测注意（2026-12-24，Resolve 21.2.2.9 免费版）：
    - 静帧(png/jpg...)追加后忽略 endFrame，时长=默认静帧时长(125 帧=5s@25fps)，需再调 item:SetEnd(start+帧数)。
    - 同目录连续数字命名 shot01.png / shot02.png 会被 ImportMedia 合并成一条图片序列「shot[01-02].png」；
      分开的静帧请用非连续数字命名（shotA.png / shotB.png）。
    - 时间线默认从 01:00:00:00 开始（25fps 时 GetStartFrame()=90000）；marker 的 frame 要加 GetStartFrame()。
    - 视频/音频片段的 start/end 单位为“素材自身帧”(endFrame 含尾帧)，本次未用真实视频素材实测，首次用短片段验证。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from resolve_build_from_plan import _scan_media, normalize_plan, parse_timecode  # noqa: E402

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr", ".bmp", ".webp"}
AUDIO_EXTS = {".wav", ".mp3", ".aac", ".m4a", ".flac", ".aif", ".aiff", ".ogg"}


def lua_str(text: str) -> str:
    s = str(text).replace("\\", "/")
    return '"' + s.replace('"', '\\"').replace("\n", " ") + '"'


def lua_val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    return lua_str(v)


def build_commands(plan: dict, force_render=None):
    """返回 (lines, warnings)。lines 里注释行以 '-- ' 开头，其余是可粘贴的控制台命令。"""
    warnings = []
    spec, clips, errors, warns = normalize_plan(plan)
    warnings.extend(warns)
    if errors:
        raise ValueError("plan 校验失败：" + "；".join(errors))

    fps = spec["fps"]
    files, names = _scan_media(plan)

    # 1) 把每个 clip 的 media 解析成实际文件路径
    resolved = []
    missing = []
    for c in clips:
        media = c["media"]
        p = Path(media)
        if not p.is_absolute():
            cand = names.get(media.lower()) or names.get(Path(media).stem.lower())
            p = cand if cand else None
        if p is None or not Path(p).exists():
            missing.append(media)
        else:
            resolved.append((c, Path(p)))
    if missing:
        raise ValueError("找不到素材文件：" + ", ".join(sorted(set(missing))) + "（检查 media_dir / media）")

    import_order = []
    for _c, p in resolved:
        if p not in import_order:
            import_order.append(p)

    lines = []
    add = lines.append

    add(f"-- plan_to_lua_console.py 生成 | 工程 {spec['project_name']} | 时间线 {spec['timeline_name']} | "
        f"{spec['width']}x{spec['height']}@{fps}fps | {len(resolved)} 个片段 | {len(import_order)} 个素材")
    add("-- 用法：Resolve 里按 F6 开控制台，跳过 -- 注释行，逐行粘贴执行。")

    # 2) 工程
    add("-- [1] 取得/新建/载入工程")
    add('PM=resolve:GetProjectManager() P=PM:GetCurrentProject() print("PROJECT "..tostring(P and P:GetName()))')
    pname = lua_str(spec["project_name"])
    add(f'local has=false for _,n in ipairs(PM:GetProjectListInCurrentFolder() or {{}}) do if n=={pname} then has=true end end '
        f'if P==nil or P:GetName()~={pname} then if has then P=PM:LoadProject({pname}) else P=PM:CreateProject({pname}) end end '
        f'print("PROJECT "..tostring(P and P:GetName()))')
    add('MP=P:GetMediaPool() print("MEDIAPOOL "..tostring(MP~=nil))')

    # 3) 工程设置
    add("-- [2] 工程参数：帧率 + 分辨率")
    add(f'print("SETTINGS "..tostring(P:SetSetting("timelineFrameRate","{fps}")).." "..'
        f'tostring(P:SetSetting("timelineResolutionWidth","{spec["width"]}")).." "..'
        f'tostring(P:SetSetting("timelineResolutionHeight","{spec["height"]}")))')

    # 4) 导入素材
    add("-- [3] 导入素材（可能会卡几十秒，等它回 IMPORTED 再继续）")
    arr = ", ".join(lua_str(str(p)) for p in import_order)
    add(f'ITEMS=MP:ImportMedia({{{arr}}}) print("IMPORTED "..tostring(ITEMS and #ITEMS))')

    # 5) 在媒体池里按文件名/路径找到每条素材
    add("-- [4] 在媒体池里锁定素材对象 M1..Mn（按文件名或 File Path 匹配）")
    for i, p in enumerate(import_order, 1):
        add(f'M{i}=nil for _,C in ipairs(MP:GetRootFolder():GetClipList()) do local n=C:GetName() '
            f'if n=={lua_str(p.name)} or C:GetClipProperty("File Path")=={lua_str(str(p))} then M{i}=C end end '
            f'print("CLIP {p.name} -> "..tostring(M{i} and M{i}:GetName()))')

    # 6) 建空时间线
    add("-- [5] 新建空时间线")
    add(f'TL=MP:CreateEmptyTimeline({lua_str(spec["timeline_name"])}) '
        f'print("TIMELINE "..tostring(TL and TL:GetName()))')

    # 7) 逐条追加片段
    add("-- [6] 按顺序追加片段（trackIndex 从 1 起；mediaType 1=视频 2=音频）")
    idx_of = {p: i for i, p in enumerate(import_order, 1)}
    for k, (c, p) in enumerate(resolved, 1):
        mi = idx_of[p]
        ext = p.suffix.lower()
        start = c["start"] if c["start"] is not None else 0
        end = c["end"]
        if ext in IMAGE_EXTS:
            dur = (end - start) if end is not None else None
            if end is None:
                warnings.append(f"clips[{k}] 静帧未写 end，使用 Resolve 默认静帧时长（实测 25fps 下 125 帧=5s）")
            cmd = (f'R=MP:AppendToTimeline({{{{mediaPoolItem=M{mi}, trackIndex={c["track"]}, mediaType=1}}}}) '
                   f'if R and R[1] then ')
            if dur:
                cmd += f'R[1]:SetEnd(R[1]:GetStart()+{dur}) '
            cmd += f'end print("ADD {k} "..tostring(R and #R).." dur="..tostring(R and R[1] and R[1]:GetDuration()))'
            add(cmd)
        elif ext in AUDIO_EXTS:
            at = c["audio_track"] if c["audio_track"] is not None else c["track"]
            fields = [f"mediaPoolItem=M{mi}", f"trackIndex={at}", "mediaType=2"]
            if end is not None:
                fields += [f"startFrame={start}", f"endFrame={max(start, end - 1)}"]
            add(f'R=MP:AppendToTimeline({{{{{ ", ".join(fields) }}}}) '
                f'print("ADD {k} audio "..tostring(R and #R).." dur="..tostring(R and R[1] and R[1]:GetDuration()))')
        else:
            fields = [f"mediaPoolItem=M{mi}", f"trackIndex={c['track']}", "mediaType=1"]
            if end is not None:
                fields += [f"startFrame={start}", f"endFrame={max(start, end - 1)}"]
            elif start:
                fields += [f"startFrame={start}"]
            add(f'R=MP:AppendToTimeline({{{{{ ", ".join(fields) }}}}) '
                f'print("ADD {k} video "..tostring(R and #R).." dur="..tostring(R and R[1] and R[1]:GetDuration()))')
            if c["audio_track"] is not None:
                afields = [f"mediaPoolItem=M{mi}", f"trackIndex={c['audio_track']}", "mediaType=2"]
                if end is not None:
                    afields += [f"startFrame={start}", f"endFrame={max(start, end - 1)}"]
                add(f'R=MP:AppendToTimeline({{{{{ ", ".join(afields) }}}}) '
                    f'print("ADD {k} audio "..tostring(R and #R).." dur="..tostring(R and R[1] and R[1]:GetDuration()))')

    add('print("TLRANGE "..tostring(TL:GetStartFrame())..".."..tostring(TL:GetEndFrame()).." dur="..tostring(TL:GetEndFrame()-TL:GetStartFrame()))')

    # 8) 标记
    markers = plan.get("markers") or []
    if markers:
        add("-- [7] 标记（frame 相对时间线起点；常用配色 Blue/Cyan/Green/Yellow/Red/Pink/Purple）")
        for m in markers:
            frame = int(m.get("frame", 0) or 0)
            name = lua_str(m.get("name", "") or "")
            note = lua_str(m.get("note", "") or "")
            duration = int(m.get("duration", 1) or 1)
            color = lua_str(m.get("color", "Blue") or "Blue")
            add(f'print("MARK {frame} "..tostring(TL:AddMarker(TL:GetStartFrame()+{frame},{color},{name},{note},{duration},"")))')

    # 9) 渲染
    render = plan.get("render") or {}
    do_render = bool(render) and bool(plan.get("render_now"))
    if force_render is True:
        do_render = True
    if force_render is False:
        do_render = False
    if do_render and render:
        fmt = render.get("format", "mp4")
        codec = render.get("codec", "H264")
        target = render.get("target_dir") or str(Path("renders").resolve())
        name = render.get("custom_name") or f"{spec['project_name']}_v1"
        rw = int(render.get("width", spec["width"]))
        rh = int(render.get("height", spec["height"]))
        rfps = int(render.get("fps", fps))
        add("-- [8] 渲染：设格式/编码 → 单片段模式 → 渲染设置 → 加入队列 → 开始渲染（StartRendering 非阻塞，立即返回）")
        add(f'print("FMT "..tostring(P:SetCurrentRenderFormatAndCodec({lua_str(fmt)},{lua_str(codec)})))')
        add('print("MODE "..tostring(P:SetCurrentRenderMode(1)))')
        settings = {
            "TargetDir": str(target).replace("\\", "/"),
            "CustomName": name,
            "ExportVideo": True,
            "ExportAudio": True,
            "SelectAllFrames": True,
            "FormatWidth": rw,
            "FormatHeight": rh,
            "FrameRate": rfps,
        }
        if render.get("quality") is not None:
            settings["VideoQuality"] = render["quality"]
        if render.get("encoding_profile"):
            settings["EncodingProfile"] = render["encoding_profile"]
        kv = ", ".join(f"{k}={lua_val(v)}" for k, v in settings.items())
        add(f'print("RS "..tostring(P:SetRenderSettings({{{kv}}})))')
        add('JOB=P:AddRenderJob() print("JOB "..tostring(JOB))')
        add('print("START "..tostring(P:StartRendering({JOB})))')
        add('-- 稍后查进度/结果：print(P:GetRenderJobStatus(JOB).JobStatus, P:GetRenderJobStatus(JOB).CompletionPercentage, P:GetRenderJobStatus(JOB).Error)')
    else:
        add("-- [8] 未渲染（render_now=false 且未加 --render）；需要时手动在“交付”页点渲染，或重跑加 --render")

    return lines, warnings


def main(argv=None):
    ap = argparse.ArgumentParser(description="plan.json -> Resolve 控制台 Lua 命令（免费版可用）")
    ap.add_argument("--plan", required=True, help="plan.json 路径")
    ap.add_argument("--out", help="输出文件路径（.lua / .txt）")
    ap.add_argument("--render", action="store_true", help="强制输出渲染步骤")
    ap.add_argument("--no-render", action="store_true", help="强制不输出渲染步骤")
    args = ap.parse_args(argv)

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    force = True if args.render else (False if args.no_render else None)
    lines, warnings = build_commands(plan, force_render=force)
    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"已写出 {args.out}（{sum(1 for l in lines if l and not l.startswith('--'))} 条控制台命令）")
    else:
        print(text)
    for w in warnings:
        print(f"[warn] {w}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""按 plan.json 在 DaVinci Resolve 里建工程、导素材、搭时间线、打标记，可选渲染。

用法:
    python resolve_build_from_plan.py --plan plan.json --dry-run
    python resolve_build_from_plan.py --plan plan.json
    python resolve_build_from_plan.py --plan plan.json --render

plan.json 字段（完整样例见 ../assets/plan.example.json）:
    project_name   必填，工程名
    timeline_name  必填，时间线名（已存在同名时间线会报错，不覆盖）
    timeline       {"width": 1920, "height": 1080, "fps": 25}
    media_dir      可选，递归导入该目录下的媒体文件
    media          可选，额外要导入的文件绝对路径列表
    clips          必填，按顺序拼接。每项:
                   {"media": 文件名, "start": "HH:MM:SS.FF" 或帧数或秒数, "end": 同左,
                    "track": 1 (视频轨，默认 1),
                    "audio_track": 1 (可选，同时把原声拼到该音频轨),
                    "speed": 1.0 (可选)}
                   start/end 是素材内的时间；省略 start 用 0，省略 end 用整段素材。
    markers        可选，[{"frame": 0, "name": "", "note": "", "duration": 25, "color": "Blue"}]
                   frame 相对时间线起点（0 = 第一帧）。
    render         可选，渲染参数: target_dir / custom_name / width / height / fps / format / codec / quality
    render_now     可选，true 则建完直接渲染（等价于 --render）

时间写法:
    "HH:MM:SS.FF" 或 "HH:MM:SS:FF"（FF 为帧）| 整数（帧）| 数字字符串或浮点（秒）

说明:
    --dry-run 只依赖标准库，不需要安装 Resolve；实跑需要 Resolve 已启动并开启外部脚本。
    本脚本只追加、不删除：同名工程会载入，同名时间线直接报错。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

MEDIA_EXTS = {
    ".mp4", ".mov", ".mxf", ".mkv", ".avi", ".webm", ".m4v",
    ".wav", ".mp3", ".aac", ".m4a", ".flac",
    ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr", ".bmp", ".webp",
    ".braw", ".dng", ".r3d",
}


def parse_timecode(value, fps):
    """时间码 / 秒 / 帧 -> 帧（int）；None 或空串返回 None。"""
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError("时间值不能是布尔")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(round(value * fps))
    s = str(value).strip()
    if not s:
        return None
    if ":" in s:
        parts = s.replace(".", ":").split(":")
        if len(parts) == 3:
            h, m, sec = (int(p) for p in parts)
            ff = 0
        elif len(parts) == 4:
            h, m, sec, ff = (int(p) for p in parts)
        else:
            raise ValueError(f"无法解析时间码: {value!r}")
        return (h * 3600 + m * 60 + sec) * fps + ff
    return int(round(float(s) * fps))


def normalize_plan(plan):
    """返回 (spec, clips, errors, warnings)。"""
    errors, warnings = [], []
    if not isinstance(plan, dict):
        return None, [], ["plan 必须是 JSON 对象"], []

    project_name = str(plan.get("project_name") or "").strip()
    timeline_name = str(plan.get("timeline_name") or "").strip()
    if not project_name:
        errors.append("缺少 project_name")
    if not timeline_name:
        errors.append("缺少 timeline_name")

    tls = plan.get("timeline") or {}
    try:
        width = int(tls.get("width", 1920))
        height = int(tls.get("height", 1080))
        fps = int(tls.get("fps", 25))
    except (TypeError, ValueError):
        errors.append("timeline.width / height / fps 必须是整数")
        width, height, fps = 1920, 1080, 25
    if width <= 0 or height <= 0 or fps <= 0:
        errors.append("timeline 的 width / height / fps 必须大于 0")

    raw_clips = plan.get("clips") or []
    if not isinstance(raw_clips, list) or not raw_clips:
        errors.append("clips 不能为空")
        raw_clips = []

    clips = []
    for i, c in enumerate(raw_clips, 1):
        if not isinstance(c, dict):
            errors.append(f"clips[{i}] 不是对象")
            continue
        media = str(c.get("media") or "").strip()
        if not media:
            errors.append(f"clips[{i}] 缺少 media")
            continue
        try:
            start = parse_timecode(c.get("start"), fps)
            end = parse_timecode(c.get("end"), fps)
        except Exception as exc:
            errors.append(f"clips[{i}] 时间无法解析: {exc}")
            continue
        if start is None:
            start = 0
        if start < 0:
            errors.append(f"clips[{i}] start 不能为负")
        if end is None:
            warnings.append(f"clips[{i}] 未写 end，实跑时用整段素材")
        elif end <= start:
            errors.append(f"clips[{i}] end 必须大于 start")

        try:
            track = int(c.get("track", 1) or 1)
        except (TypeError, ValueError):
            errors.append(f"clips[{i}] track 必须是整数")
            track = 1

        audio_track = c.get("audio_track")
        if audio_track is not None:
            try:
                audio_track = int(audio_track)
            except (TypeError, ValueError):
                errors.append(f"clips[{i}] audio_track 必须是整数")
                audio_track = None

        speed = c.get("speed")
        if speed is not None:
            try:
                speed = float(speed)
                if speed <= 0:
                    raise ValueError
            except (TypeError, ValueError):
                errors.append(f"clips[{i}] speed 必须是正数")
                speed = None

        clips.append({
            "index": i,
            "media": media,
            "start": start,
            "end": end,
            "track": track,
            "audio_track": audio_track,
            "speed": speed,
        })

    spec = {
        "project_name": project_name,
        "timeline_name": timeline_name,
        "width": width,
        "height": height,
        "fps": fps,
    }
    return spec, clips, errors, warnings


def _scan_media(plan):
    """递归列出 plan 指定的素材文件，并建立 文件名/去扩展名 -> 路径 的索引。"""
    files = []
    seen = set()

    def add(p: Path):
        key = str(p).lower()
        if key not in seen:
            seen.add(key)
            files.append(p)

    for p in plan.get("media") or []:
        add(Path(p))
    media_dir = plan.get("media_dir")
    if media_dir:
        root = Path(media_dir)
        if root.is_dir():
            for dirpath, _dirnames, filenames in os.walk(root):
                for fn in filenames:
                    if Path(fn).suffix.lower() in MEDIA_EXTS:
                        add(Path(dirpath) / fn)

    names = {}
    for p in files:
        names.setdefault(p.name.lower(), p)
        names.setdefault(p.stem.lower(), p)
    return files, names


def dry_run(plan, spec, clips):
    fps = spec["fps"]
    files, names = _scan_media(plan)
    print(f"[dry-run] 工程: {spec['project_name']} | 时间线: {spec['timeline_name']} | {spec['width']}x{spec['height']}@{fps}fps")
    media_dir = plan.get("media_dir")
    if media_dir and not Path(media_dir).is_dir():
        print(f"[warn] media_dir 不存在: {media_dir}")
    if not names:
        print("[warn] 没扫描到计划素材（media_dir / media 为空或不存在），无法校验 clips 里的 media 是否存在")
    print(f"[dry-run] 待导入素材: {len(files)} 个")
    for f in files[:20]:
        print(f"    - {f}")
    if len(files) > 20:
        print(f"    ... 其余 {len(files) - 20} 个")

    expected = 0
    unknown = 0
    print(f"[dry-run] 时间线片段 {len(clips)} 个（按顺序追加）:")
    for c in clips:
        if c["end"] is not None:
            dur = c["end"] - c["start"]
            expected += dur
            dur_text = f"{dur} 帧 ({dur / fps:.2f}s)"
        else:
            unknown += 1
            dur_text = "整段素材"
        extra = []
        if c["audio_track"] is not None:
            extra.append(f"audio->A{c['audio_track']}")
        if c["speed"]:
            extra.append(f"speed={c['speed']}")
        end_text = str(c["end"]) if c["end"] is not None else "?"
        print(f"    N{c['index']:02d} {c['media']} | 源帧 {c['start']}–{end_text} | {dur_text} | V{c['track']} {' '.join(extra)}".rstrip())
        if names and c["media"].lower() not in names and Path(c["media"]).stem.lower() not in names:
            print(f"         [warn] 计划素材里没找到 {c['media']}，实跑会失败")
    if unknown:
        print(f"[dry-run] 预计总时长: {expected} 帧 + {unknown} 段整素材（约数）")
    else:
        print(f"[dry-run] 预计总时长: {expected} 帧 ≈ {expected / fps:.2f}s（边界口径以实跑回读为准）")

    markers = plan.get("markers") or []
    if markers:
        names_text = "; ".join(f"{m.get('name', '')}@{m.get('frame', 0)}" for m in markers if isinstance(m, dict))
        print(f"[dry-run] 标记 {len(markers)} 个: {names_text}")
    if plan.get("render_now"):
        print("[dry-run] render_now=true：实跑完成后会自动渲染")
    print("[dry-run] 计划校验通过。去掉 --dry-run 即连接 Resolve 实跑。")
    return 0


def _index_items(items):
    by_key = {}
    for it in items or []:
        keys = set()
        name = ""
        try:
            name = (it.GetName() or "").strip()
        except Exception:
            pass
        if name:
            keys.add(name.lower())
            keys.add(Path(name).stem.lower())
        try:
            fp = it.GetClipProperty("File Path")
        except Exception:
            fp = None
        if fp:
            keys.add(Path(fp).name.lower())
            keys.add(Path(fp).stem.lower())
        for k in keys:
            if k:
                by_key.setdefault(k, it)
    return by_key


def _lookup(index, media):
    key = media.strip().lower()
    if key in index:
        return index[key]
    return index.get(Path(media).stem.lower())


def do_render(project, plan, spec):
    r = plan.get("render") or {}
    target_dir = r.get("target_dir")
    if not target_dir:
        raise RuntimeError("渲染需要 render.target_dir")
    os.makedirs(target_dir, exist_ok=True)

    mapping = {
        "TargetDir": target_dir,
        "CustomName": r.get("custom_name") or spec["timeline_name"],
        "SelectAllFrames": True,
        "ExportVideo": True,
        "ExportAudio": True,
        "FormatWidth": int(r.get("width", spec["width"])),
        "FormatHeight": int(r.get("height", spec["height"])),
        "FrameRate": int(r.get("fps", spec["fps"])),
        "Format": r.get("format", "mp4"),
        "Codec": r.get("codec", "H264"),
    }
    if r.get("quality") is not None:
        mapping["VideoQuality"] = int(r["quality"])

    try:
        current = project.GetRenderSettings() or {}
    except Exception:
        current = {}

    if isinstance(current, dict) and current:
        lower_map = {k.lower(): k for k in current.keys()}
        settings = dict(current)
        for k, v in mapping.items():
            real = lower_map.get(k.lower())
            if real is not None:
                settings[real] = v
            else:
                print(f"[warn] 本机渲染设置里没有键 {k}，已跳过；可去 Deliver 页面手动确认")
    else:
        settings = mapping

    print(f"[i] SetRenderSettings -> {project.SetRenderSettings(settings)!r}")
    job_id = project.AddRenderJob()
    if not job_id:
        raise RuntimeError("AddRenderJob 返回空")
    print(f"[ok] 渲染任务: {job_id}")

    project.StartRendering()
    deadline = time.time() + 7200
    while time.time() < deadline:
        try:
            if not project.IsRenderingInProgress():
                break
        except Exception:
            break
        time.sleep(2)

    status = project.GetRenderJobStatus(job_id)
    print(f"[i] 渲染状态: {status}")
    job_status = ""
    if isinstance(status, dict):
        job_status = str(status.get("JobStatus", ""))
    if job_status.lower() != "complete":
        raise RuntimeError(f"渲染未完成: {job_status or status}")


def real_run(plan, spec, clips, args):
    from resolve_connect import get_resolve

    resolve = get_resolve()
    pm = resolve.GetProjectManager()
    if not pm:
        raise RuntimeError("GetProjectManager 返回空")

    project_name = spec["project_name"]
    timeline_name = spec["timeline_name"]
    fps = spec["fps"]

    existing = []
    try:
        existing = pm.GetProjectListInCurrentFolder() or []
    except Exception:
        pass
    if project_name in existing:
        project = pm.LoadProject(project_name)
        if not project:
            raise RuntimeError(f"载入工程失败: {project_name}")
        print(f"[ok] 载入已有工程: {project_name}")
    else:
        project = pm.CreateProject(project_name)
        if not project:
            raise RuntimeError(f"创建工程失败: {project_name}")
        print(f"[ok] 新建工程: {project_name}")

    existing_tls = []
    try:
        for i in range(1, int(project.GetTimelineCount() or 0) + 1):
            t = project.GetTimelineByIndex(i)
            if t:
                existing_tls.append(t.GetName())
    except Exception:
        pass
    if timeline_name in existing_tls:
        raise RuntimeError(f"工程里已有同名时间线 {timeline_name!r}；请换 timeline_name，脚本不会覆盖已有时间线")

    files, _names = _scan_media(plan)
    mp = project.GetMediaPool()
    root = mp.GetRootFolder()
    index = _index_items(root.GetClipList() or [])

    to_import = []
    for f in files:
        if f.name.lower() in index or f.stem.lower() in index:
            continue
        if f.exists():
            to_import.append(str(f))
        else:
            print(f"[warn] 文件不存在，跳过: {f}")
    if to_import:
        imported = mp.ImportMedia(to_import) or []
        print(f"[ok] 导入素材 {len(imported)} 个（候选 {len(to_import)} 个）")
        index = _index_items(root.GetClipList() or [])
    else:
        print(f"[i] 无需新导入素材（媒体池已有 {len(index)} 个名称索引）")

    tl = mp.CreateEmptyTimeline(timeline_name)
    if not tl:
        raise RuntimeError("CreateEmptyTimeline 失败")
    project.SetCurrentTimeline(tl)
    print(f"[ok] 时间线: {timeline_name}")

    for key, val in (
        ("useCustomSettings", "1"),
        ("timelineResolutionWidth", str(spec["width"])),
        ("timelineResolutionHeight", str(spec["height"])),
        ("timelineFrameRate", str(fps)),
    ):
        try:
            tl.SetSetting(key, val)
        except Exception as exc:
            print(f"[warn] SetSetting({key}) 失败: {exc}")
    for key in ("timelineResolutionWidth", "timelineResolutionHeight", "timelineFrameRate"):
        try:
            print(f"    {key} = {tl.GetSetting(key)}")
        except Exception:
            pass

    tl_start = 0
    try:
        tl_start = int(tl.GetStartFrame() or 0)
    except Exception:
        pass

    total_expected = 0
    for c in clips:
        item = _lookup(index, c["media"])
        if not item:
            raise RuntimeError(f"素材未找到: {c['media']}（可用名称示例: {sorted(index)[:8]}）")
        if c["end"] is None:
            dur = item.GetDuration()
            if not dur:
                raise RuntimeError(f"读不到素材时长: {c['media']}")
            end_frame = c["start"] + int(dur)
        else:
            end_frame = c["end"]

        info = {
            "mediaPoolItem": item,
            "startFrame": int(c["start"]),
            "endFrame": int(end_frame),
            "trackIndex": int(c["track"]),
            "mediaType": 1,
        }
        res = mp.AppendToTimeline([info])
        if not res:
            raise RuntimeError(f"AppendToTimeline 失败: N{c['index']} {c['media']}")
        vitem = res[0]
        try:
            dur_actual = int(vitem.GetDuration() or 0)
        except Exception:
            dur_actual = end_frame - c["start"]

        if c["audio_track"] is not None:
            ainfo = dict(info)
            ainfo["mediaType"] = 2
            ainfo["trackIndex"] = int(c["audio_track"])
            try:
                ares = mp.AppendToTimeline([ainfo])
                if not ares:
                    print(f"[warn] 音频拼接失败: N{c['index']} {c['media']}")
            except Exception as exc:
                print(f"[warn] 音频拼接异常: N{c['index']} {c['media']} -> {exc}")

        if c["speed"]:
            try:
                vitem.SetProperty("Speed", float(c["speed"]))
                print(f"    N{c['index']:02d} speed -> {vitem.GetProperty('Speed')}")
                dur_actual = int(vitem.GetDuration() or dur_actual)
            except Exception as exc:
                print(f"[warn] 设置 Speed 失败: N{c['index']} -> {exc}")

        total_expected += dur_actual
        audio_text = f" A{c['audio_track']}" if c["audio_track"] is not None else ""
        print(f"[ok] N{c['index']:02d} {c['media']} 源 {c['start']}–{end_frame} | 实际 {dur_actual} 帧 | V{c['track']}{audio_text}")

    for m in plan.get("markers") or []:
        if not isinstance(m, dict):
            continue
        try:
            frame = tl_start + int(m.get("frame", 0))
            ok = tl.AddMarker(frame, str(m.get("color", "Blue")), str(m.get("name", "")), str(m.get("note", "")), int(m.get("duration", 0) or 0), "")
            print(f"[ok] marker @ {frame} {m.get('name', '')}: {ok}")
        except Exception as exc:
            print(f"[warn] AddMarker 失败: {exc}")

    try:
        items = tl.GetItemListInTrack("video", 1) or []
        print(f"[i] 视频轨 1 共 {len(items)} 个片段")
        for it in items:
            print(f"    - {it.GetName()} | {it.GetStart()}–{it.GetEnd()} | {it.GetDuration()} 帧")
        start = int(tl.GetStartFrame())
        end = int(tl.GetEndFrame())
        actual_total = end - start
        print(f"[i] 时间线帧范围 {start}–{end}（{actual_total} 帧 ≈ {actual_total / fps:.2f}s）")
        if abs(actual_total - total_expected) > max(2, len(clips)):
            print(f"[warn] 时间线时长与逐段回读合计差 {actual_total - total_expected} 帧；检查末段边界或空轨")
    except Exception as exc:
        print(f"[warn] 校验读取失败: {exc}")

    try:
        pm.SaveProject()
        print("[ok] 工程已保存")
    except Exception as exc:
        print(f"[warn] SaveProject 失败: {exc}")

    if args.render or plan.get("render_now"):
        do_render(project, plan, spec)

    return tl


def main(argv=None):
    parser = argparse.ArgumentParser(description="按 plan.json 在 DaVinci Resolve 里建工程/时间线（可选渲染）")
    parser.add_argument("--plan", required=True, help="plan.json 路径")
    parser.add_argument("--dry-run", action="store_true", help="只校验并打印计划，不连接 Resolve")
    parser.add_argument("--render", action="store_true", help="建完后立即渲染")
    args = parser.parse_args(argv)

    plan_path = Path(args.plan)
    if not plan_path.exists():
        print(f"[ERROR] plan 不存在: {plan_path}")
        return 2
    try:
        with plan_path.open("r", encoding="utf-8") as fh:
            plan = json.load(fh)
    except Exception as exc:
        print(f"[ERROR] plan 读取失败: {exc}")
        return 2

    spec, clips, errors, warnings = normalize_plan(plan)
    for w in warnings:
        print(f"[warn] {w}")
    if errors:
        for e in errors:
            print(f"[ERROR] {e}")
        return 2

    if args.dry_run:
        return dry_run(plan, spec, clips)

    try:
        real_run(plan, spec, clips, args)
    except Exception as exc:
        print(f"[ERROR] {exc}")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())

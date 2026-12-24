#!/usr/bin/env python3
"""连接 DaVinci Resolve 的引导模块 + 状态摘要命令行（仅 Studio 版可用外部脚本）。

⚠ 2026-12 实测：DaVinci Resolve 21.1 起，“外部 Python 脚本（scriptapp）”
   只提供给 Studio 版。免费版里本脚本的 get_resolve() 会返回失败；免费版请改用
   scripts/plan_to_lua_console.py 生成 Lua 命令，在 Resolve 里按 F6
   打开「工作区 > 控制台」粘贴执行（见 references/resolve-scripting.md）。

作为模块（Studio 版）:
    from resolve_connect import get_resolve
    resolve = get_resolve()

命令行:
    python resolve_connect.py              # 版本、当前工程、时间线摘要
    python resolve_connect.py --inventory  # 附加：当前工程媒体池素材清单
    python resolve_connect.py --json       # JSON 输出
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from resolve_env import _api_dir, _find_app_dir, _lib_path  # type: ignore
except Exception:  # pragma: no cover - 独立运行时兜底
    _api_dir = _find_app_dir = _lib_path = None


def configure_env():
    """按平台补齐 RESOLVE_SCRIPT_API / RESOLVE_SCRIPT_LIB，并把 Modules 加进 sys.path。"""
    api = Path(os.environ.get("RESOLVE_SCRIPT_API") or (_api_dir() if _api_dir else ""))
    app = Path(os.environ.get("RESOLVE_SCRIPT_LIB", "")).parent if os.environ.get("RESOLVE_SCRIPT_LIB") else (
        (_find_app_dir()[0] if _find_app_dir else Path(""))
    )
    lib = Path(os.environ["RESOLVE_SCRIPT_LIB"]) if os.environ.get("RESOLVE_SCRIPT_LIB") else (_lib_path(app) if _lib_path else Path(""))

    if not os.environ.get("RESOLVE_SCRIPT_API") and api and api.is_dir():
        os.environ["RESOLVE_SCRIPT_API"] = str(api)
    if not os.environ.get("RESOLVE_SCRIPT_LIB") and lib and lib.exists():
        os.environ["RESOLVE_SCRIPT_LIB"] = str(lib)

    api_dir = os.environ.get("RESOLVE_SCRIPT_API")
    if api_dir:
        modules = os.path.join(api_dir, "Modules")
        if os.path.isdir(modules) and modules not in sys.path:
            sys.path.insert(0, modules)
    return api_dir, os.environ.get("RESOLVE_SCRIPT_LIB")


def get_resolve():
    """返回 Resolve 对象（仅 Studio 版有效）；失败时抛 RuntimeError 并说明怎么修。"""
    configure_env()
    try:
        import DaVinciResolveScript as dvr
    except ImportError as exc:
        raise RuntimeError(
            "无法导入 DaVinciResolveScript：确认已安装 Resolve 且脚本开发包存在 "
            "(Windows: C:\\ProgramData\\Blackmagic Design\\DaVinci Resolve\\Support\\Developer\\Scripting\\Modules)。"
            f" 原始错误：{exc}"
        ) from exc

    resolve = dvr.scriptapp("Resolve")
    if not resolve:
        raise RuntimeError(
            "连接失败：scriptapp('Resolve') 返回 None。常见原因：\n"
            "  1) Resolve 没启动，或停在项目管理器还没打开工程；\n"
            "  2) Resolve 21.1 及以上的【免费版】不提供外部 Python 脚本（偏好设置里也没有 External scripting 选项）——\n"
            "     免费版请改走控制台 Lua 通道：python scripts/plan_to_lua_console.py --plan plan.json --out cmds.lua，\n"
            "     再在 Resolve 里按 F6 打开「工作区 > 控制台」，逐行粘贴执行（详见 references/console-cookbook.md）；\n"
            "  3) Studio 版：偏好设置 > 系统 > General 把 External scripting using 设为 Local，然后重启 Resolve。"
        )
    return resolve


def _safe(fn, default=None):
    try:
        return fn()
    except Exception:
        return default


def snapshot(resolve) -> dict:
    info = {
        "version": _safe(resolve.GetVersionString),
        "product": _safe(resolve.GetProductName),
        "project": None,
        "timelines": [],
        "current_timeline": None,
    }
    pm = _safe(resolve.GetProjectManager)
    project = _safe(pm.GetCurrentProject) if pm else None
    if not project:
        return info

    info["project"] = _safe(project.GetName)
    count = _safe(project.GetTimelineCount, 0) or 0
    try:
        for i in range(1, int(count) + 1):
            tl = project.GetTimelineByIndex(i)
            if tl:
                info["timelines"].append(tl.GetName())
    except Exception:
        pass

    tl = _safe(project.GetCurrentTimeline)
    if tl:
        try:
            start = tl.GetStartFrame()
            end = tl.GetEndFrame()
            info["current_timeline"] = {
                "name": tl.GetName(),
                "start_frame": start,
                "end_frame": end,
                "duration_frames": (end - start) if (start is not None and end is not None) else None,
                "video_tracks": _safe(lambda: tl.GetTrackCount("video")),
                "audio_tracks": _safe(lambda: tl.GetTrackCount("audio")),
                "subtitle_tracks": _safe(lambda: tl.GetTrackCount("subtitle")),
            }
        except Exception as exc:
            info["current_timeline"] = {"name": _safe(tl.GetName), "error": str(exc)}
    return info


def inventory(resolve) -> list:
    """列出当前工程媒体池根目录下素材的常用属性。"""
    pm = _safe(resolve.GetProjectManager)
    project = _safe(pm.GetCurrentProject) if pm else None
    if not project:
        return []
    root = _safe(lambda: project.GetMediaPool().GetRootFolder())
    if not root:
        return []
    clips = _safe(root.GetClipList) or []
    keys = ("File Path", "Resolution", "FPS", "Duration", "Frames", "Video Codec", "Audio Codec", "Audio Ch", "Audio Channels")
    rows = []
    for item in clips:
        row = {"name": _safe(item.GetName), "duration_frames": _safe(item.GetDuration)}
        for key in keys:
            val = None
            try:
                val = item.GetClipProperty(key)
            except Exception:
                pass
            if val not in (None, ""):
                row[key] = val
        rows.append(row)
    return rows


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in args
    do_inventory = "--inventory" in args

    try:
        resolve = get_resolve()
    except RuntimeError as exc:
        if as_json:
            print(json.dumps({"error": str(exc)}, ensure_ascii=False, indent=2))
        else:
            print(f"[ERROR] {exc}")
        return 1

    info = snapshot(resolve)
    if do_inventory:
        info["media_pool"] = inventory(resolve)

    if as_json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0

    print(f"Resolve: {info['version']} ({info['product']})")
    if not info["project"]:
        print("当前没有打开的工程。")
        return 0
    print(f"当前工程: {info['project']}")
    print("时间线: " + (", ".join(info["timelines"]) if info["timelines"] else "(无)"))
    ct = info["current_timeline"]
    if ct and "error" not in ct:
        print(
            f"当前时间线: {ct.get('name')} | 帧 {ct.get('start_frame')}–{ct.get('end_frame')} | "
            f"时长 {ct.get('duration_frames')} 帧 | 轨道 V{ct.get('video_tracks')} / A{ct.get('audio_tracks')} / S{ct.get('subtitle_tracks')}"
        )
    if do_inventory:
        rows = info.get("media_pool") or []
        print(f"媒体池素材: {len(rows)} 条")
        for row in rows:
            print("  - " + " | ".join(f"{k}: {v}" for k, v in row.items() if v not in (None, "")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
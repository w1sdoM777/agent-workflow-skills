#!/usr/bin/env python3
"""导出本机 Resolve API 的方法面，用于快速适配版本差异。

用法:
    python resolve_inspect.py                        # 打印各类对象的公开方法
    python resolve_inspect.py --save api_surface.txt # 同时写入文件
    python resolve_inspect.py --require SetRenderSettings GetRenderJobStatus
                                                     # 检查方法是否存在，缺任意一个则退出码 1
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from resolve_connect import get_resolve  # noqa: E402


def public_methods(obj):
    return sorted(m for m in dir(obj) if not m.startswith("_"))


def collect(resolve) -> dict:
    sections = {"Resolve": public_methods(resolve)}
    try:
        pm = resolve.GetProjectManager()
    except Exception:
        pm = None
    if pm:
        sections["ProjectManager"] = public_methods(pm)
        try:
            project = pm.GetCurrentProject()
        except Exception:
            project = None
        if project:
            sections["Project"] = public_methods(project)
            try:
                mp = project.GetMediaPool()
            except Exception:
                mp = None
            try:
                tl = project.GetCurrentTimeline()
            except Exception:
                tl = None
            if mp:
                sections["MediaPool"] = public_methods(mp)
            if tl:
                sections["Timeline"] = public_methods(tl)
                try:
                    items = tl.GetItemListInTrack("video", 1) or []
                except Exception:
                    items = []
                if items:
                    sections["TimelineItem"] = public_methods(items[0])
    return sections


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    save_path = None
    required = []
    if "--save" in args:
        idx = args.index("--save")
        if idx + 1 < len(args):
            save_path = args[idx + 1]
    if "--require" in args:
        required = [a for a in args[args.index("--require") + 1:] if not a.startswith("--")]

    try:
        resolve = get_resolve()
    except RuntimeError as exc:
        print(f"[ERROR] {exc}")
        return 1

    try:
        print(f"Resolve {resolve.GetVersionString()} ({resolve.GetProductName()})")
    except Exception:
        pass

    sections = collect(resolve)
    lines = []
    for name, methods in sections.items():
        lines.append(f"[{name}] ({len(methods)})")
        lines.append(", ".join(methods))
        lines.append("")
    text = "\n".join(lines)
    print(text)

    if save_path:
        Path(save_path).write_text(text, encoding="utf-8")
        print(f"[ok] 已保存: {save_path}")

    if required:
        all_methods = {m for methods in sections.values() for m in methods}
        missing = [m for m in required if m not in all_methods]
        if missing:
            print("[MISSING] " + ", ".join(missing))
            return 1
        print("[ok] 所需方法都存在: " + ", ".join(required))
    return 0


if __name__ == "__main__":
    sys.exit(main())
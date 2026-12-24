#!/usr/bin/env python3
"""DaVinci Resolve 环境探测（只用标准库，不需要 Resolve 在运行）。

用法:
    python resolve_env.py
    python resolve_env.py --json

输出：安装目录（自动探测：环境变量 / 运行中进程 / 各盘符常见路径）、版本、脚本开发包、
fusionscript 库、用户脚本菜单目录、进程、Python、ffmpeg / ffprobe 的探测结果，以及修复建议。

2026-12 实测（Windows / Resolve 21.2.2.9 免费版 / 装在 D 盘）：
  - 安装目录在 D:\\Program Files\\Blackmagic Design\\DaVinci Resolve，脚本开发包仍在
    C:\\ProgramData\\Blackmagic Design\\DaVinci Resolve\\Support\\Developer\\Scripting。
  - README 文件名是 README.md（21.x），不是 README.txt。
  - 21.1 起“外部 Python 脚本”只有 Studio 版有；免费版只能用 Resolve 自带的
    “控制台”(Console，Lua) 或“工作区 > 脚本”菜单里的 Lua 脚本。
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def _candidate_app_dirs():
    """返回可能安装 Resolve 的目录候选（按可信度排序）。"""
    cands = []
    env_dir = os.environ.get("RESOLVE_INSTALL_DIR") or os.environ.get("RESOLVE_APP_DIR")
    if env_dir:
        cands.append(Path(env_dir))

    if os.name == "nt":
        # 1) 运行中的 Resolve.exe 所在目录
        try:
            out = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "(Get-Process -Name Resolve -ErrorAction SilentlyContinue | Select-Object -First 1).Path"],
                capture_output=True, text=True, timeout=12,
            ).stdout.strip()
            if out:
                cands.append(Path(out).parent)
        except Exception:
            pass
        # 2) 各盘符常见安装位置
        for drive in "CDEFGH":
            root = Path(f"{drive}:\\")
            if not root.exists():
                continue
            for base in ("Program Files", "Program Files (x86)"):
                cands.append(root / base / "Blackmagic Design" / "DaVinci Resolve")
    elif sys.platform == "darwin":
        cands.append(Path("/Applications/DaVinci Resolve/DaVinci Resolve.app"))
    else:
        cands.append(Path("/opt/resolve"))
    return cands


def _find_app_dir():
    """找到第一个存在的安装目录；找不到则返回第一个候选。"""
    cands = _candidate_app_dirs()
    for c in cands:
        if c.is_dir():
            return c, cands
    return cands[0], cands


def _api_dir():
    if os.name == "nt":
        pd = Path(os.environ.get("ProgramData", r"C:\ProgramData"))
        return pd / "Blackmagic Design" / "DaVinci Resolve" / "Support" / "Developer" / "Scripting"
    if sys.platform == "darwin":
        return Path("/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting")
    return Path("/opt/resolve/Developer/Scripting")


def _lib_path(app: Path):
    if os.name == "nt":
        return app / "fusionscript.dll"
    if sys.platform == "darwin":
        return app / "Contents" / "Libraries" / "Fusion" / "fusionscript.so"
    return app / "libs" / "Fusion" / "fusionscript.so"


def _exe_path(app: Path):
    if os.name == "nt":
        return app / "Resolve.exe"
    if sys.platform == "darwin":
        return app / "Contents" / "MacOS" / "Resolve"
    return app / "bin" / "resolve"


def _file_version(path: Path):
    """Windows: 读取 exe 文件版本（如 21.2.2.9）。"""
    if os.name != "nt" or not path.exists():
        return None
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             f"(Get-Item -LiteralPath '{path}').VersionInfo.FileVersion"],
            capture_output=True, text=True, timeout=12,
        ).stdout.strip()
        return out or None
    except Exception:
        return None


def _user_script_dirs():
    """Resolve 启动时会扫描的“用户脚本菜单”目录（工作区 > 脚本 里看到的就是它们）。"""
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", "")) / "Blackmagic Design" / "DaVinci Resolve" / "Support" / "Fusion" / "Scripts"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support" / "Blackmagic Design" / "DaVinci Resolve" / "Fusion" / "Scripts"
    else:
        base = Path.home() / ".local" / "share" / "DaVinciResolve" / "Fusion" / "Scripts"
    found = []
    if base.is_dir():
        for sub in ("Utility", "Edit", "Color", "Deliver", "Comp", "Tool"):
            d = base / sub
            if d.is_dir():
                scripts = [p.name for p in d.iterdir() if p.is_file() and p.suffix.lower() in (".lua", ".py")]
                found.append({"dir": str(d), "scripts": scripts})
    return {"base": str(base), "exists": base.is_dir(), "folders": found}


def _resolve_running():
    try:
        if os.name == "nt":
            out = subprocess.run(["tasklist"], capture_output=True, text=True, timeout=15).stdout.lower()
            return "resolve.exe" in out
        out = subprocess.run(["pgrep", "-fl", "Resolve"], capture_output=True, text=True, timeout=10).stdout
        return bool(out.strip())
    except Exception:
        return None


def _tool(name: str):
    path = shutil.which(name)
    if not path:
        return {"found": False, "path": None, "version": None}
    version = None
    try:
        out = subprocess.run([path, "-version"], capture_output=True, text=True, timeout=10).stdout
        version = (out.splitlines() or [""])[0].strip()
    except Exception:
        pass
    return {"found": True, "path": path, "version": version}


def collect():
    app, cands = _find_app_dir()
    api = _api_dir()
    lib = _lib_path(app)
    exe = _exe_path(app)
    modules = api / "Modules" / "DaVinciResolveScript.py"
    readme_md = api / "README.md"
    readme_txt = api / "README.txt"
    readme = readme_md if readme_md.exists() else readme_txt
    version = _file_version(exe)
    info = {
        "platform": sys.platform,
        "python": sys.version.split()[0],
        "app_dir": {"path": str(app), "exists": app.is_dir(), "candidates": [str(c) for c in cands]},
        "app_version": version,
        "scripting_api": {"path": str(api), "exists": api.is_dir()},
        "scripting_module": {"path": str(modules), "exists": modules.exists()},
        "fusionscript_lib": {"path": str(lib), "exists": lib.exists()},
        "scripting_readme": {"path": str(readme), "exists": readme.exists()},
        "user_scripts": _user_script_dirs(),
        "env": {
            "RESOLVE_SCRIPT_API": os.environ.get("RESOLVE_SCRIPT_API"),
            "RESOLVE_SCRIPT_LIB": os.environ.get("RESOLVE_SCRIPT_LIB"),
        },
        "resolve_running": _resolve_running(),
        "ffmpeg": _tool("ffmpeg"),
        "ffprobe": _tool("ffprobe"),
    }
    tips = []
    if not app.is_dir():
        tips.append("未找到 DaVinci Resolve：请确认已安装；装在非默认盘时设环境变量 RESOLVE_INSTALL_DIR 指向安装目录。")
    elif not api.is_dir():
        tips.append("找到程序目录但没有脚本开发包：确认安装完整（Support\\Developer\\Scripting）。")
    if app.is_dir() and not info["resolve_running"]:
        tips.append("Resolve 未在运行：要跑控制台/脚本前先启动 Resolve 并打开一个工程（项目管理器里双击工程）。")
    if app.is_dir() and info["resolve_running"]:
        tips.append("Resolve 在运行。21.1 起免费版没有“外部 Python 脚本”：外部 resolve_connect.py 会拿到 None 是正常的；"
                    "请用 scripts/plan_to_lua_console.py 生成 Lua 命令，在 Resolve 里按 F6 打开 工作区 > 控制台 粘贴执行。"
                    "（Studio 版：偏好设置 > 系统 > General > External scripting using = Local，重启后再用 resolve_connect.py。）")
    if info["resolve_running"] and (info["app_version"] or "").startswith(("21.1", "21.2", "22")):
        tips.append(f"检测到版本 {info['app_version']}：免费版请走“控制台 Lua”通道；中文界面下菜单位置：工作区 > 控制台(F6) / 工作区 > 脚本。")
    if not info["ffmpeg"]["found"]:
        tips.append("可选：安装 ffmpeg 以便 ffprobe 验收、响度测量与格式转换（没有时可用 Resolve 自身渲染 + 读 MP4 头验证时长）。")
    info["tips"] = tips
    return info


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    info = collect()
    if "--json" in argv:
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0

    def line(label, ok, extra=""):
        mark = "OK " if ok else "MISSING"
        print(f"[{mark:7}] {label}{(' -> ' + extra) if extra else ''}")

    print(f"Platform : {info['platform']} | Python {info['python']}")
    line("Resolve install", info["app_dir"]["exists"], info["app_dir"]["path"])
    if info.get("app_version"):
        print(f"          app version -> {info['app_version']}")
    line("Scripting API dir", info["scripting_api"]["exists"], info["scripting_api"]["path"])
    line("DaVinciResolveScript.py", info["scripting_module"]["exists"], info["scripting_module"]["path"])
    line("fusionscript lib", info["fusionscript_lib"]["exists"], info["fusionscript_lib"]["path"])
    line("Scripting README", info["scripting_readme"]["exists"], info["scripting_readme"]["path"])
    us = info["user_scripts"]
    if us["exists"]:
        total = sum(len(f["scripts"]) for f in us["folders"])
        print(f"[OK     ] User scripts menu -> {us['base']} ({total} 个 .lua/.py，启动时扫描)")
        for f in us["folders"]:
            if f["scripts"]:
                print(f"            {Path(f['dir']).name}: {', '.join(f['scripts'])}")
    else:
        print(f"[MISSING] User scripts menu -> {us['base']}")
    line("Resolve process", bool(info["resolve_running"]))
    line("ffmpeg", info["ffmpeg"]["found"], info["ffmpeg"]["version"] or "")
    line("ffprobe", info["ffprobe"]["found"], "")
    if info["tips"]:
        print("\n建议：")
        for tip in info["tips"]:
            print(f"- {tip}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
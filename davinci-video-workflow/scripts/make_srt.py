#!/usr/bin/env python3
"""JSON 字幕条目 → UTF-8 SRT（DaVinci Resolve 可导入）。

输入 JSON:
[
  {"start": "00:00:01.200", "end": "00:00:03.400", "text": "第一句"},
  {"start": 4.0, "end": 6.25, "text": "第二句"}
]
start / end 支持 "HH:MM:SS.mmm"、"HH:MM:SS,mmm"、"MM:SS.mmm" 或秒数（int/float）。

用法:
    python make_srt.py subs.json
    python make_srt.py subs.json -o subtitles.srt
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def to_ms(value) -> int:
    if isinstance(value, bool):
        raise ValueError("时间不能是布尔")
    if isinstance(value, (int, float)):
        return int(round(value * 1000))
    s = str(value).strip().replace(",", ".")
    if not s:
        raise ValueError("空时间")
    parts = [float(p) for p in s.split(":")]
    if len(parts) == 3:
        h, m, sec = parts
    elif len(parts) == 2:
        h, m, sec = 0.0, parts[0], parts[1]
    elif len(parts) == 1:
        h, m, sec = 0.0, 0.0, parts[0]
    else:
        raise ValueError(f"无法解析时间: {value!r}")
    return int(round((h * 3600 + m * 60 + sec) * 1000))


def fmt_ms(ms: int) -> str:
    ms = max(0, int(ms))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


def build_srt(entries) -> str:
    if not isinstance(entries, list) or not entries:
        raise ValueError("输入必须是非空 JSON 数组")
    rows = []
    for i, e in enumerate(entries, 1):
        if not isinstance(e, dict):
            raise ValueError(f"第 {i} 条不是对象")
        text = str(e.get("text") or "").strip()
        if not text:
            raise ValueError(f"第 {i} 条缺少 text")
        start = to_ms(e.get("start"))
        end = to_ms(e.get("end"))
        if end <= start:
            raise ValueError(f"第 {i} 条 end 必须大于 start（{fmt_ms(start)} → {fmt_ms(end)}）")
        rows.append({"start": start, "end": end, "text": text, "index": i})

    rows.sort(key=lambda r: r["start"])
    for prev, cur in zip(rows, rows[1:]):
        if cur["start"] < prev["end"]:
            raise ValueError(
                f"字幕时间重叠：第 {prev['index']} 条结束于 {fmt_ms(prev['end'])}，"
                f"第 {cur['index']} 条开始于 {fmt_ms(cur['start'])}；请先修正时间轴"
            )

    blocks = []
    for n, r in enumerate(rows, 1):
        blocks.append(f"{n}\n{fmt_ms(r['start'])} --> {fmt_ms(r['end'])}\n{r['text']}\n")
    return "\n".join(blocks)


def main(argv=None):
    parser = argparse.ArgumentParser(description="JSON 字幕条目转 UTF-8 SRT")
    parser.add_argument("input", help="字幕 JSON 路径")
    parser.add_argument("-o", "--output", help="输出 SRT 路径（默认与输入同名 .srt）")
    args = parser.parse_args(argv)

    src = Path(args.input)
    if not src.exists():
        print(f"[ERROR] 文件不存在: {src}")
        return 2
    try:
        entries = json.loads(src.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[ERROR] JSON 读取失败: {exc}")
        return 2

    try:
        srt = build_srt(entries)
    except ValueError as exc:
        print(f"[ERROR] {exc}")
        return 2

    dst = Path(args.output) if args.output else src.with_suffix(".srt")
    dst.write_text(srt + "\n", encoding="utf-8", newline="\n")
    print(f"[ok] 已生成 {dst}（{len(entries)} 条）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
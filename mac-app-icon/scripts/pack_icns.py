#!/usr/bin/env python3
"""跨平台（Linux 可用）的 .icns 打包器，作为 macOS 专用 make_icns.sh 的替代。

Cross-platform .icns packer (works on Linux) as a fallback for the macOS-only make_icns.sh.
把 10 个 PNG 以 PNG 数据块写入 icns 容器；不依赖 sips/iconutil。Python 3.9+ and Pillow。
"""
from __future__ import annotations

import argparse
import io
import struct
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("需要 Pillow：python3 -m pip install Pillow / Pillow is required")

# iconset 文件名 -> icns 类型（PNG 形式）
MAPPING = [
    ("icon_16x16.png", b"icp4", 16),
    ("icon_16x16@2x.png", b"ic11", 32),
    ("icon_32x32.png", b"icp5", 32),
    ("icon_32x32@2x.png", b"ic12", 64),
    ("icon_128x128.png", b"ic07", 128),
    ("icon_128x128@2x.png", b"ic13", 256),
    ("icon_256x256.png", b"ic08", 256),
    ("icon_256x256@2x.png", b"ic14", 512),
    ("icon_512x512.png", b"ic09", 512),
    ("icon_512x512@2x.png", b"ic10", 1024),
]


def png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
    img.save(buf, "PNG")
    return buf.getvalue()


def build(entries: list[tuple[bytes, bytes]]) -> bytes:
    body = b"".join(t + struct.pack(">I", len(d) + 8) + d for t, d in entries)
    return b"icns" + struct.pack(">I", len(body) + 8) + body


def read_entries(data: bytes) -> list[tuple[bytes, int]]:
    if data[:4] != b"icns":
        raise ValueError("不是 icns 文件")
    total = struct.unpack(">I", data[4:8])[0]
    if total != len(data):
        raise ValueError(f"icns 长度字段 {total} 与文件大小 {len(data)} 不一致")
    out, pos = [], 8
    while pos < len(data):
        t = data[pos:pos + 4]
        n = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        payload = data[pos + 8:pos + n]
        size = 0
        if payload[:8] == b"\x89PNG\r\n\x1a\n":
            size = struct.unpack(">I", payload[16:20])[0]
        out.append((t, size))
        pos += n
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="跨平台打包 .icns（Cross-platform .icns packer）")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--from-png", type=Path, help="1024x1024 PNG，自动缩放生成各尺寸")
    g.add_argument("--from-iconset", type=Path, help=".iconset 或 .appiconset 目录（使用其中已有的 icon_*.png）")
    ap.add_argument("-o", "--output", type=Path, default=Path("AppIcon.icns"))
    args = ap.parse_args(argv)

    entries: list[tuple[bytes, bytes]] = []
    if args.from_png:
        src = Image.open(args.from_png)
        src.load()
        if src.size != (1024, 1024):
            print(f"错误：源图必须是 1024x1024，实际为 {src.size[0]}x{src.size[1]}", file=sys.stderr)
            return 2
        master = src.convert("RGBA") if src.mode != "RGB" else src
        for name, typ, px in MAPPING:
            im = master if px == 1024 else master.resize((px, px), Image.Resampling.LANCZOS)
            entries.append((typ, png_bytes(im)))
    else:
        d = args.from_iconset
        if not d.is_dir():
            print(f"错误：{d} 不是目录", file=sys.stderr)
            return 2
        for name, typ, px in MAPPING:
            f = d / name
            if not f.is_file():
                print(f"警告：缺少 {name}，跳过")
                continue
            im = Image.open(f)
            im.load()
            if im.size != (px, px):
                print(f"错误：{name} 尺寸为 {im.size}，应为 {px}x{px}", file=sys.stderr)
                return 1
            entries.append((typ, f.read_bytes() if im.format == "PNG" else png_bytes(im)))
        if not entries:
            print("错误：目录中没有 icon_*.png", file=sys.stderr)
            return 1

    data = build(entries)
    args.output.write_bytes(data)
    found = read_entries(args.output.read_bytes())
    print(f"已生成 {args.output}（{len(data)} 字节），包含：")
    for t, size in found:
        print(f"  {t.decode()}  {size}x{size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

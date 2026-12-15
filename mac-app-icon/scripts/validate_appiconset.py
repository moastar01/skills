#!/usr/bin/env python3
"""校验 macOS AppIcon.appiconset（或 .iconset）：尺寸、正方形、PNG 格式、1024 的 alpha。

Validate a macOS AppIcon.appiconset (or .iconset): sizes, square shape, PNG format, alpha on the 1024 image.
跨平台 / cross-platform: Python 3.9+ and Pillow. 退出码 0=通过，1=有错误，2=用法/路径错误。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("需要 Pillow：python3 -m pip install Pillow / Pillow is required")

MAC_SLOTS = [(16, 1), (16, 2), (32, 1), (32, 2), (128, 1), (128, 2),
             (256, 1), (256, 2), (512, 1), (512, 2)]


def slot_filename(points: int, scale: int) -> str:
    return f"icon_{points}x{points}{'' if scale == 1 else '@2x'}.png"


def alpha_info(img: Image.Image) -> tuple[bool, bool]:
    """返回 (是否带 alpha 通道, 是否存在非完全不透明的像素)。"""
    channel = img.mode in ("RGBA", "LA", "PA") or (img.mode == "P" and "transparency" in img.info)
    if not channel:
        return False, False
    lo, _ = img.convert("RGBA").getchannel("A").getextrema()
    return True, lo < 255


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="校验 macOS AppIcon.appiconset / .iconset（Validate a macOS icon set）")
    ap.add_argument("path", type=Path, help=".appiconset 或 .iconset 目录")
    ap.add_argument("--alpha", choices=["warn", "error", "ignore"], default="warn",
                    help="1024（512x512@2x）图带 alpha 通道或透明像素时：warn=警告（默认），error=报错，ignore=忽略")
    ap.add_argument("--allow-missing", action="store_true", help="缺少某些尺寸只警告不报错")
    args = ap.parse_args(argv)

    d = args.path
    if not d.is_dir():
        print(f"错误：{d} 不是目录", file=sys.stderr)
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    is_iconset = d.suffix == ".iconset"

    expected = {slot_filename(p, s): p * s for p, s in MAC_SLOTS}
    slot_by_name = {slot_filename(p, s): (p, s) for p, s in MAC_SLOTS}
    present: dict[str, Path] = {}

    contents = d / "Contents.json"
    if not is_iconset:
        if not contents.is_file():
            errors.append("缺少 Contents.json")
        else:
            try:
                data = json.loads(contents.read_text(encoding="utf-8"))
            except Exception as e:  # noqa: BLE001
                errors.append(f"Contents.json 不是合法 JSON：{e}")
                data = None
            if data is not None:
                images = data.get("images")
                if not isinstance(images, list):
                    errors.append("Contents.json 缺少 images 数组")
                    images = []
                info = data.get("info", {})
                if info.get("version") != 1:
                    warnings.append("Contents.json 的 info.version 不是 1")
                seen_slots = set()
                for entry in images:
                    idiom = entry.get("idiom")
                    size = entry.get("size")
                    scale = entry.get("scale")
                    fn = entry.get("filename")
                    if idiom != "mac":
                        warnings.append(f"条目 idiom={idiom!r}（size={size}, scale={scale}）不是 mac，macOS 图标应使用 \"idiom\": \"mac\"")
                    try:
                        pts = int(str(size).split("x")[0])
                        sc = int(str(scale).rstrip("x"))
                    except Exception:  # noqa: BLE001
                        errors.append(f"条目 size/scale 无法解析：{entry}")
                        continue
                    if (pts, sc) not in MAC_SLOTS:
                        errors.append(f"未知的 mac 尺寸槽位：{size} @{scale}")
                        continue
                    if (pts, sc) in seen_slots:
                        errors.append(f"槽位重复：{size} @{scale}")
                    seen_slots.add((pts, sc))
                    if not fn:
                        warnings.append(f"槽位 {size} @{scale} 没有 filename（未放置图片）")
                        continue
                    f = d / fn
                    if not f.is_file():
                        errors.append(f"Contents.json 引用的文件不存在：{fn}")
                        continue
                    present[slot_filename(pts, sc)] = f
                    if fn != slot_filename(pts, sc):
                        warnings.append(f"文件名 {fn} 与推荐命名 {slot_filename(pts, sc)} 不同（可用，但建议统一）")
                for p, s in MAC_SLOTS:
                    if (p, s) not in seen_slots:
                        msg = f"Contents.json 缺少槽位 {p}x{p} @{s}x"
                        (warnings if args.allow_missing else errors).append(msg)
    if is_iconset or not present:
        for name in expected:
            if (d / name).is_file():
                present.setdefault(name, d / name)

    for name, px in expected.items():
        f = present.get(name)
        if f is None:
            if is_iconset:
                msg = f"缺少 {name}（{px}x{px}）"
                (warnings if args.allow_missing else errors).append(msg)
            continue
        try:
            img = Image.open(f)
            img.load()
        except Exception as e:  # noqa: BLE001
            errors.append(f"{f.name} 无法读取：{e}")
            continue
        w, h = img.size
        status = []
        if w != h:
            errors.append(f"{f.name} 不是正方形：{w}x{h}")
        if (w, h) != (px, px):
            errors.append(f"{f.name} 尺寸为 {w}x{h}，应为 {px}x{px}")
        if img.format != "PNG":
            errors.append(f"{f.name} 格式是 {img.format}，应为 PNG")
        ch, tr = alpha_info(img)
        status.append(f"{w}x{h}")
        status.append(img.mode)
        if tr:
            status.append("有透明像素")
        elif ch:
            status.append("有 alpha 通道但完全不透明")
        print(f"  {name:<20} " + "，".join(status))
        if px == 1024 and args.alpha != "ignore" and (ch or tr):
            detail = "存在透明像素" if tr else "带 alpha 通道（像素全部不透明）"
            msg = (f"1024 图 {f.name} {detail}。上架用的大图标通常要求不含 alpha 通道；"
                   "可用 generate_appiconset.py --flatten '#RRGGBB' 去掉。若这是旧版 macOS 风格、四周有透明边距的图标，请确认目标系统的显示效果。")
            (errors if args.alpha == "error" else warnings).append(msg)

    known = set(expected) | {"Contents.json"}
    for f in sorted(d.iterdir()):
        if f.name.startswith("."):
            continue
        if f.name not in known and f.name not in {p.name for p in present.values()}:
            warnings.append(f"目录中有多余文件：{f.name}")

    print()
    for wmsg in warnings:
        print(f"警告：{wmsg}")
    for e in errors:
        print(f"错误：{e}")
    if errors:
        print(f"\n未通过：{len(errors)} 个错误，{len(warnings)} 个警告")
        return 1
    print(f"通过：{len(present)}/{len(expected)} 个尺寸，{len(warnings)} 个警告")
    return 0


if __name__ == "__main__":
    sys.exit(main())

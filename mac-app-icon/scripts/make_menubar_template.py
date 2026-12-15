#!/usr/bin/env python3
"""从一张黑色+透明背景的 PNG 生成菜单栏模板图标 imageset（1x/2x，标记为 template）。

Build a menu bar template image set (1x/2x, marked as template) from a black-on-transparent PNG.
跨平台 / cross-platform: Python 3.9+ and Pillow。退出码 0=成功，1=校验失败，2=用法错误。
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


def color_problems(img: Image.Image) -> tuple[int, int]:
    """返回 (有颜色的可见像素数, 可见像素总数)。模板图只允许黑色 + alpha。"""
    rgba = img.convert("RGBA")
    colored = visible = 0
    raw = rgba.tobytes()
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
        if a == 0:
            continue
        visible += 1
        if max(r, g, b) > 16:
            colored += 1
    return colored, visible


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="生成菜单栏模板图标 imageset（Make a menu bar template imageset）")
    ap.add_argument("source", type=Path, help="@2x 源图 PNG，黑色图形 + 透明背景")
    ap.add_argument("--name", default="MenuBarIcon", help="资源名，默认 MenuBarIcon；输出 <name>.imageset")
    ap.add_argument("-o", "--output-dir", type=Path, default=Path("."), help="输出父目录，默认当前目录")
    ap.add_argument("--height", type=int, default=18, help="1x 的高度（点），默认 18；@2x 源图高度应为它的 2 倍")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的 imageset")
    args = ap.parse_args(argv)

    if not args.source.is_file():
        print(f"错误：找不到 {args.source}", file=sys.stderr)
        return 2
    src = Image.open(args.source)
    src.load()
    if src.format != "PNG":
        print(f"错误：源图格式是 {src.format}，请使用 PNG（需要透明背景）", file=sys.stderr)
        return 1
    if src.height != args.height * 2:
        print(f"错误：@2x 源图高度应为 {args.height * 2}px（--height {args.height} 的 2 倍），实际为 {src.height}px", file=sys.stderr)
        return 1
    if src.width % 2:
        print(f"错误：@2x 源图宽度应为偶数，实际为 {src.width}px", file=sys.stderr)
        return 1
    rgba = src.convert("RGBA")
    if rgba.getchannel("A").getextrema()[0] == 255:
        print("错误：源图没有透明像素，菜单栏模板图需要透明背景", file=sys.stderr)
        return 1
    colored, visible = color_problems(rgba)
    if visible == 0:
        print("错误：源图完全透明", file=sys.stderr)
        return 1
    if colored:
        print(f"错误：有 {colored}/{visible} 个可见像素不是黑色。模板图只能用黑色和透明（可用 alpha 表示深浅），系统会自动着色。", file=sys.stderr)
        return 1

    out = args.output_dir / f"{args.name}.imageset"
    if out.exists() and any(out.iterdir()) and not args.force:
        print(f"错误：{out} 已存在，加 --force 覆盖", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    f2 = f"{args.name}@2x.png"
    f1 = f"{args.name}.png"
    rgba.save(out / f2, "PNG")
    one = rgba.resize((rgba.width // 2, rgba.height // 2), Image.Resampling.LANCZOS)
    # 缩放可能引入极轻微的颜色偏差，统一压回黑色，只保留 alpha
    black = Image.new("RGBA", one.size, (0, 0, 0, 255))
    black.putalpha(one.getchannel("A"))
    black.save(out / f1, "PNG")
    contents = {
        "images": [
            {"filename": f1, "idiom": "universal", "scale": "1x"},
            {"filename": f2, "idiom": "universal", "scale": "2x"},
        ],
        "info": {"author": "xcode", "version": 1},
        "properties": {"template-rendering-intent": "template"},
    }
    (out / "Contents.json").write_text(json.dumps(contents, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"已生成 {out}：{f1} {one.width}x{one.height}，{f2} {rgba.width}x{rgba.height}，template-rendering-intent=template")
    print("代码中也可设置 image.isTemplate = true；SwiftUI 用 Image(...).renderingMode(.template)。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

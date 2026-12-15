#!/usr/bin/env python3
"""从一张 1024x1024 PNG 生成完整的 macOS AppIcon.appiconset（或 .iconset）。

Generate a complete macOS AppIcon.appiconset (or .iconset) from one 1024x1024 PNG.
跨平台 / cross-platform: Python 3.9+ and Pillow.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    sys.exit("需要 Pillow：python3 -m pip install Pillow / Pillow is required: python3 -m pip install Pillow")

# (点数 size in points, 倍率 scale)
MAC_SLOTS = [(16, 1), (16, 2), (32, 1), (32, 2), (128, 1), (128, 2),
             (256, 1), (256, 2), (512, 1), (512, 2)]

# 旧版 macOS 图标网格（macOS 11 Big Sur 起的样式，社区/旧模板常用值）：
# 1024 画布中圆角方形主体为 824x824，四周留 100px 透明边距。
LEGACY_BODY = 824
LEGACY_RADIUS = 185.4


def slot_filename(points: int, scale: int) -> str:
    return f"icon_{points}x{points}{'' if scale == 1 else '@2x'}.png"


def parse_color(value: str) -> tuple[int, int, int]:
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6:
        raise argparse.ArgumentTypeError(f"颜色格式应为 #RRGGBB：{value}")
    try:
        return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
    except ValueError:
        raise argparse.ArgumentTypeError(f"颜色格式应为 #RRGGBB：{value}")


def has_transparency(img: Image.Image) -> bool:
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        alpha = img.convert("RGBA").getchannel("A")
        return alpha.getextrema()[0] < 255
    return False


def has_alpha_channel(img: Image.Image) -> bool:
    return img.mode in ("RGBA", "LA", "PA") or (img.mode == "P" and "transparency" in img.info)


def flatten(img: Image.Image, bg: tuple[int, int, int]) -> Image.Image:
    rgba = img.convert("RGBA")
    base = Image.new("RGBA", rgba.size, bg + (255,))
    base.alpha_composite(rgba)
    return base.convert("RGB")


def legacy_inset(img: Image.Image) -> Image.Image:
    """把满幅方形图缩进旧版 macOS 网格：824x824 圆角方形 + 透明边距。"""
    src = img.convert("RGBA")
    body = src.resize((LEGACY_BODY, LEGACY_BODY), Image.Resampling.LANCZOS)
    # 4 倍超采样画圆角遮罩，边缘更平滑
    ss = 4
    mask = Image.new("L", (LEGACY_BODY * ss, LEGACY_BODY * ss), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, LEGACY_BODY * ss - 1, LEGACY_BODY * ss - 1),
        radius=LEGACY_RADIUS * ss, fill=255)
    mask = mask.resize((LEGACY_BODY, LEGACY_BODY), Image.Resampling.LANCZOS)
    body_alpha = body.getchannel("A")
    from PIL import ImageChops
    body.putalpha(ImageChops.multiply(body_alpha, mask))
    canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    off = (1024 - LEGACY_BODY) // 2
    canvas.alpha_composite(body, (off, off))
    return canvas


def contents_json(author: str) -> dict:
    images = []
    for points, scale in MAC_SLOTS:
        images.append({
            "filename": slot_filename(points, scale),
            "idiom": "mac",
            "scale": f"{scale}x",
            "size": f"{points}x{points}",
        })
    return {"images": images, "info": {"author": author, "version": 1}}


def make_preview(out_dir: Path, preview_path: Path) -> None:
    """把各尺寸按实际像素排成一行，便于检查小尺寸是否清楚。"""
    px = sorted({p * s for p, s in MAC_SLOTS})
    pad = 16
    width = sum(px) + pad * (len(px) + 1)
    height = max(px) + pad * 2
    sheet = Image.new("RGBA", (width, height), (235, 235, 235, 255))
    x = pad
    for size in px:
        # 取该像素尺寸对应的文件（优先 @1x 命名）
        cand = [slot_filename(p, s) for p, s in MAC_SLOTS if p * s == size]
        im = Image.open(out_dir / cand[0]).convert("RGBA")
        sheet.alpha_composite(im, (x, height - pad - size))
        x += size + pad
    preview_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(preview_path)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="从 1024x1024 PNG 生成 macOS AppIcon.appiconset / .iconset（Generate macOS icon set from a 1024 PNG）")
    ap.add_argument("source", type=Path, help="1024x1024 PNG 源图")
    ap.add_argument("-o", "--output", type=Path, default=Path("AppIcon.appiconset"),
                    help="输出目录，默认 AppIcon.appiconset；以 .iconset 结尾时不写 Contents.json")
    ap.add_argument("--style", choices=["square", "legacy-inset"], default="square",
                    help="square=满幅方形（现行 HIG，交给系统裁圆角）；legacy-inset=缩进旧版 824/1024 网格并加透明边距")
    ap.add_argument("--flatten", metavar="#RRGGBB", type=parse_color, default=None,
                    help="把透明区域合成到指定底色上，输出不含 alpha 的 RGB PNG")
    ap.add_argument("--overrides", type=Path, default=None,
                    help="可选目录：放入手工优化过的小尺寸文件（同名，如 icon_16x16.png）覆盖自动缩放结果")
    ap.add_argument("--preview", type=Path, default=None, help="可选：输出各尺寸预览拼图 PNG")
    ap.add_argument("--author", default="xcode", help="Contents.json 里 info.author，默认 xcode")
    ap.add_argument("--force", action="store_true", help="允许覆盖非空输出目录中的同名文件")
    args = ap.parse_args(argv)

    if not args.source.is_file():
        print(f"错误：找不到源图 {args.source}", file=sys.stderr)
        return 2
    try:
        src = Image.open(args.source)
        src.load()
    except Exception as e:  # noqa: BLE001
        print(f"错误：无法读取图片 {args.source}: {e}", file=sys.stderr)
        return 2
    if src.format != "PNG":
        print(f"警告：源图格式是 {src.format}，建议使用 PNG。")
    if src.size != (1024, 1024):
        print(f"错误：源图必须是 1024x1024，实际为 {src.size[0]}x{src.size[1]}。请先在设计工具中导出 1024x1024。", file=sys.stderr)
        return 2

    icc = src.info.get("icc_profile")
    transparent = has_transparency(src)
    if transparent and args.style == "square" and args.flatten is None:
        print("警告：源图含透明像素。现行 HIG 要求方形、未裁切的图层；上架用的 1024 图通常需要不透明。"
              "可用 --flatten '#RRGGBB' 合成到底色。")
    if args.style == "legacy-inset" and args.flatten is not None:
        print("错误：legacy-inset 需要透明边距，不能同时 --flatten。", file=sys.stderr)
        return 2

    # 带 alpha 通道但所有像素都不透明的源图，去掉 alpha 通道，避免上架校验因 alpha 通道报错
    drop_alpha = has_alpha_channel(src) and not transparent and args.style == "square" and args.flatten is None
    if drop_alpha:
        print("提示：源图带 alpha 通道，但所有像素都不透明，已去掉 alpha 通道。")
    keep_rgb = (not has_alpha_channel(src) or drop_alpha) and args.style == "square"
    master = src.convert("RGB") if keep_rgb else src.convert("RGBA")
    if args.flatten is not None:
        master = flatten(master, args.flatten)
    if args.style == "legacy-inset":
        master = legacy_inset(master)

    out = args.output
    is_iconset = out.suffix == ".iconset"
    if out.exists() and any(out.iterdir()) and not args.force:
        print(f"错误：输出目录 {out} 非空，加 --force 覆盖。", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)

    save_kwargs = {}
    if icc:
        save_kwargs["icc_profile"] = icc

    written = []
    for points, scale in MAC_SLOTS:
        px = points * scale
        name = slot_filename(points, scale)
        override = args.overrides / name if args.overrides else None
        if override and override.is_file():
            im = Image.open(override)
            im.load()
            if im.size != (px, px):
                print(f"错误：覆盖文件 {override} 尺寸为 {im.size}，应为 {px}x{px}。", file=sys.stderr)
                return 2
            note = "（手工覆盖）"
        else:
            im = master if px == 1024 else master.resize((px, px), Image.Resampling.LANCZOS)
            note = ""
        if args.flatten is not None or (keep_rgb and not has_alpha_channel(im)):
            im = im.convert("RGB")
        elif override and override.is_file() and args.style == "square" and has_alpha_channel(im) and not has_transparency(im):
            im = im.convert("RGB")
        elif im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGBA" if has_alpha_channel(im) else "RGB")
        im.save(out / name, "PNG", **save_kwargs)
        written.append(f"  {name:<20} {px:>4}x{px:<4}{note}")

    if not is_iconset:
        (out / "Contents.json").write_text(
            json.dumps(contents_json(args.author), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"已生成 {out}（style={args.style}）:")
    print("\n".join(written))
    if not is_iconset:
        print("  Contents.json")
    if args.preview:
        make_preview(out, args.preview)
        print(f"预览拼图：{args.preview}")
    if args.style == "square":
        print("提示：满幅方形适合现行系统裁圆角的方式；若仍支持旧版 macOS，请在旧系统或 Icon Composer 的旧版预览里检查图标是否显得过大。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

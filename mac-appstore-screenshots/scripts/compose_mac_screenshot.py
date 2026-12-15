#!/usr/bin/env python3
"""compose_mac_screenshot.py — 把 Mac 原始截图合成 Mac App Store 截图（Pillow）。

输出只会是 Apple 接受的四种 Mac 尺寸之一（16:10）：
  1280x800 / 1440x900 / 2560x1600 / 2880x1800
输出为不带透明通道的 RGB PNG 或 JPEG。

单张模式：
  python3 compose_mac_screenshot.py --input raw.png --headline "一句话卖点" \
      --subtitle "可选副标题" --size 2880x1800 --out out.png

批量模式（CSV，UTF-8 或 UTF-8-BOM）：
  python3 compose_mac_screenshot.py --batch shots.csv --out-dir out/
  CSV 必填列：locale, input, headline
  CSV 可选列：subtitle, output, size, layout, bg, bg2, text_color, sub_color,
              font, crop, window_width, radius, shadow, trim_alpha, band

只检查已有成品：
  python3 compose_mac_screenshot.py --check out/*.png
"""
from __future__ import annotations

import argparse
import csv
import glob
import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, features
except ImportError:  # pragma: no cover
    sys.exit("需要 Pillow：python3 -m pip install Pillow")

APPLE_SIZES = {
    "1280x800": (1280, 800),
    "1440x900": (1440, 900),
    "2560x1600": (2560, 1600),
    "2880x1800": (2880, 1800),
}
DEFAULT_SIZE = "2880x1800"
LAYOUTS = ("top", "bottom", "bleed", "menubar")
HAS_RAQM = features.check("raqm")

# 主题：背景渐变（上 -> 下）、标题色、副标题色
THEMES = {
    "light": {"bg": "#F5F7FB", "bg2": "#DCE3F0", "text": "#11151C", "sub": "#4A5568"},
    "dark": {"bg": "#1E2430", "bg2": "#0B0E14", "text": "#FFFFFF", "sub": "#B8C0CC"},
    "blue": {"bg": "#3B82F6", "bg2": "#1E3A8A", "text": "#FFFFFF", "sub": "#DCE7FF"},
    "warm": {"bg": "#FFF4E6", "bg2": "#FFD8B0", "text": "#3A2412", "sub": "#6B4A2B"},
    "green": {"bg": "#E8F7EE", "bg2": "#BFE6CF", "text": "#0F2E1D", "sub": "#3C5E4A"},
}

# 按文字系统找字体。每项是 (路径, ttc 索引或 None)。先找 Linux，再找 macOS。
FONT_CANDIDATES = {
    "cjk_sc": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 2),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 2),
        ("/System/Library/Fonts/PingFang.ttc", None),
        # macOS 13 起 PingFang 移到了 AssetsV2 目录；用户自装的 Noto 在 ~/Library/Fonts
        ("/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/PingFang.ttc", None),
        ("~/Library/Fonts/NotoSansSC*.?tf", None),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 1),
        ("/System/Library/Fonts/STHeiti Medium.ttc", None),
        ("C:/Windows/Fonts/msyhbd.ttc", None),
    ],
    "cjk_tc": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 3),
        ("/System/Library/Fonts/PingFang.ttc", None),
        ("/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/PingFang.ttc", None),
        ("~/Library/Fonts/NotoSansTC*.?tf", None),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 1),
        ("C:/Windows/Fonts/msjhbd.ttc", None),
    ],
    "cjk_jp": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", None),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", None),
    ],
    "cjk_kr": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 1),
        ("/System/Library/Fonts/AppleSDGothicNeo.ttc", None),
    ],
    "arabic": [
        ("/usr/share/fonts/truetype/sand-box/google/Rubik/Rubik-VariableFont_wght.ttf", None),
        ("/usr/share/fonts/truetype/sand-box/google/Cairo/Cairo-VariableFont_slnt,wght.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf", None),
        ("~/Library/Fonts/Rubik*.ttf", None),
        ("/System/Library/Fonts/SFArabic.ttf", None),
        ("/System/Library/Fonts/Supplemental/GeezaPro.ttc", None),
        ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", None),
        ("/Library/Fonts/Arial Unicode.ttf", None),
    ],
    "hebrew": [
        ("/usr/share/fonts/truetype/sand-box/google/Rubik/Rubik-VariableFont_wght.ttf", None),
        ("/usr/share/fonts/truetype/sand-box/google/Heebo/Heebo-VariableFont_wght.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSansHebrew-Bold.ttf", None),
        ("/System/Library/Fonts/ArialHB.ttc", None),
        ("/System/Library/Fonts/Supplemental/ArialHB.ttc", None),
    ],
    "thai": [
        ("/usr/share/fonts/truetype/sand-box/google/Sarabun/Sarabun-Bold.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf", None),
        ("/System/Library/Fonts/ThonburiUI.ttc", None),
    ],
    "devanagari": [
        ("/usr/share/fonts/truetype/sand-box/google/Mukta/Mukta-Bold.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf", None),
        ("/System/Library/Fonts/Kohinoor.ttc", None),
    ],
    "latin": [
        ("/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf", None),
        ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", None),
        ("/System/Library/Fonts/SFNS.ttf", None),
        ("/System/Library/Fonts/Helvetica.ttc", None),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", None),
    ],
}

RTL_LOCALES = ("ar", "he", "iw", "fa", "ur")


def script_of(text: str, locale: str = "") -> str:
    """按文本里出现的字符判断文字系统；没有特殊字符时按 locale 判断。"""
    counts = {"arabic": 0, "hebrew": 0, "thai": 0, "devanagari": 0,
              "cjk": 0, "kana": 0, "hangul": 0}
    for ch in text:
        o = ord(ch)
        if 0x0600 <= o <= 0x06FF or 0x0750 <= o <= 0x077F or 0xFB50 <= o <= 0xFDFF or 0xFE70 <= o <= 0xFEFF:
            counts["arabic"] += 1
        elif 0x0590 <= o <= 0x05FF:
            counts["hebrew"] += 1
        elif 0x0E00 <= o <= 0x0E7F:
            counts["thai"] += 1
        elif 0x0900 <= o <= 0x097F:
            counts["devanagari"] += 1
        elif 0x3040 <= o <= 0x30FF:
            counts["kana"] += 1
        elif 0xAC00 <= o <= 0xD7AF or 0x1100 <= o <= 0x11FF:
            counts["hangul"] += 1
        elif 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or 0x3000 <= o <= 0x303F or 0xFF00 <= o <= 0xFFEF:
            counts["cjk"] += 1
    loc = locale.lower().replace("_", "-")
    if counts["kana"]:
        return "cjk_jp"
    if counts["hangul"]:
        return "cjk_kr"
    if counts["cjk"]:
        if loc.startswith("ja"):
            return "cjk_jp"
        if loc.startswith("ko"):
            return "cjk_kr"
        if loc.startswith(("zh-hant", "zh-tw", "zh-hk", "zh-mo")):
            return "cjk_tc"
        return "cjk_sc"
    for k in ("arabic", "hebrew", "thai", "devanagari"):
        if counts[k]:
            return k
    return "latin"


def is_rtl(text: str, locale: str = "") -> bool:
    if script_of(text, locale) in ("arabic", "hebrew"):
        return True
    return locale.lower().split("-")[0].split("_")[0] in RTL_LOCALES and not any(
        c.isascii() and c.isalpha() for c in text)


def _expand(pattern: str):
    pattern = os.path.expanduser(pattern)
    if any(c in pattern for c in "*?["):
        return sorted(glob.glob(pattern))
    return [pattern]


def find_font(script: str, override: str | None = None):
    if override:
        p, _, idx = override.partition("#")
        if not Path(p).exists():
            raise FileNotFoundError(f"字体不存在：{p}")
        return p, (int(idx) if idx else 0)
    order = [script] + (["latin"] if script != "latin" else [])
    for s in order:
        for pat, idx in FONT_CANDIDATES[s]:
            for p in _expand(pat):
                if Path(p).exists():
                    return p, (idx or 0)
    raise FileNotFoundError(
        f"找不到可用字体（{script}）。请用 --font 指定一个 .ttf/.otf/.ttc，例如 macOS 上的 /System/Library/Fonts/PingFang.ttc")


def load_font(path: str, index: int, size: int, bold: bool = True):
    font = ImageFont.truetype(path, size=size, index=index,
                              layout_engine=ImageFont.Layout.RAQM if HAS_RAQM else ImageFont.Layout.BASIC)
    # 可变字体（如 Inter）切到粗体
    if bold:
        try:
            axes = font.get_variation_axes()
            vals = []
            for ax in axes:
                name = ax.get("name", b"")
                name = name.decode() if isinstance(name, bytes) else str(name)
                if name.lower() == "weight":
                    vals.append(min(700, ax["maximum"]))
                else:
                    vals.append(ax["default"])
            if vals:
                font.set_variation_by_axes(vals)
        except Exception:
            pass
    return font


def text_kwargs(text: str, locale: str):
    kw = {}
    if HAS_RAQM and is_rtl(text, locale):
        kw["direction"] = "rtl"
        lang = locale.split("-")[0].split("_")[0].lower()
        if lang in ("ar", "he", "fa", "ur"):
            kw["language"] = lang
    return kw


def measure(draw, text, font, kw):
    l, t, r, b = draw.textbbox((0, 0), text, font=font, **kw)
    return r - l, b - t, l, t


def _tokens(text: str):
    """按空格切词；CJK 字符单独成词，方便中日文换行。"""
    out, buf = [], ""
    for ch in text:
        o = ord(ch)
        cjk = (0x2E80 <= o <= 0x9FFF) or (0xF900 <= o <= 0xFAFF) or (0xFF00 <= o <= 0xFFEF) or (0x3040 <= o <= 0x30FF)
        if ch == " ":
            if buf:
                out.append(buf)
                buf = ""
            out.append(" ")
        elif cjk:
            if buf:
                out.append(buf)
                buf = ""
            out.append(ch)
        else:
            buf += ch
    if buf:
        out.append(buf)
    return out


NO_LINE_START = "，。、；：？！）》」』】〉”’,.;:?!)]}"
NO_LINE_END = "（《「『【〈“‘([{"


def wrap(draw, text, font, max_w, kw):
    lines = []
    for para in text.replace("\\n", "\n").split("\n"):
        cur = ""
        for tok in _tokens(para):
            trial = cur + tok
            if tok == " " and not cur:
                continue
            if measure(draw, trial.rstrip(), font, kw)[0] <= max_w or not cur.strip():
                cur = trial
            else:
                if tok in NO_LINE_START and len(cur) > 1:
                    cur += tok
                    continue
                lines.append(cur.rstrip())
                cur = "" if tok == " " else tok
        lines.append(cur.rstrip())
    # 避头尾：行首禁则标点移到上一行；行尾禁则字符移到下一行
    fixed = []
    for ln in lines:
        if fixed and ln and ln[0] in NO_LINE_START:
            fixed[-1] += ln[0]
            ln = ln[1:]
        fixed.append(ln)
    lines = [x for x in fixed if x != ""] or [""]
    for i in range(len(lines) - 1):
        while len(lines[i]) > 1 and lines[i][-1] in NO_LINE_END:
            lines[i + 1] = lines[i][-1] + lines[i + 1]
            lines[i] = lines[i][:-1]
    return lines


def fit_text(draw, text, locale, font_path, font_index, max_w, max_h, start, min_size, max_lines):
    kw = text_kwargs(text, locale)
    size = start
    while size >= min_size:
        font = load_font(font_path, font_index, size)
        lines = wrap(draw, text, font, max_w, kw)
        lh = int(size * 1.28)
        widest = max(measure(draw, ln, font, kw)[0] for ln in lines)
        if len(lines) <= max_lines and widest <= max_w and lh * len(lines) <= max_h:
            return font, lines, lh, kw, False
        size -= max(1, size // 40)
    font = load_font(font_path, font_index, min_size)
    lines = wrap(draw, text, font, max_w, kw)
    return font, lines, int(min_size * 1.28), kw, True


def draw_lines(draw, lines, font, kw, cx, top, lh, color, rtl, right_edge=None):
    y = top
    for ln in lines:
        w, h, l, t = measure(draw, ln, font, kw)
        # 所有语言都居中（RTL 只影响字序和连写，不影响居中）
        x = cx - w / 2 - l
        draw.text((x, y - t), ln, font=font, fill=color, **kw)
        y += lh
    return y


def missing_glyphs(font_path, index, text):
    """返回字体里没有的字符（用 fontTools；没装 fontTools 时跳过）。"""
    try:
        from fontTools.ttLib import TTFont, TTCollection
    except ImportError:
        return []
    try:
        f = TTCollection(font_path).fonts[index] if font_path.lower().endswith(".ttc") else TTFont(font_path)
        cmap = f.getBestCmap()
    except Exception:
        return []
    return sorted({c for c in text if not c.isspace() and ord(c) not in cmap and ord(c) != 92})


def hex_rgb(s: str):
    s = s.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError(f"颜色格式应为 #RRGGBB：{s}")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def gradient(w, h, c1, c2):
    base = Image.new("RGB", (1, h))
    px = base.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))
    return base.resize((w, h), Image.Resampling.BILINEAR)


def parse_crop(s):
    if not s:
        return None
    parts = [int(float(x)) for x in s.replace(" ", "").split(",")]
    if len(parts) != 4:
        raise ValueError("crop 格式：left,top,right,bottom")
    return tuple(parts)


def prepare_window(path, crop=None, radius_ratio=0.012, trim_alpha=True, radius=None):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    im = im.convert("RGBA")
    if crop:
        im = im.crop(crop)
    if trim_alpha:
        # 去掉窗口四周几乎全透明的阴影边，避免窗口显得偏小、阴影叠加
        bbox = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        if bbox and bbox != (0, 0, im.size[0], im.size[1]):
            im = im.crop(bbox)
    alpha = im.getchannel("A")
    has_alpha = alpha.getextrema()[0] < 250
    if not has_alpha:
        # 不透明的截图（区域截图或整屏）：自己加圆角
        r = int(radius) if radius else max(4, int(min(im.size) * radius_ratio * 1.6))
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=r, fill=255)
        im.putalpha(mask)
    return im


def paste_with_shadow(canvas, win, x, y, shadow=True, strength=0.32):
    if shadow:
        W, H = canvas.size
        blur = max(6, int(H * 0.022))
        off = int(H * 0.012)
        pad = blur * 3
        layer = Image.new("L", (win.size[0] + pad * 2, win.size[1] + pad * 2), 0)
        a = win.getchannel("A").point(lambda v: int(v * strength))
        layer.paste(a, (pad, pad))
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
        black = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        black.putalpha(layer)
        canvas.alpha_composite(black, (int(x - pad), int(y - pad + off)))
    canvas.alpha_composite(win, (int(x), int(y)))


def truthy(v, default=True):
    if v is None or str(v).strip() == "":
        return default
    return str(v).strip().lower() not in ("0", "false", "no", "off", "n", "否")


def compose(input_path, headline="", subtitle="", size=DEFAULT_SIZE, layout="top",
            theme="light", bg=None, bg2=None, text_color=None, sub_color=None,
            font=None, locale="", crop=None, window_width=None, shadow=True,
            out_path=None, jpeg_quality=95, quiet=False,
            trim_alpha=True, band=0.44, radius=None):
    size = (size or DEFAULT_SIZE).lower().replace("×", "x").replace(" ", "")
    if size not in APPLE_SIZES:
        raise ValueError(f"尺寸 {size} 不是 Apple 接受的 Mac 尺寸：{', '.join(APPLE_SIZES)}")
    if layout not in LAYOUTS:
        raise ValueError(f"layout 只能是 {', '.join(LAYOUTS)}")
    W, H = APPLE_SIZES[size]
    th = THEMES.get(theme or "light")
    if th is None:
        raise ValueError(f"theme 只能是 {', '.join(THEMES)}")
    c1 = hex_rgb(bg or th["bg"])
    c2 = hex_rgb(bg2 or bg or th["bg2"])
    tcol = hex_rgb(text_color or th["text"])
    scol = hex_rgb(sub_color or th["sub"])

    src = Path(input_path)
    if not src.exists():
        raise FileNotFoundError(f"找不到输入图：{src}")
    warnings = []

    if layout == "bleed":
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        if crop:
            im = im.crop(crop)
        # 等比放大/缩小到铺满，再居中裁切；比例不同会裁掉边缘
        if abs(im.size[0] / im.size[1] - W / H) > 0.01:
            warnings.append(f"原图比例 {im.size[0]}x{im.size[1]} 不是 16:10，已居中裁切")
        canvas = ImageOps.fit(im, (W, H), method=Image.Resampling.LANCZOS).convert("RGBA")
        if headline:
            warnings.append("bleed 版式不绘制标题（整屏铺满）")
    else:
        canvas = gradient(W, H, c1, c2).convert("RGBA")
        draw = ImageDraw.Draw(canvas)
        margin_x = int(W * 0.06)
        text_w = W - 2 * margin_x
        rtl = is_rtl(headline or subtitle, locale)
        script = script_of((headline or "") + (subtitle or ""), locale)
        fpath, findex = find_font(script, font)
        miss = missing_glyphs(fpath, findex, (headline or "") + (subtitle or ""))
        if miss:
            warnings.append("字体缺少这些字符，会显示成方框：" + "".join(miss) + "；请用 --font 换一个包含它们的字体")

        # 文字区
        if layout == "menubar":
            text_top, text_h = int(H * 0.50), int(H * 0.42)
        elif layout == "top":
            text_top, text_h = int(H * 0.045), int(H * 0.20)
        else:  # bottom
            text_top, text_h = int(H * 0.77), int(H * 0.19)

        head_bottom = text_top
        if headline:
            sub_reserve = int(H * 0.06) if subtitle else 0
            fnt, lines, lh, kw, overflow = fit_text(
                draw, headline, locale, fpath, findex, text_w, text_h - sub_reserve,
                start=int(H * (0.078 if layout == "menubar" else 0.062)),
                min_size=int(H * 0.03), max_lines=2 if layout != "menubar" else 3)
            if overflow:
                warnings.append("标题太长，已缩到最小字号仍可能放不下，请缩短文案")
            if not HAS_RAQM and (rtl or script_of(headline, locale) in ("thai", "devanagari")):
                warnings.append("Pillow 没有 raqm，阿拉伯/希伯来/泰/印地文可能连写或排序错误。"
                                "macOS 上运行 brew install fribidi 后再试（--list-fonts 应显示 raqm: True）")
            head_bottom = draw_lines(draw, lines, fnt, kw, W / 2, text_top, lh, tcol, rtl,
                                     right_edge=W - margin_x)
        if subtitle:
            sfnt, slines, slh, skw, overflow = fit_text(
                draw, subtitle, locale, fpath, findex, text_w, int(H * 0.09),
                start=int(H * 0.034), min_size=int(H * 0.02), max_lines=2)
            if overflow:
                warnings.append("副标题太长，请缩短")
            draw_lines(draw, slines, sfnt, skw, W / 2, head_bottom + int(H * 0.012), slh, scol, rtl,
                       right_edge=W - margin_x)
            head_bottom = head_bottom + int(H * 0.012) + slh * len(slines)

        if layout == "menubar":
            # 菜单栏应用：截取屏幕顶部一条（含菜单栏和弹出面板），贴在画布顶部，下方放标题
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGBA")
            if crop:
                im = im.crop(crop)
            band_h = int(H * band)
            scale = W / im.size[0]
            im = im.resize((W, max(1, round(im.size[1] * scale))), Image.Resampling.LANCZOS)
            im = im.crop((0, 0, W, min(band_h, im.size[1])))
            band = im
            # 底部加一条细分隔阴影
            canvas.alpha_composite(band, (0, 0))
            # 截图条被裁断的底边：向下渐隐到背景色，避免出现一条生硬的切口
            if band.size[1] >= band_h - 1:
                fade_h = int(H * 0.07)
                bg_col = gradient(1, H, c1, c2).getpixel((0, min(H - 1, band.size[1])))
                fade = Image.new("RGBA", (W, fade_h), tuple(bg_col) + (0,))
                mask = Image.new("L", (1, fade_h))
                for i in range(fade_h):
                    mask.putpixel((0, i), int(255 * (i / max(1, fade_h - 1)) ** 1.3))
                fade.putalpha(mask.resize((W, fade_h)))
                canvas.alpha_composite(fade, (0, band.size[1] - fade_h))
        else:
            win = prepare_window(src, crop, trim_alpha=trim_alpha, radius=radius)
            if layout == "top":
                area_top = max(int(H * 0.27), head_bottom + int(H * 0.03))
                area_bottom = int(H * 0.945)
            else:
                area_top = int(H * 0.055)
                area_bottom = int(H * 0.735)
            area_h = area_bottom - area_top
            max_w = int(W * (window_width or 0.84))
            scale = min(max_w / win.size[0], area_h / win.size[1])
            if scale > 1.0 and win.size[0] < max_w:
                warnings.append(f"窗口图只有 {win.size[0]}px 宽，被放大 {scale:.2f} 倍，可能发虚；请用 Retina 截图")
            nw, nh = max(1, round(win.size[0] * scale)), max(1, round(win.size[1] * scale))
            win = win.resize((nw, nh), Image.Resampling.LANCZOS)
            x = (W - nw) / 2
            y = area_top + (area_h - nh) / 2
            paste_with_shadow(canvas, win, x, y, shadow=shadow)

    out = canvas.convert("RGB")  # 去掉透明通道（Apple 不接受 alpha）
    if out_path:
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path.suffix.lower() in (".jpg", ".jpeg"):
            out.save(out_path, quality=jpeg_quality, subsampling=0)
        else:
            out.save(out_path, optimize=True)
    if not quiet:
        for w in warnings:
            print(f"  [注意] {src.name}: {w}", file=sys.stderr)
    return out, warnings


def check_file(path):
    """返回 (是否合格, 说明列表)。"""
    msgs, ok = [], True
    p = Path(path)
    try:
        im = Image.open(p)
        im.load()
    except Exception as e:
        return False, [f"无法读取：{e}"]
    if im.size not in APPLE_SIZES.values():
        ok = False
        msgs.append(f"尺寸 {im.size[0]}x{im.size[1]} 不是 Apple 接受的 Mac 尺寸")
    fmt = (im.format or "").upper()
    if fmt not in ("PNG", "JPEG"):
        ok = False
        msgs.append(f"格式 {fmt} 不是 PNG/JPEG")
    if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:
        ok = False
        msgs.append(f"含透明通道（mode={im.mode}），Apple 不接受")
    if p.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        ok = False
        msgs.append("扩展名应为 .png/.jpg/.jpeg")
    if ok:
        msgs.append(f"OK {im.size[0]}x{im.size[1]} {fmt} {im.mode}")
    return ok, msgs


def run_batch(csv_path, out_dir, defaults):
    csv_path = Path(csv_path)
    base = csv_path.parent
    out_dir = Path(out_dir)
    rows = list(csv.DictReader(open(csv_path, newline="", encoding="utf-8-sig")))
    if not rows:
        sys.exit("CSV 为空")
    missing = {"locale", "input", "headline"} - set(rows[0].keys())
    if missing:
        sys.exit(f"CSV 缺少列：{', '.join(sorted(missing))}")
    failures = 0
    made = []
    counters = {}
    for i, row in enumerate(rows, start=2):
        row = {k.strip(): (v or "").strip() for k, v in row.items() if k}
        loc = row["locale"] or "und"
        counters[loc] = counters.get(loc, 0) + 1
        inp = Path(row["input"])
        if not inp.is_absolute():
            # 先按 CSV 所在目录找，找不到再按当前目录找
            inp = base / inp if (base / inp).exists() or not inp.exists() else inp
        out_name = row.get("output") or f"{counters[loc]:02d}-{inp.stem}.png"
        out_path = out_dir / loc / out_name
        try:
            _, warns = compose(
                inp, headline=row.get("headline", ""), subtitle=row.get("subtitle", ""),
                size=row.get("size") or defaults.size,
                layout=row.get("layout") or defaults.layout,
                theme=row.get("theme") or defaults.theme,
                bg=row.get("bg") or defaults.bg, bg2=row.get("bg2") or defaults.bg2,
                text_color=row.get("text_color") or defaults.text_color,
                sub_color=row.get("sub_color") or defaults.sub_color,
                font=row.get("font") or defaults.font, locale=loc,
                crop=parse_crop(row.get("crop")),
                window_width=float(row["window_width"]) if row.get("window_width") else defaults.window_width,
                shadow=truthy(row.get("shadow"), not defaults.no_shadow),
                out_path=out_path,
                trim_alpha=truthy(row.get("trim_alpha"), not defaults.no_trim_alpha),
                band=float(row["band"]) if row.get("band") else defaults.band,
                radius=float(row["radius"]) if row.get("radius") else defaults.radius)
            ok, msgs = check_file(out_path)
            flag = "OK " if ok else "FAIL"
            print(f"[{flag}] 行{i} {loc}: {out_path}  {' '.join(msgs) if not ok else ''}")
            if not ok:
                failures += 1
            made.append(out_path)
        except Exception as e:
            failures += 1
            print(f"[FAIL] 行{i} {loc}: {e}")
    print(f"完成：{len(made)} 张，失败 {failures} 项，输出目录 {out_dir}")
    return failures


def make_sample(path: str):
    """画一张 1600x1000 的假应用窗口（圆角 + 透明阴影边），模拟 Shift-Command-4 空格 截的窗口。"""
    from PIL import ImageDraw, ImageFilter
    pad, w, h, r = 60, 1600, 1000, 22
    img = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 12, pad + w, pad + h + 12), r, fill=(0, 0, 0, 110))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(24)))
    win = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(win)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=(250, 250, 252, 255))
    d.rectangle((pad, pad + 52, pad + 330, pad + h - r), fill=(236, 236, 240, 255))
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        d.ellipse((pad + 20 + i * 26, pad + 18, pad + 36 + i * 26, pad + 34), fill=c + (255,))
    for i in range(7):
        y = pad + 80 + i * 56
        d.rounded_rectangle((pad + 20, y, pad + 310, y + 40), 8, fill=(222, 222, 230, 255) if i else (10, 132, 255, 255))
    for i in range(4):
        for j in range(3):
            x, y = pad + 370 + j * 400, pad + 90 + i * 220
            d.rounded_rectangle((x, y, x + 370, y + 190), 14, fill=(255, 255, 255, 255), outline=(220, 220, 228, 255), width=2)
            d.rectangle((x + 20, y + 24, x + 250, y + 40), fill=(60, 60, 67, 255))
            d.rectangle((x + 20, y + 60, x + 330, y + 72), fill=(174, 174, 178, 255))
    img = Image.alpha_composite(img, win)
    img = img.resize((img.width * 2, img.height * 2), Image.Resampling.LANCZOS)  # 模拟 Retina 2x
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def main(argv=None):
    ap = argparse.ArgumentParser(description="合成 Mac App Store 截图（Pillow）")
    ap.add_argument("--input", "-i")
    ap.add_argument("--headline", default="")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--locale", default="", help="如 zh-Hans、ja、ar，用于选字体和判断书写方向")
    ap.add_argument("--size", default=DEFAULT_SIZE, help="1280x800 / 1440x900 / 2560x1600 / 2880x1800")
    ap.add_argument("--layout", default="top", choices=LAYOUTS)
    ap.add_argument("--theme", default="light", choices=list(THEMES))
    ap.add_argument("--bg"), ap.add_argument("--bg2")
    ap.add_argument("--text-color"), ap.add_argument("--sub-color")
    ap.add_argument("--font", help="字体路径，ttc 可加 #索引，如 NotoSansCJK-Bold.ttc#2")
    ap.add_argument("--crop", help="先裁剪原图：left,top,right,bottom（像素）")
    ap.add_argument("--window-width", type=float, help="窗口最大宽度占画布比例，默认 0.84")
    ap.add_argument("--no-shadow", action="store_true")
    ap.add_argument("--no-trim-alpha", action="store_true", help="不裁掉透明截图四周的透明阴影边")
    ap.add_argument("--band", type=float, default=0.44, help="menubar 版式顶部截图条的高度占画布比例，默认 0.44")
    ap.add_argument("--radius", type=float, help="不透明截图的圆角半径（按原图像素），默认按尺寸自动")
    ap.add_argument("--out", "-o")
    ap.add_argument("--batch", help="批量 CSV")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--check", nargs="+", help="只检查这些成品图")
    ap.add_argument("--list-fonts", action="store_true")
    ap.add_argument("--make-sample", metavar="PNG",
                    help="生成一张带透明阴影边的假窗口截图，用来试跑模板，例如 templates/raw/window_alpha.png")
    a = ap.parse_args(argv)

    if a.make_sample:
        make_sample(a.make_sample)
        print(f"已生成示例窗口截图 / sample written: {a.make_sample}")
        return 0

    if a.list_fonts:
        for s in FONT_CANDIDATES:
            try:
                print(s, "->", find_font(s))
            except FileNotFoundError as e:
                print(s, "-> 未找到")
        print("raqm:", HAS_RAQM)
        return 0
    if a.check:
        bad = 0
        for p in a.check:
            ok, msgs = check_file(p)
            bad += 0 if ok else 1
            print(("[OK]  " if ok else "[FAIL]") + f" {p}: " + "; ".join(msgs))
        return 1 if bad else 0
    if a.batch:
        return 1 if run_batch(a.batch, a.out_dir, a) else 0
    if not a.input or not a.out:
        ap.error("单张模式需要 --input 和 --out")
    compose(a.input, headline=a.headline, subtitle=a.subtitle, size=a.size, layout=a.layout,
            theme=a.theme, bg=a.bg, bg2=a.bg2, text_color=a.text_color, sub_color=a.sub_color,
            font=a.font, locale=a.locale, crop=parse_crop(a.crop), window_width=a.window_width,
            shadow=not a.no_shadow, out_path=a.out,
            trim_alpha=not a.no_trim_alpha, band=a.band, radius=a.radius)
    ok, msgs = check_file(a.out)
    print(("[OK]  " if ok else "[FAIL]") + f" {a.out}: " + "; ".join(msgs))
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, FileNotFoundError, OSError) as e:
        print(f"错误：{e}", file=sys.stderr)
        sys.exit(1)

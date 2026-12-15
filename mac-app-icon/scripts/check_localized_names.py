#!/usr/bin/env python3
"""检查各语言的应用显示名称（图标旁边显示的名字）：InfoPlist.strings 或 InfoPlist.xcstrings 中的
CFBundleDisplayName / CFBundleName。

Check per-locale app display names (the name shown next to the icon) in InfoPlist.strings
or InfoPlist.xcstrings. 支持非拉丁文字（UTF-8 / UTF-16），按显示宽度估算长度。
跨平台 / cross-platform: Python 3.9+，只用标准库。退出码 0=无错误，1=有错误，2=用法错误。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

NAME_KEYS = ("CFBundleDisplayName", "CFBundleName")


def display_width(s: str) -> int:
    """东亚宽字符和全角字符算 2，组合符号和零宽字符算 0，其余算 1。"""
    w = 0
    for ch in s:
        if unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Me", "Cf"):
            continue
        w += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return w


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig")
    return raw.decode("utf-8")


def parse_strings(text: str) -> dict[str, str]:
    """解析 .strings 文件（支持 /* */ 与 // 注释、带引号或不带引号的键、转义）。"""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"(?m)^\s*//.*$", "", text)
    token = r'(?:"((?:[^"\\]|\\.)*)"|([A-Za-z0-9_.\\-]+))'
    pat = re.compile(token + r"\s*=\s*" + token + r"\s*;")

    def unesc(s: str) -> str:
        def rep(m: re.Match) -> str:
            c = m.group(1)
            if c.startswith("u") or c.startswith("U"):
                return chr(int(c[1:], 16))
            return {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\"}.get(c, c)
        return re.sub(r"\\(u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{4}|.)", rep, s)

    out: dict[str, str] = {}
    for m in pat.finditer(text):
        key = m.group(1) if m.group(1) is not None else m.group(2)
        val = m.group(3) if m.group(3) is not None else m.group(4)
        out[unesc(key)] = unesc(val)
    return out


def collect_strings_dir(root: Path) -> dict[str, dict[str, str]]:
    """root 下的 <locale>.lproj/InfoPlist.strings -> {locale: {key: value}}"""
    result: dict[str, dict[str, str]] = {}
    for lproj in sorted(root.glob("*.lproj")):
        f = lproj / "InfoPlist.strings"
        if f.is_file():
            result[lproj.name[: -len(".lproj")]] = parse_strings(read_text(f))
    return result


def collect_xcstrings(path: Path) -> tuple[str, dict[str, dict[str, str]]]:
    data = json.loads(read_text(path))
    source = data.get("sourceLanguage", "")
    result: dict[str, dict[str, str]] = {}
    for key, entry in (data.get("strings") or {}).items():
        if key not in NAME_KEYS:
            continue
        for loc, loc_entry in (entry.get("localizations") or {}).items():
            unit = loc_entry.get("stringUnit") or {}
            result.setdefault(loc, {})[key] = unit.get("value", "")
            state = unit.get("state")
            if state and state != "translated":
                result[loc][f"__state__{key}"] = state
    if source:
        result.setdefault(source, {})
    return source, result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="检查各语言的应用显示名称（Check localized app display names）")
    ap.add_argument("path", type=Path, help="包含 *.lproj/InfoPlist.strings 的目录，或 InfoPlist.xcstrings 文件")
    ap.add_argument("--locales", default="", help="必须具备的语言，逗号分隔，如 zh-Hans,en,ja,de,ar")
    ap.add_argument("--base-name", default=None, help="Info.plist 中的默认名称（某语言缺失时系统会退回显示它）")
    ap.add_argument("--max-width", type=int, default=15,
                    help="显示宽度上限（东亚宽字符算 2），默认 15，对应 CFBundleName 文档中的最多 15 个字符；超出只警告")
    args = ap.parse_args(argv)

    p = args.path
    source = ""
    if p.is_file() and p.suffix == ".xcstrings":
        try:
            source, table = collect_xcstrings(p)
        except Exception as e:  # noqa: BLE001
            print(f"错误：无法解析 {p}: {e}", file=sys.stderr)
            return 2
    elif p.is_dir():
        table = collect_strings_dir(p)
    else:
        print(f"错误：{p} 既不是目录也不是 .xcstrings 文件", file=sys.stderr)
        return 2

    required = [x.strip() for x in args.locales.split(",") if x.strip()]
    errors: list[str] = []
    warnings: list[str] = []

    locales = sorted(set(table) | set(required))
    if not locales:
        errors.append("没有找到任何 InfoPlist.strings / 本地化名称")

    print(f"{'locale':<10} {'key':<20} {'width':>5}  name")
    for loc in locales:
        vals = table.get(loc)
        if vals is None:
            errors.append(f"{loc}: 缺少本地化（没有 {loc}.lproj/InfoPlist.strings 或 xcstrings 条目）")
            continue
        key = next((k for k in NAME_KEYS if k in vals), None)
        if key is None:
            msg = f"{loc}: 没有 CFBundleDisplayName / CFBundleName"
            if args.base_name:
                msg += f"，会显示默认名称 “{args.base_name}”"
            (warnings if loc == source or args.base_name else errors).append(msg)
            continue
        name = vals[key]
        w = display_width(name)
        print(f"{loc:<10} {key:<20} {w:>5}  {name}")
        if not name.strip():
            errors.append(f"{loc}: {key} 为空")
            continue
        if name != name.strip():
            warnings.append(f"{loc}: {key} 首尾有空格")
        if w > args.max_width:
            warnings.append(f"{loc}: “{name}” 显示宽度 {w} 超过 {args.max_width}，在访达、程序坞或菜单栏应用菜单中可能被截断，建议准备短名称")
        short = vals.get("CFBundleName")
        if key != "CFBundleName" and short and len(short) > 15:
            warnings.append(f"{loc}: CFBundleName “{short}” 有 {len(short)} 个字符，Apple 文档写明最多 15 个字符")
        for k in NAME_KEYS:
            st = vals.get(f"__state__{k}")
            if st:
                warnings.append(f"{loc}: {k} 的翻译状态是 {st}，不是 translated")
        if re.search(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]", name) is None and re.search(r"[\u0590-\u08ff]", name) and re.search(r"[A-Za-z]", name):
            warnings.append(f"{loc}: 名称同时含 RTL 文字和拉丁字母，请在系统中实际查看显示顺序")

    print()
    for wmsg in warnings:
        print(f"警告：{wmsg}")
    for e in errors:
        print(f"错误：{e}")
    if errors:
        print(f"\n未通过：{len(errors)} 个错误，{len(warnings)} 个警告")
        return 1
    print(f"通过：{len(locales)} 个语言，{len(warnings)} 个警告")
    return 0


if __name__ == "__main__":
    sys.exit(main())

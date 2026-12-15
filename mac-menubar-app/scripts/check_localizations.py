#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_localizations.py — 菜单栏应用的多语言检查（可在 macOS / Linux 上运行，只用 Python 3 标准库）

检查内容：
  1. 每个目标语言是否缺翻译、翻译是否为空、状态是否仍是 new / needs_review
  2. 格式占位符（%@、%lld、%1 形式的位置参数、花括号命名参数等）是否和源语言一致
  3. 首尾空格、换行是否和源语言一致
  4. 状态栏文字（--menubar-keys 指定的 key）翻译后的显示宽度，并粗略估算状态栏项占用宽度
  5. 菜单项标题长度，标出明显比源语言长的译文
  6. 源语言里同时出现 RTL 文字和数字时给出提示

用法：
  python3 check_localizations.py Localizable.xcstrings --langs zh-Hans,en,ja,de,ar \
      --menubar-keys status.count
  python3 check_localizations.py */Localizable.strings --menubar-keys status.label

.xcstrings 的语言列表默认取文件里出现过的所有语言；--langs 可以要求额外的语言（文件里没有也会报缺失）。
.strings 文件的语言取自所在的 <lang>.lproj 目录名。
退出码：有错误（缺失、空翻译、占位符不一致、状态栏文字超宽）返回 1；文件不存在或无法解析返回 2；否则返回 0。
警告不影响退出码。
"""
import argparse
import json
import os
import re
import sys
import unicodedata

RTL_LANGS = {"ar", "he", "fa", "ur", "ps", "sd", "ug", "yi", "dv", "ckb"}

# printf 风格占位符：%(位置$)?(标志)(宽度)(.精度)(长度修饰)类型
PRINTF_RE = re.compile(
    r"%(?:(\d+)\$)?[-+ #0']*(?:\d+)?(?:\.\d+)?(?:hh|h|ll|l|q|L|z|t|j)?([@diouxXeEfFgGaAcCsSp%])"
)
BRACE_RE = re.compile(r"\{[A-Za-z_][A-Za-z0-9_]*\}")
SAMPLE_NUMBER = "12"


def placeholders(text):
    """返回 (按参数位置排序的 [(位置, 类型)], 命名占位符集合)。%% 不算占位符。"""
    found = []
    auto = 0
    for m in PRINTF_RE.finditer(text):
        conv = m.group(2)
        if conv == "%":
            continue
        if m.group(1):
            pos = int(m.group(1))
        else:
            auto += 1
            pos = auto
        found.append((pos, conv.lower() if conv in "diouxX" else conv))
    found.sort()
    return found, set(BRACE_RE.findall(text))


def fmt_placeholders(ph):
    pos, names = ph
    parts = ["%" + str(p) + "$" + c for p, c in pos] + sorted(names)
    return ", ".join(parts) or "无"


def render_sample(text):
    """把占位符换成示例内容，便于估算状态栏里实际显示的宽度。"""
    def rep(m):
        if m.group(2) == "%":
            return m.group(0)
        return SAMPLE_NUMBER if m.group(2) in "diouxX" else "Abc"
    return PRINTF_RE.sub(rep, text)


def display_units(text):
    """按东亚宽度估算显示宽度：全角/宽字符和大部分 emoji 记 2，组合符号记 0，其余记 1。"""
    total = 0
    for ch in text:
        if unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Me", "Cf"):
            continue
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            total += 2
        elif ord(ch) >= 0x1F300:
            total += 2
        else:
            total += 1
    return total


def has_rtl_chars(text):
    return any(unicodedata.bidirectional(ch) in ("R", "AL") for ch in text)


def is_rtl_lang(lang):
    return lang.split("-")[0].lower() in RTL_LANGS


# ---------- 读取 ----------

def load_xcstrings(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    source = data.get("sourceLanguage", "en")
    table = {}
    langs = set()
    for key, entry in data.get("strings", {}).items():
        if entry.get("shouldTranslate") is False:
            continue
        locs = entry.get("localizations", {})
        row = {}
        src = locs.get(source, {}).get("stringUnit")
        row[source] = (src.get("value", key) if src else key,
                       src.get("state", "translated") if src else "translated")
        for lang, loc in locs.items():
            langs.add(lang)
            unit = loc.get("stringUnit")
            if unit is not None:
                row[lang] = (unit.get("value", ""), unit.get("state", ""))
            elif "variations" in loc:
                plural = loc["variations"].get("plural", {})
                other = plural.get("other", {}).get("stringUnit", {})
                row[lang] = (other.get("value", ""), other.get("state", "plural"))
        table[key] = row
    langs.add(source)
    return source, table, sorted(langs)


def parse_strings(path):
    """解析 .strings（UTF-8 或 UTF-16）。返回 {key: value}。"""
    with open(path, "rb") as f:
        raw = f.read()
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        text = raw.decode("utf-16")
    else:
        text = raw.decode("utf-8-sig")
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"(?m)^\s*//.*$", "", text)
    out = {}
    pat = re.compile(r'"((?:[^"\\]|\\.)*)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;')

    def unesc(s):
        return (s.replace(r"\n", "\n").replace(r"\t", "\t").replace(r"\"", '"')
                 .replace(r"\\", "\\"))

    for m in pat.finditer(text):
        out[unesc(m.group(1))] = unesc(m.group(2))
    return out


def load_strings_files(paths, source_lang):
    table = {}
    langs = []
    parsed = []
    for p in paths:
        parent = os.path.basename(os.path.dirname(os.path.abspath(p)))
        lang = parent[:-6] if parent.endswith(".lproj") else os.path.splitext(os.path.basename(p))[0]
        langs.append(lang)
        parsed.append((lang, parse_strings(p)))
    source = source_lang or ("en" if "en" in langs else langs[0])
    for _, d in parsed:
        for key in d:
            table.setdefault(key, {})
    for lang, d in parsed:
        for key, val in d.items():
            table[key][lang] = (val, "translated")
    for key in table:
        table[key].setdefault(source, (key, "translated"))
    return source, table, sorted(set(langs) | {source})


# ---------- 检查 ----------

def main(argv=None):
    ap = argparse.ArgumentParser(description="检查菜单栏应用的多语言字符串")
    ap.add_argument("files", nargs="+", help="一个 .xcstrings 文件，或若干 .strings 文件")
    ap.add_argument("--langs", help="需要的语言，逗号分隔，例如 zh-Hans,en,ja,de,ar")
    ap.add_argument("--source", help=".strings 模式下的源语言（默认 en，没有 en 时取第一个文件）")
    ap.add_argument("--menubar-keys", default="", help="显示在状态栏图标旁的文字 key，逗号分隔")
    ap.add_argument("--menu-keys", default="", help="只检查这些菜单项的长度，逗号分隔；不填则检查全部")
    ap.add_argument("--max-menubar-units", type=float, default=6,
                    help="状态栏文字允许的最大显示宽度（半角字符=1，全角=2），默认 6")
    ap.add_argument("--icon-pt", type=float, default=18, help="状态栏图标宽度（pt），默认 18")
    ap.add_argument("--unit-pt", type=float, default=7,
                    help="每个半角字符估算宽度（pt），默认 7，只是粗略估算")
    ap.add_argument("--menu-growth", type=float, default=1.6,
                    help="菜单项比源语言长出多少倍时警告，默认 1.6")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    args = ap.parse_args(argv)

    missing_files = [f for f in args.files if not os.path.isfile(f)]
    if missing_files:
        print("找不到文件: " + ", ".join(missing_files), file=sys.stderr)
        return 2
    try:
        if len(args.files) == 1 and args.files[0].endswith(".xcstrings"):
            source, table, langs = load_xcstrings(args.files[0])
        else:
            source, table, langs = load_strings_files(args.files, args.source)
    except (ValueError, UnicodeDecodeError, OSError) as e:
        print("无法解析输入文件: " + str(e), file=sys.stderr)
        return 2

    if args.langs:
        want = [x.strip() for x in args.langs.split(",") if x.strip()]
        langs = sorted(set(langs) | set(want))
    targets = [l for l in langs if l != source]

    menubar_keys = [k.strip() for k in args.menubar_keys.split(",") if k.strip()]
    menu_keys = [k.strip() for k in args.menu_keys.split(",") if k.strip()] or sorted(table)

    errors, warnings = [], []

    def err(lang, key, msg):
        errors.append({"lang": lang, "key": key, "msg": msg})

    def warn(lang, key, msg):
        warnings.append({"lang": lang, "key": key, "msg": msg})

    for key in menubar_keys + [k.strip() for k in args.menu_keys.split(",") if k.strip()]:
        if key not in table:
            err("-", key, "指定的 key 不存在")

    for key, row in sorted(table.items()):
        src_val = row.get(source, (key, ""))[0]
        src_ph = placeholders(src_val)
        if has_rtl_chars(src_val) and re.search(r"\d", src_val):
            warn(source, key, "源文本同时含 RTL 文字和数字，请在阿拉伯语/希伯来语界面实际看一下顺序")
        for lang in targets:
            if lang not in row:
                err(lang, key, "缺少翻译")
                continue
            val, state = row[lang]
            if not val.strip():
                err(lang, key, "翻译为空")
                continue
            if state and state not in ("translated", "plural"):
                warn(lang, key, "翻译状态为 " + state)
            if placeholders(val) != src_ph:
                err(lang, key, "占位符不一致：源 [" + fmt_placeholders(src_ph) + "]，译文 ["
                    + fmt_placeholders(placeholders(val)) + "]")
            if (val[:1].isspace() != src_val[:1].isspace()) or (val[-1:].isspace() != src_val[-1:].isspace()):
                warn(lang, key, "首尾空格与源语言不一致")
            if val.count("\n") != src_val.count("\n"):
                warn(lang, key, "换行数量与源语言不一致")
            letters = PRINTF_RE.sub("", src_val)
            if val == src_val and lang.split("-")[0] != source.split("-")[0] and len(letters.strip()) > 3 \
                    and re.search(r"[A-Za-z\u4e00-\u9fff]", letters):
                warn(lang, key, "译文与源文本完全相同，确认是否漏翻（品牌名可忽略）")

    report_lines = []
    for key in menubar_keys:
        if key not in table:
            continue
        for lang in [source] + targets:
            if lang not in table[key]:
                continue
            val = render_sample(table[key][lang][0])
            u = display_units(val)
            est = args.icon_pt + (args.unit_pt * u + 4 if val else 0)
            report_lines.append((key, lang, val, u, round(est, 1)))
            if u > args.max_menubar_units:
                err(lang, key, "状态栏文字显示宽度 " + str(u) + " 超过上限 "
                    + format(args.max_menubar_units, "g") + "，建议只放图标或数字")

    for key in menu_keys:
        if key not in table:
            continue
        src_u = display_units(table[key].get(source, (key, ""))[0])
        for lang in targets:
            if lang not in table[key] or src_u == 0:
                continue
            u = display_units(table[key][lang][0])
            ratio = u / src_u
            if ratio >= args.menu_growth and u - src_u >= 4:
                warn(lang, key, "显示宽度是源语言的 %.2f 倍（%d → %d），检查菜单或窗口是否过宽" % (ratio, src_u, u))

    rtl = [l for l in targets if is_rtl_lang(l)]

    if args.json:
        print(json.dumps({
            "source": source, "languages": langs, "rtl_languages": rtl,
            "errors": errors, "warnings": warnings,
            "menubar_widths": [
                {"key": k, "lang": l, "text": v, "units": u, "estimated_item_pt": e}
                for k, l, v, u, e in report_lines],
        }, ensure_ascii=False, indent=2))
    else:
        print("源语言: " + source + "    检查的语言: " + (", ".join(targets) or "(无)")
              + "    字符串数: " + str(len(table)))
        if rtl:
            print("RTL 语言: " + ", ".join(rtl) + " —— 需要另外做镜像布局检查（见 SKILL.md 多语言一节）")
        if report_lines:
            print("\n状态栏文字宽度（units：半角=1，全角=2；数字占位符按 " + SAMPLE_NUMBER
                  + " 计算；估算项宽只是粗略值，以真机为准）")
            print("  %-24s %-8s %5s %10s  文字" % ("key", "lang", "units", "估算项宽pt"))
            for k, l, v, u, e in report_lines:
                print("  %-24s %-8s %5d %10s  %s" % (k, l, u, e, v))
        print("\n错误 %d 个：" % len(errors))
        for e in errors:
            print("  [%s] %s: %s" % (e["lang"], e["key"], e["msg"]))
        print("警告 %d 个：" % len(warnings))
        for w in warnings:
            print("  [%s] %s: %s" % (w["lang"], w["key"], w["msg"]))
        print("\n结果:", "不通过" if errors else "通过")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
